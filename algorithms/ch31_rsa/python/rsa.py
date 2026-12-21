"""RSA public-key cryptosystem (CLRS 4th ed., Section 31.7) with key generation by
Miller-Rabin prime search (31.8), the private exponent by EXTENDED-EUCLID (31.2) and all
powering by MODULAR-EXPONENTIATION (31.6). Real-world use: encrypt a payment instruction
for a bank's server and sign a mobile-app update manifest.

    keys:     random primes p != q;  n = p*q;  phi = (p-1)(q-1);  e with gcd(e, phi) = 1;
              d = e^-1 mod phi.   Public key P = (e, n), secret key S = (d, n).
    encrypt:  P(M) = M^e mod n        decrypt: S(C) = C^d mod n
    sign:     sigma = S(h) = h^d mod n  for a message digest h;  verify: P(sigma) == h

TOY KEY SIZES (primes below 4000) ARE INSECURE: anyone can factor n instantly. Real systems use
moduli of 2048+ bits and never use "textbook" RSA directly: encryption needs randomized padding
such as OAEP and signatures need PSS (or PKCS#1 v1.5) encoding of the hash.

Randomness: a SplitMix64 generator (documented below, identical in the Java version), seeded from
data/rsa_setup.json, so Python and Java generate the same key. A real key needs a cryptographically
secure generator (Python's secrets, Java's SecureRandom).
"""
from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, List, Optional, Tuple

MASK64 = (1 << 64) - 1


class SplitMix64:
    """SplitMix64 (Steele, Lea, Flood 2014). state += 0x9E3779B97F4A7C15; mix with two
    xor-shift-multiply rounds. below(bound) = next_u64() mod bound (unsigned; tiny bias is fine here)."""

    def __init__(self, seed: int):
        self.state = seed & MASK64

    def next_u64(self) -> int:
        self.state = (self.state + 0x9E3779B97F4A7C15) & MASK64
        z = self.state
        z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) & MASK64
        z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) & MASK64
        return z ^ (z >> 31)

    def below(self, bound: int) -> int:
        return self.next_u64() % bound

    def randint(self, lo: int, hi: int) -> int:
        """Uniform-ish integer in [lo, hi] (CLRS RANDOM(lo, hi))."""
        return lo + self.below(hi - lo + 1)


# ------------------------------------------------------------------ number theory (CLRS 31.2, 31.6, 31.8)
def extended_euclid(a: int, b: int) -> Tuple[int, int, int]:
    if b == 0:
        return a, 1, 0
    d, x, y = extended_euclid(b, a % b)
    return d, y, x - (a // b) * y


def modular_exponentiation(a: int, b: int, n: int) -> int:
    d = 1
    a %= n
    for i in range(b.bit_length() - 1, -1, -1):
        d = d * d % n
        if (b >> i) & 1:
            d = d * a % n
    return d % n


def witness(a: int, n: int) -> bool:
    """CLRS WITNESS(a, n): True if a proves that odd n > 2 is composite."""
    t, u = 0, n - 1
    while u % 2 == 0:
        t, u = t + 1, u // 2
    x = modular_exponentiation(a, u, n)
    for _ in range(t):
        x_new = x * x % n
        if x_new == 1 and x != 1 and x != n - 1:
            return True
        x = x_new
    return x != 1


def miller_rabin(n: int, s: int, rng: SplitMix64) -> Tuple[bool, Optional[int]]:
    """(probably_prime, witness_or_None) for odd n > 2, using s random bases from rng."""
    for _ in range(s):
        a = rng.randint(1, n - 1)
        if witness(a, n):
            return False, a
    return True, None


# ------------------------------------------------------------------ RSA
@dataclass
class Key:
    p: int
    q: int
    n: int
    phi: int
    e: int
    d: int
    tried: List[Tuple[str, int, bool, Optional[int]]] = field(default_factory=list)   # (which, candidate, prime?, witness)


def random_prime(lo: int, hi: int, rng: SplitMix64, rounds: int, which: str,
                 tried: list, on_step: Optional[Callable] = None) -> int:
    """Draw random odd numbers in [lo, hi) until one passes MILLER-RABIN."""
    while True:
        c = (lo + rng.below(hi - lo)) | 1
        if c >= hi:
            c -= 2
        ok, w = miller_rabin(c, rounds, rng)
        tried.append((which, c, ok, w))
        if on_step:
            on_step("candidate", which, c, ok, w)
        if ok:
            return c


def generate_keys(seed: int, lo: int, hi: int, e: int, rounds: int, on_step: Optional[Callable] = None) -> Key:
    rng = SplitMix64(seed)
    tried: list = []
    p = random_prime(lo, hi, rng, rounds, "p", tried, on_step)
    while True:
        q = random_prime(lo, hi, rng, rounds, "q", tried, on_step)
        phi = (p - 1) * (q - 1)
        if q != p and extended_euclid(e, phi)[0] == 1 and e < phi:
            break                                          # otherwise draw another q
    g, x, _ = extended_euclid(e, phi)
    key = Key(p, q, p * q, phi, e, x % phi, tried)
    if on_step:
        on_step("key", key)
    return key


def encrypt(m: int, e: int, n: int) -> int:
    """P(M) = M^e mod n, for 0 <= M < n."""
    if not 0 <= m < n:
        raise ValueError("message block must be in [0, n)")
    return modular_exponentiation(m, e, n)


def decrypt(c: int, d: int, n: int) -> int:
    """S(C) = C^d mod n."""
    return modular_exponentiation(c, d, n)


def sign(h: int, d: int, n: int) -> int:
    return modular_exponentiation(h, d, n)


def verify(h: int, sigma: int, e: int, n: int) -> bool:
    return modular_exponentiation(sigma, e, n) == h % n


def text_to_blocks(text: str) -> List[int]:
    """Two ASCII bytes per block, big-endian (a block is < 65536 < n); odd length is padded with a space."""
    b = text.encode("ascii")
    if len(b) % 2:
        b += b" "
    return [b[i] * 256 + b[i + 1] for i in range(0, len(b), 2)]


def blocks_to_text(blocks: List[int]) -> str:
    return b"".join(bytes([m // 256, m % 256]) for m in blocks).decode("ascii")


def digest_int(data: bytes, n: int) -> int:
    """SHA-256 of the data, read as a big-endian integer, reduced mod n (toy stand-in for PSS encoding)."""
    return int.from_bytes(hashlib.sha256(data).digest(), "big") % n


def load(path: Path) -> dict:
    return json.loads(path.read_text())


def main() -> None:
    data = Path(__file__).resolve().parents[1] / "data"
    cfg = load(data / "rsa_setup.json")
    key = generate_keys(cfg["seed"], cfg["prime_min"], cfg["prime_max"], cfg["e"], cfg["miller_rabin_rounds"])
    print(f"Candidates tried: {len(key.tried)}  p = {key.p}  q = {key.q}")
    print(f"n = {key.n}  phi = {key.phi}  e = {key.e}  d = {key.d}")
    blocks = text_to_blocks(cfg["message"])
    cipher = [encrypt(m, key.e, key.n) for m in blocks]
    plain = blocks_to_text([decrypt(c, key.d, key.n) for c in cipher])
    print("Message blocks:", " ".join(map(str, blocks)))
    print("Ciphertext:    ", " ".join(map(str, cipher)))
    print(f"Decrypted: {plain}")
    doc = (data / cfg["update_file"]).read_bytes()
    h = digest_int(doc, key.n)
    sigma = sign(h, key.d, key.n)
    tampered = doc.replace(b"2.4.1", b"2.4.2")
    h2 = digest_int(tampered, key.n)
    print(f"Update digest h = {h}  signature = {sigma}  valid: {verify(h, sigma, key.e, key.n)}")
    print(f"Tampered digest h' = {h2}  signature valid: {verify(h2, sigma, key.e, key.n)}")


if __name__ == "__main__":
    main()

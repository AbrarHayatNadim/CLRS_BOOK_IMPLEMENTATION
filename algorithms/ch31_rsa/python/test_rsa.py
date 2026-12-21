import math
import random
import unittest
from pathlib import Path

from rsa import (SplitMix64, blocks_to_text, decrypt, digest_int, encrypt, extended_euclid, generate_keys, load,
                 miller_rabin, modular_exponentiation, sign, text_to_blocks, verify, witness)

DATA = Path(__file__).resolve().parents[1] / "data"


def is_prime(n):
    return n >= 2 and all(n % k for k in range(2, math.isqrt(n) + 1))


class RSATests(unittest.TestCase):
    def test_splitmix64_reference_values(self):
        # First outputs for seed 0 and seed 31; the Java test checks the same numbers.
        g = SplitMix64(0)
        self.assertEqual(g.next_u64(), 0xE220A8397B1DCDAF)
        self.assertEqual(g.next_u64(), 0x6E789E6AA1B965F4)
        h = SplitMix64(31)
        self.assertEqual([h.below(1000) for _ in range(3)], [770, 680, 213])

    def test_building_blocks(self):
        rng = random.Random(1)
        for _ in range(500):
            n = rng.randint(1, 10 ** 20)
            a, b = rng.randint(0, 10 ** 20), rng.randint(0, 10 ** 6)
            self.assertEqual(modular_exponentiation(a, b, n), pow(a, b, n))
            x, y = rng.randint(0, 10 ** 12), rng.randint(0, 10 ** 12)
            d, s, t = extended_euclid(x, y)
            self.assertEqual((d, x * s + y * t), (math.gcd(x, y), d))

    def test_miller_rabin_vs_trial_division(self):
        rng = SplitMix64(7)
        for n in range(3, 5000, 2):
            self.assertEqual(miller_rabin(n, 20, rng)[0], is_prime(n), n)
        for carmichael in (561, 1105, 1729, 2465, 2821, 6601, 8911):
            self.assertTrue(any(witness(a, carmichael) for a in range(2, 20)))

    def test_key_properties_many_seeds(self):
        for seed in range(40):
            k = generate_keys(seed, 1000, 4000, 65537, 20)
            self.assertTrue(is_prime(k.p) and is_prime(k.q) and k.p != k.q)
            self.assertEqual(k.n, k.p * k.q)
            self.assertEqual(k.e * k.d % k.phi, 1)
            for (_, c, ok, w) in k.tried:
                self.assertEqual(ok, is_prime(c))
                if not ok:
                    self.assertTrue(witness(w, c))

    def test_round_trips(self):
        k = generate_keys(5, 1000, 4000, 65537, 20)
        for m in list(range(0, 50)) + [k.n - 1, k.n // 2]:
            self.assertEqual(decrypt(encrypt(m, k.e, k.n), k.d, k.n), m)
            self.assertEqual(encrypt(decrypt(m, k.d, k.n), k.e, k.n), m)          # D and E are inverse permutations
        with self.assertRaises(ValueError):
            encrypt(k.n, k.e, k.n)
        for text in ("", "A", "PAY RM2500", "Hello, KL!"):
            blocks = text_to_blocks(text)
            back = blocks_to_text([decrypt(encrypt(m, k.e, k.n), k.d, k.n) for m in blocks])
            self.assertEqual(back.rstrip(" ") if len(text) % 2 else back, text)

    def test_real_data(self):
        cfg = load(DATA / "rsa_setup.json")
        k = generate_keys(cfg["seed"], cfg["prime_min"], cfg["prime_max"], cfg["e"], cfg["miller_rabin_rounds"])
        self.assertEqual((k.p, k.q, k.n, k.phi, k.d), (2609, 2521, 6577289, 6572160, 4682753))
        self.assertEqual([c for _, c, _, _ in k.tried], [2771, 3213, 2609, 3705, 2521])
        blocks = text_to_blocks(cfg["message"])
        cipher = [encrypt(m, k.e, k.n) for m in blocks]
        self.assertEqual(cipher, [1440075, 1544685, 869392, 1342222, 737946])
        self.assertEqual(blocks_to_text([decrypt(c, k.d, k.n) for c in cipher]), "PAY RM2500")
        doc = (DATA / cfg["update_file"]).read_bytes()
        h = digest_int(doc, k.n)
        sigma = sign(h, k.d, k.n)
        self.assertEqual((h, sigma), (827004, 764277))
        self.assertTrue(verify(h, sigma, k.e, k.n))
        self.assertFalse(verify(digest_int(doc.replace(b"2.4.1", b"2.4.2"), k.n), sigma, k.e, k.n))


if __name__ == "__main__":
    unittest.main()

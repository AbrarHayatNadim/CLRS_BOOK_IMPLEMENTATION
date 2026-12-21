import random
import unittest
from pathlib import Path

from modular_exponentiation import Stats, load, modular_exponentiation, modular_exponentiation_recursive


class ModularExponentiationTests(unittest.TestCase):
    def test_edges(self):
        self.assertEqual(modular_exponentiation(5, 0, 7), 1)
        self.assertEqual(modular_exponentiation(5, 0, 1), 0)          # everything is 0 mod 1
        self.assertEqual(modular_exponentiation(0, 5, 7), 0)
        self.assertEqual(modular_exponentiation(7, 560, 561), 1)      # CLRS example
        self.assertEqual(modular_exponentiation(-2, 3, 7), pow(-2, 3, 7))
        with self.assertRaises(ValueError):
            modular_exponentiation(2, 3, 0)

    def test_random_vs_pow(self):
        rng = random.Random(31)
        for _ in range(3000):
            n = rng.randint(1, 1 << rng.choice([8, 31, 64, 256]))
            a, b = rng.randint(0, 10 ** 30), rng.randint(0, 1 << rng.choice([4, 16, 64, 300]))
            self.assertEqual(modular_exponentiation(a, b, n), pow(a, b, n))
            self.assertEqual(modular_exponentiation_recursive(a, b % 5000, n), pow(a, b % 5000, n))

    def test_exhaustive_small_vs_repeated_multiplication(self):
        for n in range(1, 20):
            for a in range(0, n):
                acc = 1 % n
                for b in range(0, 40):
                    self.assertEqual(modular_exponentiation(a, b, n), acc)
                    acc = acc * a % n

    def test_operation_counts(self):
        rng = random.Random(5)
        for _ in range(200):
            b = rng.randint(1, 1 << 200)
            st = Stats(); modular_exponentiation(3, b, 1000003, st)
            self.assertEqual(st.squarings, b.bit_length())
            self.assertEqual(st.multiplications, bin(b).count("1"))

    def test_decrypt_job(self):
        j = load(Path(__file__).resolve().parents[1] / "data" / "decrypt_job.json")
        st = Stats()
        m = modular_exponentiation(j["ciphertext"], j["d"], j["n"], st)
        self.assertEqual(m, 65)
        self.assertEqual((st.squarings, st.multiplications), (12, 5))
        self.assertEqual(modular_exponentiation(m, j["e"], j["n"]), j["ciphertext"])


if __name__ == "__main__":
    unittest.main()

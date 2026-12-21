import cmath
import random
import unittest
from pathlib import Path

from fft import carry, digits, load, multiply, multiply_polynomials, recursive_fft

DATA = Path(__file__).resolve().parents[1] / "data" / "numbers.csv"


def naive_poly(a, b):
    if not a or not b:
        return []
    c = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            c[i + j] += x * y
    return c


class FFTTests(unittest.TestCase):
    def test_fft_matches_dft_definition(self):
        rng = random.Random(4)
        for n in (1, 2, 4, 8, 16, 32):
            a = [complex(rng.uniform(-3, 3), rng.uniform(-3, 3)) for _ in range(n)]
            y = recursive_fft(a)
            for k in range(n):                      # y_k = sum_j a_j omega_n^{kj}, omega_n = e^{2 pi i/n}
                direct = sum(a[j] * cmath.exp(2j * cmath.pi * k * j / n) for j in range(n))
                self.assertAlmostEqual(abs(y[k] - direct), 0.0, places=9)

    def test_inverse_round_trip(self):
        rng = random.Random(8)
        a = [complex(rng.randint(-9, 9), 0) for _ in range(16)]
        back = [v / 16 for v in recursive_fft(recursive_fft(a), invert=True)]
        for u, v in zip(a, back):
            self.assertAlmostEqual(abs(u - v), 0.0, places=12)

    def test_edges(self):
        self.assertEqual(multiply_polynomials([], [1, 2]), [])
        self.assertEqual(multiply_polynomials([3], [4]), [12])
        self.assertEqual(multiply("0", "987"), "0")
        self.assertEqual(multiply("1", "987"), "987")
        self.assertEqual(carry([0, 0]), "0")

    def test_random_polynomials_vs_naive(self):
        rng = random.Random(1)
        for _ in range(200):
            a = [rng.randint(-50, 50) for _ in range(rng.randint(1, 20))]
            b = [rng.randint(-50, 50) for _ in range(rng.randint(1, 20))]
            self.assertEqual(multiply_polynomials(a, b), naive_poly(a, b))

    def test_random_integers_vs_python(self):
        rng = random.Random(2)
        for _ in range(200):
            x = str(rng.randint(0, 10 ** rng.randint(1, 60)))
            y = str(rng.randint(0, 10 ** rng.randint(1, 60)))
            self.assertEqual(multiply(x, y), str(int(x) * int(y)))

    def test_data(self):
        pairs = load(DATA)
        self.assertEqual(multiply_polynomials(digits("1234"), digits("5678")), [32, 52, 61, 60, 34, 16, 5])
        for a, b in pairs:
            self.assertEqual(multiply(a, b), str(int(a) * int(b)))
        self.assertEqual(multiply(*pairs[0]), "7006652")


if __name__ == "__main__":
    unittest.main()

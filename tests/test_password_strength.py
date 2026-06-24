import unittest

from password_strength import PasswordStrength
from password_strength.config import MIN_LENGTH


class PasswordStrengthTests(unittest.TestCase):
    def setUp(self):
        self.service = PasswordStrength(weak_wordlist_path="", banned_wordlist_path="")

    def test_empty_password_is_very_weak(self):
        result = self.service.analyze("")
        self.assertEqual(result.score, 0)
        self.assertEqual(result.label, "Very Weak")

    def test_common_password_is_penalized(self):
        result = self.service.analyze("Password123!")
        self.assertFalse(result.checks["not common"])
        self.assertLess(result.score, 70)

    def test_generated_password_length(self):
        self.assertEqual(len(self.service.generate(20)), 20)

    def test_generated_password_has_good_score(self):
        password = self.service.generate(18)
        self.assertGreaterEqual(self.service.analyze(password).score, 70)

    def test_short_generation_is_rejected(self):
        with self.assertRaises(ValueError):
            self.service.generate(MIN_LENGTH - 1)

    def test_memorable_password_contains_word_separators(self):
        self.assertGreaterEqual(self.service.generate(memorable=True).count("-"), 3)


if __name__ == "__main__":
    unittest.main()

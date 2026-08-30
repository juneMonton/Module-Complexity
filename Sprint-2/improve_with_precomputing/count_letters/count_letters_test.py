import random
import string
import unittest

from count_letters import count_letters

class CommonPrefixTest(unittest.TestCase):
    def test_only_upper(self):
        self.assertEqual(count_letters("ABC"), 3)

    def test_only_lower(self):
        self.assertEqual(count_letters("abc"), 0)

    def test_both(self):
        self.assertEqual(count_letters("aABCbc"), 0)

    def test_mixed(self):
        self.assertEqual(count_letters("aABCbcDEeFGhI"), 4)

    def test_long_string(self):
        s = ""

        only_upper = set("aeiou")
        alphabet = list(set(string.ascii_letters) - only_upper)
        still_to_include = set(letter for letter in alphabet)

        while len(s) < 10000000 or len(still_to_include) > 0:
            next = random.choice(alphabet)
            s += next
            if next in still_to_include:
                still_to_include.remove(next)

        self.assertEqual(count_letters(s), 5)


    def test_empty_string(self):
        self.assertEqual(count_letters(""), 0)

    def test_repeated_occurrences_are_counted_once(self):
        self.assertEqual(count_letters("AAAAA"), 1)
        self.assertEqual(count_letters("ABABAB"), 2)

    def test_agrees_with_the_original_over_random_input(self):
        """
        Cross-check against the original O(n**2) implementation. Strings are
        kept short so the quadratic version stays cheap to run.
        """
        def original(s):
            only_upper = set()
            for letter in s:
                if letter == letter.upper():
                    if letter.lower() not in s:
                        only_upper.add(letter)
            return len(only_upper)

        random.seed(20240607)
        alphabet = "aAbBcC!1 "
        for _ in range(3000):
            s = "".join(random.choices(alphabet, k=random.randint(0, 40)))
            self.assertEqual(count_letters(s), original(s), repr(s))


if __name__ == "__main__":
    unittest.main()

import random
import string
import unittest

from common_prefix import find_common_prefix, find_longest_common_prefix

class CommonPrefixTest(unittest.TestCase):
    def test_finds_longest_common_prefix(self):
        strings = [
            "hello Steve",
            "cheese",
            "hello world",
            "hi",
            "cheddar",
        ]
        self.assertEqual(find_longest_common_prefix(strings), "hello ")

    def test_empty_list(self):
        self.assertEqual(find_longest_common_prefix([]), "")

    def test_single_item_list(self):
        self.assertEqual(find_longest_common_prefix(["hello"]), "")

    def test_no_common_prefix(self):
        strings = ["hi", "bye"]
        self.assertEqual(find_longest_common_prefix(strings), "")

    def test_case_sensitivity(self):
        strings = ["Hello", "hello"]
        self.assertEqual(find_longest_common_prefix(strings), "")

    def test_really_long_list(self):
        strings = []
        for _ in range(1000000):
            strings.append("hello" + "".join(random.choices(string.ascii_lowercase, k=20)))
        common_prefix = find_longest_common_prefix(strings)
        self.assertRegex(common_prefix, "^hello.*$")

    def test_does_not_mutate_the_input(self):
        strings = ["pear", "apple", "apricot"]
        find_longest_common_prefix(strings)
        self.assertEqual(strings, ["pear", "apple", "apricot"])

    def test_identical_strings(self):
        self.assertEqual(find_longest_common_prefix(["abc", "abc"]), "abc")

    def test_one_string_is_a_prefix_of_another(self):
        self.assertEqual(find_longest_common_prefix(["ab", "abcdef"]), "ab")

    def test_empty_strings_in_list(self):
        self.assertEqual(find_longest_common_prefix(["", ""]), "")
        self.assertEqual(find_longest_common_prefix(["", "abc"]), "")

    def test_agrees_with_brute_force_over_random_input(self):
        """
        The refactor rests on a claim that is not obvious: in a SORTED list,
        the longest prefix shared by any pair is always shared by an adjacent
        pair, so the other pairs can be skipped. Check that against the
        original all-pairs approach over many random inputs.

        A tiny alphabet is used deliberately, so that shared prefixes and ties
        are common rather than rare.
        """
        def brute_force(strings):
            longest = ""
            for index, string in enumerate(strings):
                for other in strings[index + 1:]:
                    common = find_common_prefix(string, other)
                    if len(common) > len(longest):
                        longest = common
            return longest

        random.seed(20240607)
        for _ in range(2000):
            strings = [
                "".join(random.choices("ab", k=random.randint(0, 6)))
                for _ in range(random.randint(0, 8))
            ]
            # Compare lengths, not the strings themselves: several prefixes can
            # tie for longest and either approach may return any of them.
            self.assertEqual(
                len(find_longest_common_prefix(strings)),
                len(brute_force(strings)),
                strings,
            )


if __name__ == "__main__":
    unittest.main()

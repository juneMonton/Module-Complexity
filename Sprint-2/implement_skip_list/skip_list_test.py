import random
import unittest

from skip_list import SkipList

class SkipListTest(unittest.TestCase):
    def test_single_item(self):
        sl = SkipList()
        sl.insert("a")
        self.assertEqual(sl.to_list(), ["a"])
        self.assertIn("a", sl)
        self.assertNotIn("b", sl)

    def test_general_usage(self):
        sl = SkipList()
        sl.insert(1)
        sl.insert(2)
        sl.insert(3)
        sl.insert(4)
        sl.insert(10)
        sl.insert(5)

        self.assertIn(5, sl)
        self.assertIn(4, sl)
        self.assertNotIn(6, sl)
        self.assertNotIn(7, sl)

        self.assertEqual(sl.to_list(), [1, 2, 3, 4, 5, 10])


    def test_empty_list(self):
        sl = SkipList()
        self.assertEqual(sl.to_list(), [])
        self.assertEqual(len(sl), 0)
        self.assertNotIn("anything", sl)

    def test_insert_in_reverse_order_still_sorts(self):
        sl = SkipList()
        for value in [5, 4, 3, 2, 1]:
            sl.insert(value)
        self.assertEqual(sl.to_list(), [1, 2, 3, 4, 5])

    def test_duplicates_are_kept(self):
        sl = SkipList()
        for value in [2, 1, 2, 3, 2]:
            sl.insert(value)
        self.assertEqual(sl.to_list(), [1, 2, 2, 2, 3])
        self.assertEqual(len(sl), 5)
        self.assertIn(2, sl)

    def test_matches_sorted_for_random_input(self):
        # The structure is randomised, so check it against the answer we
        # already trust, over an input we did not choose by hand.
        values = [random.randint(0, 500) for _ in range(2000)]

        sl = SkipList()
        for value in values:
            sl.insert(value)

        self.assertEqual(sl.to_list(), sorted(values))
        self.assertEqual(len(sl), len(values))

    def test_contains_agrees_with_a_plain_set(self):
        present = [random.randrange(0, 2000, 2) for _ in range(500)]

        sl = SkipList()
        for value in present:
            sl.insert(value)

        expected = set(present)
        for candidate in range(0, 2000):
            self.assertEqual(candidate in sl, candidate in expected, candidate)

    def test_builds_express_lanes(self):
        """
        The express lanes are what make searching sub-linear, so check they are
        actually there and actually selective. Without them this would still
        pass every correctness test above while searching in O(n).
        """
        sl = SkipList()
        for value in range(2000):
            sl.insert(value)

        def nodes_in_lane(lane):
            count = 0
            node = sl._head.forward[lane]
            while node is not None:
                count += 1
                node = node.forward[lane]
            return count

        # Lane 0 is the full list.
        self.assertEqual(nodes_in_lane(0), 2000)

        # Lanes were built above it at all.
        self.assertGreater(sl._highest_level, 0)

        # Each lane should hold roughly half the one below. The bound here is
        # deliberately loose so an unlucky run of coin flips cannot fail it,
        # while still proving the lane skips a real fraction of the nodes.
        self.assertLess(nodes_in_lane(1), nodes_in_lane(0) * 0.75)

    def test_lane_zero_stays_sorted_after_many_inserts(self):
        sl = SkipList()
        for value in [random.randint(0, 100) for _ in range(1000)]:
            sl.insert(value)

        as_list = sl.to_list()
        for i in range(len(as_list) - 1):
            self.assertLessEqual(as_list[i], as_list[i + 1])


if __name__ == "__main__":
    unittest.main()

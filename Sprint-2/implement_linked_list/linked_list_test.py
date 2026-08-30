import unittest

from linked_list import LinkedList

class LinkedListTest(unittest.TestCase):
    def test_pushes_then_pops(self):
        l = LinkedList()
        l.push_head("a")
        l.push_head("b")
        l.push_head("c")

        self.assertEqual(l.pop_tail(), "a")
        self.assertEqual(l.pop_tail(), "b")
        self.assertEqual(l.pop_tail(), "c")

    def test_remove(self):
        l = LinkedList()
        l.push_head("a")
        b = l.push_head("b")
        l.push_head("c")

        l.remove(b)

        self.assertEqual(l.pop_tail(), "a")
        self.assertEqual(l.pop_tail(), "c")

    def test_remove_tail(self):
        l = LinkedList()
        a = l.push_head("a")
        b = l.push_head("b")
        l.remove(a)
        self.assertEqual(l.head, b)
        self.assertEqual(l.tail, b)
        self.assertIsNone(b.next)
        self.assertIsNone(b.previous)


    def test_pop_tail_on_empty_list_returns_none(self):
        l = LinkedList()
        self.assertIsNone(l.pop_tail())

    def test_emptying_the_list_clears_both_ends(self):
        l = LinkedList()
        l.push_head("a")
        self.assertEqual(l.pop_tail(), "a")
        self.assertIsNone(l.head)
        self.assertIsNone(l.tail)

    def test_remove_head(self):
        l = LinkedList()
        a = l.push_head("a")
        b = l.push_head("b")

        l.remove(b)

        self.assertEqual(l.head, a)
        self.assertEqual(l.tail, a)
        self.assertIsNone(a.next)
        self.assertIsNone(a.previous)

    def test_remove_only_element(self):
        l = LinkedList()
        a = l.push_head("a")
        l.remove(a)
        self.assertIsNone(l.head)
        self.assertIsNone(l.tail)
        self.assertIsNone(l.pop_tail())

    def test_reuse_after_emptying(self):
        l = LinkedList()
        l.push_head("a")
        l.pop_tail()
        l.push_head("b")
        l.push_head("c")
        self.assertEqual(l.pop_tail(), "b")
        self.assertEqual(l.pop_tail(), "c")

    def test_push_head_returns_distinct_handles_for_equal_values(self):
        l = LinkedList()
        first = l.push_head("same")
        second = l.push_head("same")
        self.assertIsNot(first, second)

        l.remove(second)

        self.assertEqual(l.pop_tail(), "same")
        self.assertIsNone(l.pop_tail())


if __name__ == "__main__":
    unittest.main()

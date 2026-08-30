from typing import Any, Optional


class Node:
    """
    A single element of the list, and the handle returned by push_head.

    Holding the node itself is what makes remove O(1): the caller hands us the
    exact element to unlink, so we never have to search the list to find it.
    Searching is the thing that would make removal O(n).
    """

    __slots__ = ("value", "next", "previous")

    def __init__(self, value: Any) -> None:
        self.value = value
        self.next: Optional["Node"] = None
        self.previous: Optional["Node"] = None


class LinkedList:
    """
    A doubly linked list where push_head, pop_tail and remove are all O(1)
    worst-case.

    Why doubly linked, and why keep a tail pointer?

    A singly linked list can push and pop at the head in O(1), but popping the
    TAIL would cost O(n): to unlink the last element you need the element
    before it, and the only way to find that is to walk the whole list from the
    head. Storing a `previous` pointer on every node makes that predecessor
    available immediately, and storing a `tail` pointer makes the last element
    reachable without walking. Together they turn pop_tail from O(n) into O(1).

    The cost is space: one extra pointer per node, and two pointers on the list
    itself. That is O(n) extra space overall, which does not change the list's
    O(n) space complexity - the same order of growth, for a large constant-time
    win on two of the three operations.

    Orientation: `head` is the most recently pushed element, and `next` points
    towards the tail.
    """

    def __init__(self) -> None:
        self.head: Optional[Node] = None
        self.tail: Optional[Node] = None

    def push_head(self, value: Any) -> Node:
        """
        Add an element to the start of the list.

        Returns the new node, which can be passed to remove() later.

        Time complexity: O(1) - a fixed number of pointer updates, regardless
        of how many elements the list already holds.
        """
        node = Node(value)

        if self.head is None:
            # Empty list: the new node is both the head and the tail.
            self.head = node
            self.tail = node
            return node

        node.next = self.head
        self.head.previous = node
        self.head = node
        return node

    def pop_tail(self) -> Any:
        """
        Remove the element at the end of the list and return its value.

        Returns None if the list is empty.

        Time complexity: O(1) - the tail pointer means we never walk the list,
        and the tail's `previous` pointer gives us the new tail directly.
        """
        if self.tail is None:
            return None

        node = self.tail
        self.tail = node.previous

        if self.tail is None:
            # We removed the only element, so the list is now empty.
            self.head = None
        else:
            self.tail.next = None

        node.next = None
        node.previous = None
        return node.value

    def remove(self, node: Node) -> None:
        """
        Remove the element identified by a handle returned from push_head.

        Time complexity: O(1) - we already hold the node, so unlinking it is
        just re-pointing its neighbours at each other.

        The caller must not remove the same handle twice; a node that has
        already been removed has no neighbours left to unlink it from.
        """
        if node.previous is None:
            # node is the head, so its successor becomes the new head.
            self.head = node.next
        else:
            node.previous.next = node.next

        if node.next is None:
            # node is the tail, so its predecessor becomes the new tail.
            self.tail = node.previous
        else:
            node.next.previous = node.previous

        node.next = None
        node.previous = None

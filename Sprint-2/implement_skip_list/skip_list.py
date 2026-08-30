import random
from typing import Any, Iterator, List, Optional

# The tallest tower we will ever build. A level-16 list comfortably holds
# 2**16 (65,536) elements before the top lane stops being selective, and
# capping the height keeps every node's memory use bounded.
_MAX_LEVEL = 16

# The chance that a node is promoted to the next lane up. At 1/2, each lane
# holds about half the nodes of the lane below it, which is what produces the
# halving - and therefore the log - in the search cost.
_PROMOTION_PROBABILITY = 0.5


class _Node:
    """
    One element, together with its forward pointers.

    `forward[level]` is the next node in that lane. A node that was promoted to
    level 3 appears in lanes 0, 1, 2 and 3, so it has four forward pointers.
    Every node is in lane 0, which is why lane 0 is a plain sorted linked list
    of the whole contents.
    """

    __slots__ = ("value", "forward")

    def __init__(self, value: Any, level: int) -> None:
        self.value = value
        self.forward: List[Optional["_Node"]] = [None] * (level + 1)


class SkipList:
    """
    A sorted collection with expected O(log n) insert and membership checks.

    THE PROBLEM WITH A PLAIN SORTED LINKED LIST
    -------------------------------------------
    Keeping a linked list sorted does not actually help you search it. To find
    a value you still have to follow `next` from the front, one node at a time,
    because there is no way to jump ahead - so it is O(n). Sorting only lets
    you stop early when you overshoot, which halves the average but does not
    change the order of growth.

    A sorted ARRAY can be binary searched in O(log n), because indexing lets
    you jump straight to the middle. But inserting into an array means shifting
    everything after the insertion point, which is O(n).

    So we want the array's fast search and the list's fast insert at once.

    THE PRECOMPUTED INDEX
    ---------------------
    A skip list buys back the ability to jump by keeping several linked lists
    stacked on top of each other, like express lanes on a motorway:

        level 2:  HEAD ----------------> 10 ------------> None
        level 1:  HEAD ------> 3 ------> 10 ------------> None
        level 0:  HEAD -> 1 -> 3 -> 4 -> 10 -> 25 -> 30 -> None

    Lane 0 holds everything. Each lane above holds roughly half the nodes of
    the lane below, decided by a coin flip when the node is inserted.

    Searching starts in the top lane and drops down a level whenever the next
    node would overshoot the target. Because each lane skips about half the
    remaining nodes, every step either halves the search space or drops a
    level, and there are about log2(n) levels - so a search touches about
    log2(n) nodes instead of n. That is the same halving that makes binary
    search fast, except the "index" here is built from extra pointers rather
    than from array arithmetic, so insertion stays cheap.

    This is the pre-computing the exercise is about: we do extra work at
    insert time (building and maintaining the express lanes) to make every
    later search dramatically cheaper.

    WHY RANDOM HEIGHTS
    ------------------
    Keeping the lanes perfectly balanced after every insert would be expensive.
    Instead each node flips a coin to decide its height, which gives the right
    distribution on average without any rebalancing work. The consequence is
    that the bounds are EXPECTED, not worst case: a very unlucky run of coin
    flips could put every node in lane 0 and degrade a search to O(n). The
    probability of that is vanishingly small at any real size, which is why the
    trade is worth making.

    COMPLEXITY
    ----------
      insert   - O(log n) expected: one O(log n) search, then a fixed number of
                 pointer updates per level of the new node.
      `in`     - O(log n) expected, via the same search.
      to_list  - O(n): a single walk along lane 0, which already holds every
                 element in sorted order. No sorting is needed at this point,
                 because the structure has been kept sorted all along.
      space    - O(n) expected. Each node has 2 forward pointers on average
                 (1 + 1/2 + 1/4 + ... = 2), so the index costs a constant
                 factor of extra memory, not a higher order of growth.

    Duplicates are kept rather than collapsed, so this behaves like a sorted
    list and not like a set.
    """

    def __init__(
        self,
        max_level: int = _MAX_LEVEL,
        promotion_probability: float = _PROMOTION_PROBABILITY,
    ) -> None:
        self._max_level = max_level
        self._promotion_probability = promotion_probability
        # A sentinel that starts every lane. It holds no value, which means
        # insert and search never need a special case for "list is empty" or
        # "new smallest element".
        self._head = _Node(None, max_level)
        # The highest lane currently in use. Searching starts here rather than
        # at _max_level so a small list does not pay for empty lanes.
        self._highest_level = 0
        self._size = 0

    def insert(self, value: Any) -> None:
        """
        Insert a value, keeping the list sorted.

        Time complexity: O(log n) expected.
        """
        # predecessors[level] is the last node in that lane that comes before
        # `value` - exactly the node whose pointer has to be re-aimed at the
        # new node. Collecting them is what the search below is for.
        predecessors = self._find_predecessors(value)

        level = self._random_level()
        if level > self._highest_level:
            # The new node is taller than anything so far, so the newly opened
            # lanes start empty and the head is the predecessor in each of
            # them. `_find_predecessors` already defaulted them to the head.
            self._highest_level = level

        node = _Node(value, level)
        for lane in range(level + 1):
            node.forward[lane] = predecessors[lane].forward[lane]
            predecessors[lane].forward[lane] = node

        self._size += 1

    def __contains__(self, value: Any) -> bool:
        """
        Membership check.

        Time complexity: O(log n) expected.
        """
        node = self._head
        for lane in range(self._highest_level, -1, -1):
            # Advance while the next node is still short of the target, then
            # drop a lane. Dropping is what keeps us from overshooting.
            while node.forward[lane] is not None and node.forward[lane].value < value:
                node = node.forward[lane]

        # We are now immediately before where `value` would sit in lane 0.
        candidate = node.forward[0]
        return candidate is not None and candidate.value == value

    def to_list(self) -> List[Any]:
        """
        Return the contents as a sorted list.

        Time complexity: O(n) - lane 0 is already every element in sorted
        order, so this is one walk with no comparisons and no sorting.
        """
        return list(self)

    def __iter__(self) -> Iterator[Any]:
        node = self._head.forward[0]
        while node is not None:
            yield node.value
            node = node.forward[0]

    def __len__(self) -> int:
        return self._size

    def _find_predecessors(self, value: Any) -> List[_Node]:
        """
        For every lane, find the last node that comes before `value`.

        Defaults to the head so that lanes above the current height - which are
        empty, and so have no node before `value` - are already correct.

        Time complexity: O(log n) expected.
        """
        predecessors: List[_Node] = [self._head] * (self._max_level + 1)

        node = self._head
        for lane in range(self._highest_level, -1, -1):
            while node.forward[lane] is not None and node.forward[lane].value < value:
                node = node.forward[lane]
            predecessors[lane] = node

        return predecessors

    def _random_level(self) -> int:
        """
        Flip coins to decide how tall a new node should be.

        Returns 0 half the time, 1 a quarter of the time, and so on, which is
        the distribution that makes each lane hold about half of the one below.
        """
        level = 0
        while (
            level < self._max_level
            and random.random() < self._promotion_probability
        ):
            level += 1
        return level

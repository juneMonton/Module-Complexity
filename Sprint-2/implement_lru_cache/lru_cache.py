from typing import Any, Dict, Optional


class _Node:
    """
    One cache entry, and one element of the recency list.

    The node stores its own key as well as its value. That looks redundant -
    the dictionary already maps key to node - but it is what makes eviction
    O(1): when we evict, we find the victim from the TAIL of the list, and we
    then need its key to delete it from the dictionary. Without the key on the
    node we would have to scan the dictionary to find which key pointed at this
    node, which would make eviction O(n).
    """

    __slots__ = ("key", "value", "next", "previous")

    def __init__(self, key: Any, value: Any) -> None:
        self.key = key
        self.value = value
        self.next: Optional["_Node"] = None
        self.previous: Optional["_Node"] = None


class LruCache:
    """
    A fixed-size cache that evicts the least recently used entry.

    The problem: we need two different orderings at once.
      1. Fast lookup BY KEY, to answer get().
      2. Fast lookup BY RECENCY, to know what to evict.

    No single structure gives both cheaply. A dictionary alone gives O(1)
    lookup by key but knows nothing about recency, so finding the least
    recently used entry would mean scanning every entry - O(n). A list ordered
    by recency alone gives O(1) eviction from the end, but finding a key in it
    means walking it - O(n).

    The solution is to keep BOTH, pointing at the same nodes:
      * `_entries` is a dict from key to node, for O(1) lookup by key.
      * `_most_recent` / `_least_recent` are the ends of a doubly linked list
        of those same nodes, ordered by recency, for O(1) eviction.

    The dictionary hands us a node directly, and because the node carries its
    own `next`/`previous` pointers we can unlink it and move it to the front
    without walking anything. That is what keeps every operation O(1) worst
    case rather than O(n).

    The cost is memory: two extra pointers per entry plus the dictionary. That
    is O(limit) space, which is the same order as storing the entries at all -
    a constant-factor cost for turning O(n) operations into O(1).

    Note on the linked list: this file deliberately contains its own small
    doubly linked list rather than importing the one from
    implement_linked_list. The two exercises are independent sibling
    directories with no shared package, so importing across them would depend
    on how the tests happen to be invoked. Keeping this file self-contained
    means it runs the same way however you run it.

    Note on get(): a miss returns None, so a stored value of None is
    indistinguishable from an absent key. That is the contract the supplied
    tests describe. A sentinel object, or a separate `contains` method, would
    be the way to lift that restriction if it ever mattered.
    """

    def __init__(self, limit: int) -> None:
        if limit < 1:
            raise ValueError(f"limit must be at least 1, got {limit}")

        self._limit = limit
        self._entries: Dict[Any, _Node] = {}
        self._most_recent: Optional[_Node] = None
        self._least_recent: Optional[_Node] = None

    def get(self, key: Any) -> Any:
        """
        Look up the value previously associated with key, or None.

        A successful get counts as a use, so the entry is moved to the most
        recent end of the list.

        Time complexity: O(1) - one dict lookup plus a fixed number of pointer
        updates.
        """
        node = self._entries.get(key)
        if node is None:
            return None

        self._mark_as_most_recent(node)
        return node.value

    def set(self, key: Any, value: Any) -> None:
        """
        Associate value with key, evicting the least recently used entry if
        that would take the cache over its limit.

        Setting counts as a use, so the entry ends up as the most recent.

        Time complexity: O(1) - dict operations are O(1), and eviction reads
        the tail of the recency list directly rather than searching for it.
        """
        existing = self._entries.get(key)
        if existing is not None:
            # Updating an existing key never changes the size, so nothing is
            # evicted - we just refresh the value and the recency.
            existing.value = value
            self._mark_as_most_recent(existing)
            return

        if len(self._entries) >= self._limit:
            self._evict_least_recent()

        node = _Node(key, value)
        self._entries[key] = node
        self._push_front(node)

    def _evict_least_recent(self) -> None:
        """
        Drop the entry at the least recent end of the list.

        Time complexity: O(1) - the tail pointer means we never search for the
        victim, and the node carries its own key so removing it from the dict
        is a direct delete.
        """
        victim = self._least_recent
        if victim is None:
            return

        self._unlink(victim)
        del self._entries[victim.key]

    def _mark_as_most_recent(self, node: _Node) -> None:
        """Move an existing node to the front of the recency list. O(1)."""
        if node is self._most_recent:
            return

        self._unlink(node)
        self._push_front(node)

    def _push_front(self, node: _Node) -> None:
        """Insert a detached node at the most recent end. O(1)."""
        node.previous = None
        node.next = self._most_recent

        if self._most_recent is not None:
            self._most_recent.previous = node
        self._most_recent = node

        if self._least_recent is None:
            # First entry in an empty list, so it is both ends at once.
            self._least_recent = node

    def _unlink(self, node: _Node) -> None:
        """Detach a node from the recency list, fixing up both ends. O(1)."""
        if node.previous is None:
            self._most_recent = node.next
        else:
            node.previous.next = node.next

        if node.next is None:
            self._least_recent = node.previous
        else:
            node.next.previous = node.previous

        node.next = None
        node.previous = None

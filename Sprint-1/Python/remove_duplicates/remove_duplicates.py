from typing import Hashable, List, Sequence, TypeVar

ItemType = TypeVar("ItemType", bound=Hashable)


def remove_duplicates(values: Sequence[ItemType]) -> List[ItemType]:
    """
    Remove duplicate values from a sequence, preserving the order of the first occurrence of each value.

    ORIGINAL IMPLEMENTATION
    -----------------------
        unique_items = []
        for value in values:
            is_duplicate = False
            for existing in unique_items:
                if value == existing:
                    is_duplicate = True
                    break
            if not is_duplicate:
                unique_items.append(value)
        return unique_items

    Where the complexity came from:
    The inner `for existing in unique_items` loop is a linear scan, and it runs
    once for every value in the input. As `unique_items` grows, each new value
    is compared against everything kept so far. The worst case is an input with
    no duplicates at all, where the k-th value costs k-1 comparisons:
    0 + 1 + 2 + ... + (n-1) = n(n-1)/2 comparisons, i.e. O(n**2).

    Time complexity: O(n**2)
    Space complexity: O(n) for the output list
    Optimal time complexity: O(n)

    REFACTOR
    --------
    The nested scan only answers one question: "have I seen this value before?"
    A list answers that in O(n) because it has to walk its contents. A set
    answers it in O(1) on average, because it hashes the value and jumps
    straight to the right bucket. Swapping the membership test from a list scan
    to a set lookup collapses the nested loop into a single pass.

    The output list is still built in input order, so the "first occurrence
    wins" ordering guarantee is unchanged.

    Time complexity: O(n) - one pass, O(1) average work per value
    Space complexity: O(n) - the `seen` set plus the output list (the output
                      was already O(n), so the set does not change the order
                      of growth)

    This is optimal: we cannot know whether the last value is a duplicate
    without having looked at every value, so O(n) is the lower bound.

    Trade-off: the set requires values to be hashable, whereas the original
    only required them to support `==`. That rules out unhashable values such
    as lists or dicts. For a de-duplication helper this is the normal and
    expected contract - reflected in the `Hashable` bound on ItemType above -
    and it buys an O(n**2) -> O(n) improvement.
    """
    seen = set()
    unique_items: List[ItemType] = []

    for value in values:
        if value not in seen:
            seen.add(value)
            unique_items.append(value)

    return unique_items

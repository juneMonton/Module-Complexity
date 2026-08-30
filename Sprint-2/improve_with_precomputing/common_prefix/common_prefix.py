from typing import List


def find_longest_common_prefix(strings: List[str]):
    """
    find_longest_common_prefix returns the longest string common at the start of any two strings in the passed list.

    In the event that an empty list, a list containing one string, or a list of strings with no common prefixes is passed, the empty string will be returned.

    THE ORIGINAL
    ------------
        longest = ""
        for string_index, string in enumerate(strings):
            for other_string in strings[string_index+1:]:
                common = find_common_prefix(string, other_string)
                if len(common) > len(longest):
                    longest = common
        return longest

    This compares every string against every other string - n * (n - 1) / 2
    pairs - and each comparison costs up to L, the length of a string.

    Time complexity:  O(n**2 * L)
    Space complexity: O(n * L), because `strings[string_index+1:]` copies the
                      remainder of the list on every iteration of the outer
                      loop

    For the supplied test of 1,000,000 strings that is roughly 5 * 10**11
    pairs. At even 10 million pairs a second it would run for over a day, so
    test_really_long_list could never finish.

    THE PRECOMPUTING: SORT FIRST
    ----------------------------
    The quadratic loop exists because we do not know which pairs are worth
    comparing, so we try all of them. Sorting is the precomputation that tells
    us: once the list is in lexicographic order, strings that share a long
    prefix are neighbours, because a shared prefix is exactly what sorting
    groups together.

    That lets us skip almost every pair. Concretely, for any i < j in a sorted
    list:

        LCP(s[i], s[j]) = min over k in [i, j) of LCP(s[k], s[k+1])

    A prefix shared by two strings must be shared by everything between them,
    and the minimum of a set is no larger than any of its members. So the
    longest prefix shared by ANY pair is always achieved by some ADJACENT
    pair - checking the other pairs cannot beat it, and is wasted work.

    We therefore sort once, then make a single pass over the n - 1 adjacent
    pairs. Correctness is unchanged; we have only stopped examining pairs that
    provably cannot win.

    Time complexity:  O(n * L * log n)
                      Sorting does O(n log n) comparisons, each costing up to
                      O(L) since comparing two strings compares characters.
                      The pass afterwards is O(n * L), which is dominated by
                      the sort.
    Space complexity: O(n) for the sorted copy - pointers to the existing
                      strings, not copies of them. This is BELOW the original's
                      O(n * L), because the repeated slicing has gone.

    Note the trade here runs the opposite way to the usual "spend memory to
    save time": we spend less memory AND less time. The original's slicing was
    not buying anything.

    The input list is not mutated - `sorted` returns a new list, where
    `list.sort` would reorder the caller's data underneath them.
    """
    # Fewer than two strings means there are no pairs, so there is no common
    # prefix to find. This also keeps the loop below simple.
    if len(strings) < 2:
        return ""

    ordered = sorted(strings)

    longest = ""
    for index in range(len(ordered) - 1):
        common = find_common_prefix(ordered[index], ordered[index + 1])
        if len(common) > len(longest):
            longest = common
    return longest


def find_common_prefix(left: str, right: str) -> str:
    min_length = min(len(left), len(right))
    for i in range(min_length):
        if left[i] != right[i]:
            return left[:i]
    return left[:min_length]

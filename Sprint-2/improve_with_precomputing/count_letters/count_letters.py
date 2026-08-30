def count_letters(s: str) -> int:
    """
    count_letters returns the number of letters which only occur in upper case in the passed string.

    THE ORIGINAL
    ------------
        only_upper = set()
        for letter in s:
            if is_upper_case(letter):
                if letter.lower() not in s:
                    only_upper.add(letter)
        return len(only_upper)

    The loop over `s` is O(n) and looks like the whole cost, but the real
    expense is hidden inside it. `letter.lower() not in s` is a substring
    search over the ENTIRE string, so it is O(n) on its own - and it runs once
    for every upper case character in the input.

    That gives O(n) characters * O(n) search = O(n**2). Worse, the work is
    almost entirely repeated: asking "is there a lower case 'a' anywhere in
    s?" gives the same answer every single time it is asked, and the original
    re-scans all n characters to re-derive it. On the supplied 10,000,000
    character test that is on the order of 10**13 character comparisons, which
    is why test_long_string could never finish.

    Time complexity:  O(n**2)
    Space complexity: O(1) - `only_upper` is bounded by the alphabet, not by n

    THE PRECOMPUTING
    ----------------
    Every one of those repeated scans is answering the same question: "which
    characters appear in s at all?" That does not change while we work, so we
    can answer it once, up front, and then reuse the answer.

    Building `characters_present = set(s)` costs a single O(n) pass. After
    that, "is the lower case version of this letter present?" is an O(1) hash
    lookup instead of an O(n) scan. The repeated linear searches disappear.

    Iterating over the SET rather than the string is the second saving. The
    original checked every character of the input, including the same letter
    thousands of times over. The set holds each distinct character once, so
    the second loop runs at most as many times as there are distinct
    characters - a small constant for text, and never more than n.

    Time complexity:  O(n) - one pass to build the set, then O(1) work per
                      distinct character
    Space complexity: O(k), where k is the number of distinct characters. This
                      is bounded by the alphabet in practice, and never worse
                      than O(n).

    O(n) is optimal here: a letter appearing only once, at the very end of the
    string, changes the answer, so no correct implementation can avoid reading
    every character at least once.

    Behaviour is unchanged. For a single character, `ch not in s` and
    `ch not in set(s)` ask exactly the same question, and counting distinct
    characters is what the original's `only_upper` set was doing too.
    """
    # Precomputed once, then reused for every lookup below.
    characters_present = set(s)

    return sum(
        1
        for character in characters_present
        if is_upper_case(character) and character.lower() not in characters_present
    )


def is_upper_case(letter: str) -> bool:
    return letter == letter.upper()

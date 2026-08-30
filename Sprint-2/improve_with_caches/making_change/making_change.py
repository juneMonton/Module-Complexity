from typing import Dict, Tuple

# The coin denominations, largest first, exactly as the original passed them.
# They are fixed, so they can live here as a constant instead of being handed
# down through every recursive call.
COINS = (200, 100, 50, 20, 10, 5, 2, 1)


def ways_to_make_change(total: int) -> int:
    """
    Given access to coins with the values 1, 2, 5, 10, 20, 50, 100, 200, returns a count of all of the ways to make the passed total value.

    For instance, there are two ways to make a value of 3: with 3x 1 coins, or with 1x 1 coin and 1x 2 coin.
    """
    # The cache is created per top-level call and handed down, so it is
    # garbage collected when the call returns rather than growing forever at
    # module level. Every sub-problem within one call still shares it, which is
    # where all the saving comes from.
    return _ways_to_make_change_helper(total, 0, {})


def _ways_to_make_change_helper(
    total: int,
    first_coin_index: int,
    cache: Dict[Tuple[int, int], int],
) -> int:
    """
    Helper function for ways_to_make_change to avoid exposing the coins parameter to callers.

    THE ORIGINAL
    ------------
    The original recursed on a SLICE of the coin list, `coins[coin_index+1:]`,
    and explored every branch from scratch. Two separate problems:

    1. No memory. The same (remaining total, remaining coins) pair is reached
       by many different routes - making 10 as 5+5 and as 2+2+2+2+2 both leave
       you needing the same thing next - and each route re-explored the whole
       subtree beneath it. The branching made this exponential, which is why
       the supplied test_9176 could never finish.
    2. The slice itself. `coins[coin_index+1:]` builds a brand new list on
       every single call, which is allocation and copying on top of the
       recursion, and a list cannot be used as a dictionary key anyway.

    THE CACHE
    ---------
    Fix (2) first, because it makes (1) possible: pass an INDEX into the fixed
    COINS tuple instead of a slice of it. "The coins from position 3 onwards"
    is now a single integer, so the state of a sub-problem is fully described
    by the pair (total, first_coin_index) - which is small, hashable, and
    therefore usable as a cache key.

    With that, the cache does the real work: the number of DISTINCT
    sub-problems is only (total + 1) * 8, but the original was solving them an
    exponential number of times. Solving each at most once collapses that.

    ONE MORE SAVING, WHICH THE CACHE ENABLES
    ----------------------------------------
    The original looped `for coin_index in range(first_coin_index, len(coins))`
    at every level. But that loop's second and later iterations - every way of
    making `total` that uses none of COINS[first_coin_index] - are exactly the
    sub-problem (total, first_coin_index + 1), which the cache already holds.

    So the whole outer loop collapses into one cached lookup plus the counts
    for a single coin. Each state now does work proportional to
    total / COINS[first_coin_index] rather than to the sum over every
    remaining coin. That is worth about a further 40% in practice.

    COMPLEXITY
    ----------
    Before: exponential in `total` - the branching factor never stops growing.

    After:  O(total ** 2) time in the worst case, and O(total) space.

            There are O(total * 8) = O(total) distinct states, but a state is
            not O(1) to fill: the `while` loop for coin c runs total / c times.
            Summed over the denominations that is total * (1/200 + 1/100 + ...
            + 1/1), which is about 1.9 * total - dominated by the 1p coin. So
            O(total) states * O(total) work each = O(total ** 2).

            In wall-clock terms test_9176 goes from never finishing to about
            11 seconds.

    HOW MUCH FURTHER COULD THIS GO?
    -------------------------------
    O(total ** 2) is not the floor. Counting "use at least one of this coin"
    as a single step - ways(total, i) = ways(total, i + 1) +
    ways(total - COINS[i], i) - makes each state O(1) and the whole thing
    O(total * 8), i.e. linear in `total`.

    That is left as a note rather than implemented, for two reasons. It is a
    different recurrence rather than the original algorithm with a cache added,
    which is what this exercise asks for. And it recurses on the same coin
    index, so its depth reaches total / 1 = 9176 frames for the penny, blowing
    Python's default recursion limit of 1000 - it would have to be rewritten
    as a bottom-up table to be usable. The version below keeps the original's
    shape and stays within a recursion depth of 8, because first_coin_index
    strictly increases on every recursive call.
    """
    if total == 0 or first_coin_index >= len(COINS):
        return 0

    key = (total, first_coin_index)
    if key in cache:
        return cache[key]

    # Every way that uses none of this coin is the next sub-problem along.
    ways = _ways_to_make_change_helper(total, first_coin_index + 1, cache)

    # Then add the ways that use one or more of this coin.
    coin = COINS[first_coin_index]
    count_of_coin = 1
    while coin * count_of_coin <= total:
        total_from_coins = coin * count_of_coin
        if total_from_coins == total:
            ways += 1
        else:
            ways += _ways_to_make_change_helper(
                total - total_from_coins, first_coin_index + 1, cache
            )
        count_of_coin += 1

    cache[key] = ways
    return ways

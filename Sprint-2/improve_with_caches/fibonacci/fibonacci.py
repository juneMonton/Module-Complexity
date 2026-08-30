# Values we have already worked out, kept between calls.
#
# This is the cache the exercise asks for, written out by hand rather than
# reached for with functools.cache. Fibonacci numbers never change, so a result
# once computed is valid forever and there is no invalidation to think about.
_known_results = {}


def fibonacci(n):
    """
    Return the nth Fibonacci number.

    THE ORIGINAL
    ------------
        def fibonacci(n):
            if n <= 1:
                return n
            return fibonacci(n - 1) + fibonacci(n - 2)

    The recursion is correct but it recomputes the same values over and over.
    Sketching the call tree for fibonacci(5) shows the problem:

        fib(5)
        |- fib(4)
        |  |- fib(3)
        |  |  |- fib(2) ...
        |  |  \\- fib(1)
        |  \\- fib(2)          <- computed again
        \\- fib(3)             <- the whole subtree computed again

    Each call spawns two more, so the tree roughly doubles in size with every
    step down. That is O(2**n) time. fibonacci(200) is not slow, it is
    impossible: it would take more calls than there are atoms available to
    count them with, so the supplied test_200 could never finish.

    Time complexity:  O(2**n)
    Space complexity: O(n) for the call stack

    THE CACHE
    ---------
    There are only n distinct sub-problems here - fib(0) through fib(n) - but
    the naive version solves them an exponential number of times. Remembering
    each result the first time we work it out means every later request for it
    is a dictionary lookup instead of an entire subtree of recursion.

    Once every value is computed at most once, the total work is proportional
    to the number of distinct values, so the exponential collapses to linear.

    Time complexity:  O(n) - each of the n values is computed once, and each
                      costs O(1) given its two predecessors. (Strictly, the
                      additions grow past machine word size for large n, so the
                      true cost is a little above linear; that is a detail
                      below what Big O is describing here.)
    Space complexity: O(n) for the cache, plus O(n) for the call stack.

    This is the memory-for-speed trade the exercise is about: we spend O(n)
    space we did not use before, and get O(2**n) -> O(n) in return. At n = 200
    that is the difference between "never finishes" and "instant".

    The cache lives at module level, so it also persists across separate calls
    - the supplied tests ask for fibonacci(10) and then fibonacci(200), and the
    second call reuses everything the first one worked out.

    Note: this is still recursive, so a first call with a very large n can hit
    Python's recursion limit (~1000 frames by default) before the cache can
    help. Filling the cache with a bottom-up loop instead would avoid that
    entirely and use O(1) stack, at the cost of no longer looking like the
    original. The tests only go to 200, so the recursive shape is kept here to
    keep the comparison with the original honest.
    """
    # Kept exactly as the original had it, and deliberately checked BEFORE the
    # cache. The original returns n for any n <= 1, including negatives, and
    # caching cannot be allowed to change that: without this guard, a negative
    # n would recurse downwards forever.
    if n <= 1:
        return n

    if n in _known_results:
        return _known_results[n]

    result = fibonacci(n - 1) + fibonacci(n - 2)
    _known_results[n] = result
    return result

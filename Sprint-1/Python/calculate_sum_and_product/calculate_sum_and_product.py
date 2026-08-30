from typing import Dict, List


def calculate_sum_and_product(input_numbers: List[int]) -> Dict[str, int]:
    """
    Calculate the sum and product of integers in a list.

    Note: the sum is every number added together
    and the product is every number multiplied together
    so for example: [2, 3, 5] would return
    {
        "sum": 10, // 2 + 3 + 5
        "product": 30 // 2 * 3 * 5
    }

    ORIGINAL IMPLEMENTATION
    -----------------------
        if not input_numbers:
            return {"sum": 0, "product": 1}

        sum = 0
        for current_number in input_numbers:
            sum += current_number

        product = 1
        for current_number in input_numbers:
            product *= current_number

        return {"sum": sum, "product": product}

    Where the cost came from:
    Two separate loops, each visiting all n numbers, for 2n steps in total.
    Crucially these loops are SEQUENTIAL, not NESTED. Sequential loops add
    (n + n = 2n) whereas nested loops multiply (n * n). Big O drops constant
    factors, so 2n and n are both O(n): the original was already linear.

    Time complexity: O(n)
    Space complexity: O(1) - two accumulators, plus the fixed-size result dict
    Optimal time complexity: O(n)

    CAN THE COMPLEXITY BE REDUCED? NO.
    ----------------------------------
    O(n) is already the lower bound for this problem. Both results depend on
    every element: changing any single number changes both the sum and the
    product, so a correct answer cannot be produced without reading all n
    inputs at least once. No algorithm can beat O(n) here, and the original was
    already there. Unlike the other tasks in this sprint, there is no hidden
    nested loop to remove.

    WHAT THE REFACTOR ACTUALLY IMPROVES
    -----------------------------------
    The refactor is honest about being a constant-factor and readability win,
    not a complexity win:

    1. One pass instead of two - 2n steps become n. Same O(n), but half the
       traversals and half the memory-cache pressure. Worth doing, but it is
       NOT a Big O improvement and should not be claimed as one.
    2. The empty-list special case is deleted. It was dead weight: with no
       iterations the accumulators keep their initial values and the function
       already returns {"sum": 0, "product": 1}. Fewer branches, same result.
    3. `sum` is renamed to `total`. The original shadowed Python's built-in
       `sum()` inside the function, which is a correctness hazard as soon as
       anyone tries to use the built-in there.

    Time complexity: O(n) - unchanged, and already optimal
    Space complexity: O(1) - unchanged
    """
    total = 0
    product = 1

    for current_number in input_numbers:
        total += current_number
        product *= current_number

    return {"sum": total, "product": product}

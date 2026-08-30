/**
 * Find if there is a pair of numbers that sum to a given target value.
 *
 * ---------------------------------------------------------------------------
 * ORIGINAL IMPLEMENTATION
 * ---------------------------------------------------------------------------
 *   for (let i = 0; i < numbers.length; i++) {
 *     for (let j = i + 1; j < numbers.length; j++) {
 *       if (numbers[i] + numbers[j] === target) return true;
 *     }
 *   }
 *   return false;
 *
 * Where the complexity came from:
 * The inner loop is nested inside the outer loop, so every element is compared
 * against every element after it. That is n * (n - 1) / 2 comparisons, which
 * simplifies to O(n^2). The early `return true` helps on lucky inputs, but the
 * worst case (no pair exists) still runs every comparison.
 *
 * Time Complexity: O(n^2)
 * Space Complexity: O(1) - only the two loop counters
 * Optimal Time Complexity: O(n)
 *
 * ---------------------------------------------------------------------------
 * REFACTOR
 * ---------------------------------------------------------------------------
 * The insight is that we do not need to search for a partner - we can compute
 * it. For any number, the only value that completes the pair is
 * `target - number`. So instead of scanning ahead for that value, we scan once
 * and remember every number we have already seen in a Set.
 *
 * At each step we ask "have I already seen the number this one needs?" That is
 * an O(1) hash lookup rather than an O(n) scan, which collapses the nested loop
 * into a single pass.
 *
 * Checking before adding is what keeps the answer correct: a number can never
 * pair with itself, because it is only added to the Set after its own check.
 * Genuine duplicates still work - in [3, 3] with target 6, the first 3 is in
 * the Set by the time the second 3 is checked.
 *
 * Time Complexity: O(n) - one pass, O(1) work per item
 * Space Complexity: O(n) - the Set can hold every number in the worst case
 *
 * This is optimal for time: we must look at each number at least once to know
 * whether a pair exists, so O(n) is the lower bound.
 *
 * Trade-off worth noting: we spend O(n) space to buy O(n) time. If memory were
 * the scarce resource, sorting and walking two pointers inward would solve this
 * in O(n log n) time with O(1) extra space. Here time is the thing growing
 * quadratically, so the Set is the better trade.
 *
 * @param {Array<number>} numbers - Array of numbers to search through
 * @param {number} target - Target sum to find
 * @returns {boolean} True if pair exists, false otherwise
 */
export function hasPairWithSum(numbers, target) {
  const seenNumbers = new Set();

  for (const number of numbers) {
    if (seenNumbers.has(target - number)) {
      return true;
    }
    seenNumbers.add(number);
  }

  return false;
}

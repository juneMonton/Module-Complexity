/**
 * Finds common items between two arrays.
 *
 * ---------------------------------------------------------------------------
 * ORIGINAL IMPLEMENTATION
 * ---------------------------------------------------------------------------
 *   export const findCommonItems = (firstArray, secondArray) => [
 *     ...new Set(firstArray.filter((item) => secondArray.includes(item))),
 *   ];
 *
 * Where the complexity came from:
 * `filter` visits each of the n items in firstArray once, but the callback
 * calls `secondArray.includes(item)`, and `includes` is a linear scan of
 * secondArray. So every one of the n items can trigger up to m comparisons.
 * That nested scan (a hidden loop inside a loop) is the bottleneck.
 *
 * Time Complexity: O(n * m)
 * Space Complexity: O(k), where k is the number of common items kept by the Set
 * Optimal Time Complexity: O(n + m)
 *
 * ---------------------------------------------------------------------------
 * REFACTOR
 * ---------------------------------------------------------------------------
 * The repeated linear scan of secondArray is pure waste: secondArray never
 * changes, so we pay to re-read it n times. Building a Set from secondArray
 * once turns each membership test from an O(m) scan into an O(1) hash lookup.
 * A second Set tracks what we have already emitted, which removes duplicates
 * in a single pass instead of collecting them and de-duplicating afterwards.
 *
 * We trade memory for speed: O(m) extra space buys us an O(n * m) -> O(n + m)
 * time improvement. That is a good trade, because time is what was growing
 * quadratically here.
 *
 * Time Complexity: O(n + m) - O(m) to build the lookup Set, O(n) to scan firstArray
 * Space Complexity: O(m + k) - the lookup Set plus the result
 *
 * This is optimal: any correct answer must look at every item of both inputs
 * at least once, so O(n + m) is the lower bound.
 *
 * Behaviour is unchanged: `Set.prototype.has` and `Array.prototype.includes`
 * both compare with SameValueZero, and results are still returned in order of
 * first appearance in firstArray.
 *
 * @param {Array} firstArray - First array to compare
 * @param {Array} secondArray - Second array to compare
 * @returns {Array} Array containing unique common items
 */
export const findCommonItems = (firstArray, secondArray) => {
  const secondArrayItems = new Set(secondArray);
  const alreadyAdded = new Set();
  const commonItems = [];

  for (const item of firstArray) {
    if (secondArrayItems.has(item) && !alreadyAdded.has(item)) {
      alreadyAdded.add(item);
      commonItems.push(item);
    }
  }

  return commonItems;
};

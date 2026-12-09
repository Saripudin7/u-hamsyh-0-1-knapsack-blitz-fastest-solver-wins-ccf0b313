# SPDX-License-Identifier: MIT
"""Exact 0/1 knapsack solver for the make.fun bounty.

Reads one batch of cases from /input/<id>.in (or $MAKEFUN_INPUT_DIR)
and writes one answer line per case to /output/<id>.out
(or $MAKEFUN_OUTPUT_DIR). Standard input is never read and standard
output is never used for answers.

For every case the solver picks, case by case, the exact method that
is cheapest under the bound that case meets:

* every usable item fits  -> the answer is the sum of the values;
* n * W small             -> DP over capacities;
* n * total value small   -> DP over values (min weight per value);
* n <= 30                 -> meet in the middle;
* anything else           -> a Pareto-frontier DP (always exact).

Only the Python standard library is used, and no network access.
"""

import os
from bisect import bisect_right

# Upper bound the rules guarantee for the two DP tables.
_DP_LIMIT = 2_000_000


def _solve_capacity(items, capacity):
    """DP over capacities: dp[w] = best value with weight exactly <= w.

    The inner step is a list comprehension, so the per-cell work runs
    at C speed instead of in a Python loop.
    """
    dp = [0] * (capacity + 1)
    for weight, value in items:
        room = capacity + 1 - weight
        dp[weight:] = [
            a if a > b + value else b + value
            for a, b in zip(dp[weight:], dp[:room])
        ]
    return dp[capacity]


def _solve_value(items, total_value, capacity):
    """DP over values: dp[v] = least weight reaching value v.

    Returns the largest v whose least weight fits the capacity.
    """
    unreachable = capacity + 1
    dp = [unreachable] * (total_value + 1)
    dp[0] = 0
    for weight, value in items:
        room = total_value + 1 - value
        dp[value:] = [
            a if a < b + weight else b + weight
            for a, b in zip(dp[value:], dp[:room])
        ]
    best = 0
    for value, weight in enumerate(dp):
        if weight <= capacity and value > best:
            best = value
    return best


def _subsets(items, capacity):
    """All (weight, value) pairs of subsets that fit the capacity."""
    pairs = [(0, 0)]
    for weight, value in items:
        pairs += [
            (w + weight, v + value)
            for w, v in pairs
            if w + weight <= capacity
        ]
    return pairs


def _solve_meet_in_middle(items, capacity):
    """Meet in the middle: split the items, enumerate both halves."""
    half = len(items) // 2
    left = _subsets(items[:half], capacity)
    right = _subsets(items[half:], capacity)
    right.sort()
    # Keep only the Pareto-best right pairs: weight ascending, and
    # value strictly increasing, so a binary search finds the best
    # right partner for any weight left over.
    right_weights = []
    right_values = []
    best_value = -1
    for weight, value in right:
        if value > best_value:
            right_weights.append(weight)
            right_values.append(value)
            best_value = value
    best = 0
    for weight, value in left:
        index = bisect_right(right_weights, capacity - weight) - 1
        if index >= 0:
            total = value + right_values[index]
            if total > best:
                best = total
    return best


def _solve_frontier(items, capacity):
    """Pareto-frontier DP: keep only (weight, value) pairs no other pair
    beats. Always exact; used when no other method's bound applies."""
    frontier = [(0, 0)]
    for weight, value in items:
        grown = [
            (w + weight, v + value)
            for w, v in frontier
            if w + weight <= capacity
        ]
        merged = sorted(frontier + grown)
        frontier = []
        best_value = -1
        for w, v in merged:
            if v > best_value:
                frontier.append((w, v))
                best_value = v
    return frontier[-1][1]


def solve_case(items, capacity):
    """Exact maximum total value of one 0/1 knapsack case."""
    if capacity == 0 or not items:
        return 0
    usable = [
        (weight, value)
        for weight, value in items
        if weight <= capacity and value > 0
    ]
    if not usable:
        return 0
    total_weight = sum(weight for weight, _ in usable)
    total_value = sum(value for _, value in usable)
    if total_weight <= capacity:
        return total_value
    count = len(usable)
    total_value = sum(value for _, value in usable)
    cost_capacity = count * capacity
    cost_value = count * total_value
    if count <= 30 and cost_capacity > _DP_LIMIT and cost_value > _DP_LIMIT:
        return _solve_meet_in_middle(usable, capacity)
    if cost_capacity <= _DP_LIMIT and cost_capacity <= cost_value:
        return _solve_capacity(usable, capacity)
    if cost_value <= _DP_LIMIT:
        return _solve_value(usable, total_value, capacity)
    return _solve_frontier(usable, capacity)


def main():
    input_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    names = sorted(
        name for name in os.listdir(input_dir) if name.endswith(".in")
    )
    input_name = names[0]
    case_id = input_name[:-3]
    with open(os.path.join(input_dir, input_name), "rb") as handle:
        numbers = list(map(int, handle.read().split()))
    position = 0
    case_count = numbers[position]
    position += 1
    answers = []
    for _ in range(case_count):
        item_count = numbers[position]
        capacity = numbers[position + 1]
        position += 2
        items = []
        for _ in range(item_count):
            items.append((numbers[position], numbers[position + 1]))
            position += 2
        answers.append(str(solve_case(items, capacity)))
    os.makedirs(output_dir, exist_ok=True)
    with open(
        os.path.join(output_dir, case_id + ".out"), "w", encoding="ascii"
    ) as handle:
        handle.write("\n".join(answers))
        handle.write("\n")


if __name__ == "__main__":
    main()

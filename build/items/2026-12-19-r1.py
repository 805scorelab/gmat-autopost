"""The average of 7 consecutive even integers is 40. What is the largest of them?
With an odd count of evenly spaced numbers, the average is the middle number: 40 is the 4th of 7.
The largest is 3 steps of 2 above it: 40 + 6 = 46 (C).
Trap: A (43), adding 3 steps of 1 and forgetting the numbers are even. B (44) is 2 steps; D (47) is not even;
E (52) adds 6 steps of 2 (counts from the smallest instead of the middle)."""
def _brute():
    for a in range(-200, 200, 2):
        nums = [a + 2 * k for k in range(7)]
        if sum(nums) == 7 * 40:
            return max(nums)
ITEM = dict(kind="PS", choices={"A": 43, "B": 44, "C": 46, "D": 47, "E": 52}, answer="C", compute=_brute)

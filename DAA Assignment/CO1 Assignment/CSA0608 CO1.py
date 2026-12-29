"""
CSA06 - Design and Analysis of Algorithms
CO1 Assignment - Scalability Audit of ShopSphere

This program counts the basic operations of each module and compares the
counts with the formulas used in the report.

How to run:  python CO1_ShopSphere_Audit.py
(needs Python 3, no extra libraries)
"""

import math
import random
import time

RATE = 10 ** 8     # basic operations per second (assumed value, change it if needed)
WINDOW = 10 * 60   # nightly window in seconds (10 minutes)


def heading(text):
    print()
    print("=" * 70)
    print(text)
    print("=" * 70)


# ----------------------------------------------------------------------
# M1 - Duplicate-Listing Detector
# ----------------------------------------------------------------------
def make_products(n):
    # makes n random products, each one is a (title, seller) pair
    products = []
    for k in range(n):
        title = "title" + str(random.randint(0, n // 2))
        seller = "seller" + str(random.randint(0, 20))
        products.append((title, seller))
    return products


def m1_brute_force(products):
    # compares every product with every later product (same as the question)
    n = len(products)
    comparisons = 0
    duplicates = set()
    for i in range(0, n - 1):
        for j in range(i + 1, n):
            comparisons = comparisons + 1      # basic operation
            if products[i] == products[j]:
                duplicates.add(j)
    return comparisons, duplicates


def m1_with_hash(products):
    # redesign: remember every product already seen in a set
    seen = set()
    duplicates = set()
    for index in range(len(products)):
        if products[index] in seen:
            duplicates.add(index)
        else:
            seen.add(products[index])
    return duplicates


# ----------------------------------------------------------------------
# M2 - API Rate Limiter
# ----------------------------------------------------------------------
def m2_count(n):
    i = 1
    audits = 0
    passes = 0
    while i < n:
        passes = passes + 1
        for j in range(i):
            audits = audits + 1                # basic operation
        i = i * 2
    return audits, passes


# ----------------------------------------------------------------------
# M3 - Search (S2 = binary search)
# ----------------------------------------------------------------------
def binary_search_loop(a, key):
    # iterative version: returns (index, number of comparisons)
    low = 0
    high = len(a) - 1
    comparisons = 0
    while low <= high:
        mid = (low + high) // 2
        comparisons = comparisons + 1
        if a[mid] == key:
            return mid, comparisons
        elif a[mid] < key:
            low = mid + 1
        else:
            high = mid - 1
    return -1, comparisons


def binary_search_recursive(a, key, low, high, depth):
    # recursive version: returns (index, comparisons, deepest call level)
    if low > high:
        return -1, 0, depth - 1
    mid = (low + high) // 2
    if a[mid] == key:
        return mid, 1, depth
    if a[mid] < key:
        index, count, deepest = binary_search_recursive(a, key, mid + 1, high, depth + 1)
    else:
        index, count, deepest = binary_search_recursive(a, key, low, mid - 1, depth + 1)
    return index, count + 1, deepest


# ----------------------------------------------------------------------
# Recurrences (all with T(1) = 1)
# ----------------------------------------------------------------------
def t_s2(n):
    if n == 1:
        return 1
    return t_s2(n // 2) + 1


def t_m4_current(n):
    if n == 1:
        return 1
    return 4 * t_m4_current(n // 2) + n


def t_m4_redesign(n):
    if n == 1:
        return 1
    return 2 * t_m4_redesign(n // 2) + n


def t_m5(n):
    if n == 1:
        return 1
    return 2 * t_m5(n // 2) + n * int(math.log2(n))


# ----------------------------------------------------------------------
# Other formulas
# ----------------------------------------------------------------------
def s1_average(n, p):
    # average comparisons of sequential search, key present with probability p
    return p * (n + 1) / 2 + n * (1 - p)


def s2_average_found(n):
    # average comparisons of a successful binary search.
    # Level 1 of the search tree has 1 entry, level 2 has 2, level 3 has 4 ...
    total = 0
    remaining = n
    level = 1
    entries = 1
    while remaining > 0:
        used = min(entries, remaining)
        total = total + used * level
        remaining = remaining - used
        entries = entries * 2
        level = level + 1
    return total / n


def f(n):
    # cost of the report generator
    return 3 * n * n + 10 * n * math.log2(n) + 50


# ======================================================================
# Main program
# ======================================================================
random.seed(1)

# ---------------------------------------------------------------- (b) M1
heading("(b) M1: comparisons = n(n-1)/2")
print("      n     counted    formula   same?")
for n in [5, 10, 100, 1000]:
    counted, duplicates = m1_brute_force(make_products(n))
    formula = n * (n - 1) // 2
    print(f"{n:>7} {counted:>10} {formula:>10}   {counted == formula}")
print()
print(f"n = 100,000   : {100000 * 99999 // 2:,} comparisons")
print(f"n = 1,000,000 : {1000000 * 999999 // 2:,} comparisons")
print("Time is Theta(n^2), extra space is Theta(1).")

# ---------------------------------------------------------------- (b) M2
heading("(b) M2: Audit operations = 2^ceil(log2 n) - 1")
print("        n  passes   audits   formula     n log n")
for n in [100, 1024, 1025, 100000, 1000000]:
    audits, passes = m2_count(n)
    formula = 2 ** math.ceil(math.log2(n)) - 1
    n_log_n = round(n * math.log2(n))
    print(f"{n:>9,} {passes:>7} {audits:>8,} {formula:>9,} {n_log_n:>11,}")
print()
audits, passes = m2_count(1024)
print(f"n = 1,024: passes = {passes}, audits = {audits} (this is n - 1)")
print("The count is close to n, not n log n, so M2 is Theta(n).")

# ---------------------------------------------------------------- (c) S2
heading("(c) S2: T(n) = T(n/2) + 1 gives log2(n) + 1")
print("        n   recurrence   floor(log2 n)+1")
for n in [1, 2, 4, 8, 1024, 1000000]:
    print(f"{n:>9,} {t_s2(n):>12} {math.floor(math.log2(n)) + 1:>17}")
print()
numbers = list(range(1, 1000001))     # sorted catalogue of 1,000,000 items
index, count = binary_search_loop(numbers, 1000000)
print(f"Iterative : index {index}, comparisons {count}, extra space O(1)")
index, count, depth = binary_search_recursive(numbers, 1000000, 0, len(numbers) - 1, 1)
print(f"Recursive : index {index}, comparisons {count}, call depth {depth}, stack space O(log n)")

# ---------------------------------------------------------------- (d) M4, M5
heading("(d) M4 and M5: recurrence value compared with the formula")
print("M4 current  : 2n^2 - n")
print("M4 redesign : n(log2 n + 1)")
print("M5          : n + n*L*(L+1)/2   where L = log2 n")
print()
print("        n  M4 cur   formula  M4 new  formula   M5   formula")
for n in [2, 4, 8, 32, 1024]:
    L = int(math.log2(n))
    print(f"{n:>9,} {t_m4_current(n):>8,} {2 * n * n - n:>8,} {t_m4_redesign(n):>7,} "
          f"{n * (L + 1):>7,} {t_m5(n):>6,} {n + n * L * (L + 1) // 2:>7,}")
print()
n = 1000000
L = math.log2(n)
ratio_current = (2 * (2 * n) ** 2 - 2 * n) / (2 * n * n - n)
ratio_redesign = (2 * n * (L + 2)) / (n * (L + 1))
print("When n = 1,000,000 doubles, the time grows by")
print(f"  M4 current  : {ratio_current:.3f} times")
print(f"  M4 redesign : {ratio_redesign:.3f} times")

# ---------------------------------------------------------------- (e)
heading("(e) Best, average and worst case")
n = 1000000
print("S1 best case  : 1 comparison")
print(f"S1 worst case : {n:,} comparisons")
print(f"S1 average, p = 1   : {s1_average(n, 1):,.2f}")
print(f"S1 average, p = 0.5 : {s1_average(n, 0.5):,.2f}")
print()
print("S2 best case  : 1 comparison")
print(f"S2 worst case : {math.floor(math.log2(n)) + 1} comparisons")
print(f"S2 average (key found) : {s2_average_found(n):.3f}   (log2 n - 1 = {math.log2(n) - 1:.3f})")

# ---------------------------------------------------------------- (f)
heading("(f) f(n) = 3n^2 + 10 n log n + 50 is Theta(n^2)")
lower_ok = True
upper_ok = True
for n in range(1, 20001):
    if f(n) < 3 * n * n:
        lower_ok = False
    if f(n) > 63 * n * n:
        upper_ok = False
print("3n^2 <= f(n) for n = 1 to 20000   :", lower_ok)
print("f(n) <= 63n^2 for n = 1 to 20000  :", upper_ok)
print("So c1 = 3, c2 = 63, n0 = 1 works.")
print()
print("f(n)/n keeps growing, so f(n) is not O(n):")
for n in [10, 100, 1000, 10000, 1000000]:
    print(f"  n = {n:>9,}   f(n)/n = {f(n) / n:>12,.1f}")

# ---------------------------------------------------------------- (g)
heading("(g) Scalability decision (nightly window = 10 minutes)")

# each row: name, operations at n = 100,000, operations at n = 1,000,000
rows = []
for n in [100000, 1000000]:
    L = math.log2(n)
    ops = [n * (n - 1) // 2,                         # M1
           2 ** math.ceil(math.log2(n)) - 1,         # M2
           math.floor(L) + 1,                        # S2
           2 * n * n - n,                            # M4 current
           n * (L + 1),                              # M4 redesign
           n + n * L * (L + 1) / 2,                  # M5
           f(n)]                                     # report generator
    if n == 100000:
        small = ops
    else:
        big = ops
names = ["M1 detector", "M2 rate limiter", "S2 binary search", "M4 current",
         "M4 redesign", "M5 analytics", "Report generator"]

for rate in [10 ** 8, 10 ** 9]:
    print()
    print(f"Server speed: {rate:.0e} operations per second")
    print(f"{'Module':<18}{'ops (n=1e5)':>13}{'ops (n=1e6)':>13}{'seconds':>12}{'minutes':>10}  result")
    for k in range(len(names)):
        seconds = big[k] / rate
        if seconds <= WINDOW:
            result = "PASS"
        else:
            result = "FAIL"
        print(f"{names[k]:<18}{small[k]:>13.2e}{big[k]:>13.2e}{seconds:>12,.2f}{seconds / 60:>10,.2f}  {result}")

# ---------------------------------------------------------------- redesign demo
heading("Redesign of M1: brute force compared with a hash set")
print("        n   brute force (s)   hash set (s)   same answer?")
for n in [1000, 2000, 4000]:
    products = make_products(n)
    start = time.time()
    comparisons, slow_result = m1_brute_force(products)
    middle = time.time()
    fast_result = m1_with_hash(products)
    end = time.time()
    print(f"{n:>9,} {middle - start:>15.3f} {end - middle:>14.4f}   {slow_result == fast_result}")
print()
products = make_products(1000000)
start = time.time()
duplicates = m1_with_hash(products)
end = time.time()
print(f"Hash set with n = 1,000,000 products: {end - start:.2f} seconds, "
      f"{len(duplicates):,} duplicates found")
print("Brute force would need about 5 x 10^11 comparisons for the same data.")

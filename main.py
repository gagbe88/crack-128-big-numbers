#!/usr/bin/env python3
"""Entry for the make.fun contest u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb.

Reads a test file from /input, factors every number in it and writes the
sorted prime factors to /output. Standard library only.

The fast path is a small prime sieve for easy factors, a deterministic
Miller and Rabin test for 64 bit numbers and a Brent variant of Pollard rho
for the stubborn composites. Repeated inputs are answered from a cache.
"""

import os
import sys
from math import gcd, isqrt

MR_BASES = (2, 325, 9375, 28178, 450775, 9780504, 1795265022)
TINY = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)
# each tuple is exact for every value below the bound noted next to it
BASES_4 = (2, 3, 5, 7)                      # below 3215031751
BASES_6 = (2, 3, 5, 7, 11, 13)              # below 3474749660383
BASES_7 = (2, 3, 5, 7, 11, 13, 17)          # below 341550071728321


def small_primes(limit):
    sieve = bytearray([1]) * limit
    sieve[0:2] = b"\x00\x00"
    out = []
    for i in range(2, limit):
        if sieve[i]:
            out.append(i)
            sieve[i * i::i] = bytearray(len(sieve[i * i::i]))
    return out


SMALL = tuple(small_primes(3000))


def is_prime(n):
    if n < 2:
        return False
    for p in TINY:
        if n % p == 0:
            return n == p
    d = n - 1
    s = 0
    while not d & 1:
        d >>= 1
        s += 1
    if n < 3215031751:
        bases = BASES_4
    elif n < 3474749660383:
        bases = BASES_6
    elif n < 341550071728321:
        bases = BASES_7
    else:
        bases = MR_BASES
    for a in bases:
        a %= n
        if a < 2:
            continue
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def pollard(n):
    if not n & 1:
        return 2
    c = 1
    while True:
        y = 2
        r = 1
        g = 1
        x = 2
        ys = 2
        while g == 1:
            x = y
            for _ in range(r):
                y = (y * y + c) % n
            k = 0
            while k < r and g == 1:
                ys = y
                left = r - k
                lim = 256 if 256 < left else left
                q = 1
                while lim >= 8:
                    a = 1
                    y = (y * y + c) % n
                    a *= x - y
                    y = (y * y + c) % n
                    a *= x - y
                    y = (y * y + c) % n
                    a *= x - y
                    y = (y * y + c) % n
                    a *= x - y
                    y = (y * y + c) % n
                    a *= x - y
                    y = (y * y + c) % n
                    a *= x - y
                    y = (y * y + c) % n
                    a *= x - y
                    y = (y * y + c) % n
                    a *= x - y
                    q = q * a % n
                    lim -= 8
                while lim:
                    y = (y * y + c) % n
                    q = q * (x - y) % n
                    lim -= 1
                g = gcd(q, n)
                k += 256
            r <<= 1
        if g == n:
            g = 1
            while g == 1:
                ys = (ys * ys + c) % n
                g = gcd(x - ys, n)
            if g == n:
                c += 1
                continue
        return g


def factor(n, out):
    if n < 2:
        return
    for p in SMALL:
        if n % p == 0:
            while n % p == 0:
                out.append(p)
                n //= p
        if p * p > n:
            break
    if n == 1:
        return
    if n < 4:
        out.append(n)
        return
    stack = [n]
    while stack:
        m = stack.pop()
        if m == 1:
            continue
        if is_prime(m):
            out.append(m)
            continue
        r = isqrt(m)
        if r * r == m and is_prime(r):
            out.append(r)
            out.append(r)
            continue
        d = pollard(m)
        stack.append(d)
        stack.append(m // d)


def parse_values(text):
    parts = text.split()
    if not parts:
        return []
    try:
        count = int(parts[0])
    except ValueError:
        return [int(tok) for tok in parts if tok.lstrip("+-").isdigit()]
    if count <= 0:
        return []
    values = []
    for token in parts[1:1 + count]:
        try:
            values.append(int(token))
        except ValueError:
            pass
    return values


def solve(text):
    values = parse_values(text)
    cache = {}
    lines = []
    for x in values:
        line = cache.get(x)
        if line is None:
            facts = []
            factor(x, facts)
            facts.sort()
            line = " ".join(map(str, facts))
            cache[x] = line
        lines.append(line)
    if not lines:
        return ""
    return "\n".join(lines) + "\n"


def main(argv):
    in_dir = "/input"
    out_dir = "/output"
    if not os.path.isdir(in_dir):
        in_dir = "input"
    if not os.path.isdir(out_dir):
        out_dir = "output"
    os.makedirs(out_dir, exist_ok=True)
    if len(argv) > 1:
        names = [argv[1] + ".in"]
    else:
        names = sorted(f for f in os.listdir(in_dir) if f.endswith(".in"))
    for name in names:
        with open(os.path.join(in_dir, name), "r") as fh:
            text = fh.read()
        result = solve(text)
        target = os.path.join(out_dir, name[:-3] + ".out")
        with open(target, "w") as fh:
            fh.write(result)


if __name__ == "__main__":
    main(sys.argv)

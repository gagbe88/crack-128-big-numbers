"""Factor up to 128 integers below 2^62 exactly and quickly.

Reads the one file in /input, writes the answer for it to /output, one line per number, its prime
factors in non decreasing order with multiplicity. Standard library only.

The work is done in four layers: trial division by the primes below 4096, a perfect power test,
a deterministic Miller Rabin test to the seven bases that decide every number below 2^64, and
Pollard's rho with Brent's cycle search and a batched gcd for whatever is left. Repeated numbers
are factored once and reused, and every number found on the way is remembered too.
"""

import os
import sys
from math import gcd, isqrt

TRIAL_LIMIT = 4096

# Bases that decide primality for every n < 2^64 (Jaeschke, Sorenson and Webster).
MR_BASES = (2, 325, 9375, 28178, 450775, 9780504, 1795265022)


def _sieve(limit):
    flags = bytearray([1]) * (limit + 1)
    flags[0:2] = b"\x00\x00"
    for i in range(2, isqrt(limit) + 1):
        if flags[i]:
            start = i * i
            flags[start::i] = bytearray(len(range(start, limit + 1, i)))
    return [i for i in range(2, limit + 1) if flags[i]]


SMALL_PRIMES = _sieve(TRIAL_LIMIT)
TINY_COUNT = sum(1 for p in SMALL_PRIMES if p < 100)
TINY_PRIMES = SMALL_PRIMES[:TINY_COUNT]

# Every answer is remembered. A number reaches this test more than once when it is the cofactor
# of several inputs, and the root of a composite is tested once by the caller and again inside
# factor, so a memo pays for itself on the first repeated value.
_PRIME_MEMO = {}


def _miller_rabin(n):
    if n < 2:
        return False
    for p in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if n % p == 0:
            return n == p
    d = n - 1
    s = 0
    while not d & 1:
        d >>= 1
        s += 1
    for a in MR_BASES:
        a %= n
        if a == 0:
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


def is_prime(n):
    memo = _PRIME_MEMO
    known = memo.get(n)
    if known is not None:
        return known
    result = _miller_rabin(n)
    memo[n] = result
    return result


def _iroot(n, k):
    """Integer k-th root of n, by Newton's method from a float guess."""
    if k == 2:
        return isqrt(n)
    x = int(n ** (1.0 / k)) + 1
    while True:
        y = ((k - 1) * x + n // x ** (k - 1)) // k
        if y >= x:
            return x
        x = y


POWER_EXPONENTS = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61)


def perfect_power(n):
    """Return (base, exponent) when n is a perfect power, else None."""
    for k in POWER_EXPONENTS:
        if (1 << k) > n:
            break
        if k == 2:
            r = isqrt(n)
        else:
            # a float root that is far from an integer rules the exponent out without any
            # exact arithmetic, which is what nearly every exponent costs on a semiprime
            guess = n ** (1.0 / k)
            near = int(guess + 0.5)
            if near < 2 or abs(guess - near) > 1e-9 * guess + 1e-9:
                continue
            r = _iroot(n, k)
        if r > 1 and r ** k == n:
            return r, k
    return None


def rho(n):
    """Pollard's rho, Brent's cycle search, one gcd per block of steps."""
    if not n & 1:
        return 2
    if n % 3 == 0:
        return 3
    gcd_ = gcd
    c = 1
    while True:
        y = 2
        m = 128
        g = 1
        r = 1
        q = 1
        ys = y
        x = y
        while g == 1:
            x = y
            for _ in range(r):
                y = (y * y + c) % n
            k = 0
            while k < r and g == 1:
                ys = y
                for _ in range(m if m < r - k else r - k):
                    y = (y * y + c) % n
                    q = q * (x - y) % n
                g = gcd_(q, n)
                k += m
            r <<= 1
        if g == n:
            g = 1
            while g == 1:
                ys = (ys * ys + c) % n
                g = gcd_(x - ys, n)
        if g != n:
            return g
        c += 1


def factor(n, out, cache):
    """Append the prime factors of n to out in non decreasing order."""
    stack = [n]
    while stack:
        m = stack.pop()
        if m == 1:
            continue
        hit = cache.get(m)
        if hit is not None:
            out.extend(hit)
            continue
        if is_prime(m):
            out.append(m)
            cache[m] = (m,)
            continue
        pp = perfect_power(m)
        if pp is not None:
            base, exp = pp
            sub = []
            factor(base, sub, cache)
            sub.sort()
            vals = tuple(sub) * exp
            cache[m] = vals
            out.extend(vals)
            continue
        d = rho(m)
        stack.append(d)
        stack.append(m // d)


def solve(data):
    vals = data.split()
    n = int(vals[0])
    cache = {}
    lines = []
    for token in vals[1:1 + n]:
        x = int(token)
        hit = cache.get(x)
        if hit is not None:
            lines.append(" ".join(map(str, hit)))
            continue
        out = []
        rest = x
        # strip the tiniest primes, then ask whether what is left is prime at all: most inputs
        # in a prime heavy test answer here in one Miller Rabin pass
        for p in TINY_PRIMES:
            if rest % p == 0:
                while rest % p == 0:
                    out.append(p)
                    rest //= p
                if rest == 1:
                    break
        if rest > 1:
            if is_prime(rest):
                out.append(rest)
            else:
                for p in SMALL_PRIMES[TINY_COUNT:]:
                    if rest % p == 0:
                        while rest % p == 0:
                            out.append(p)
                            rest //= p
                        if rest == 1:
                            break
                        if is_prime(rest):
                            out.append(rest)
                            rest = 1
                            break
                if rest > 1:
                    factor(rest, out, cache)
        out.sort()
        cache[x] = tuple(out)
        lines.append(" ".join(map(str, out)))
    return "\n".join(lines) + "\n"


def main():
    input_dir = "/input"
    output_dir = "/output"
    name = sorted(os.listdir(input_dir))[0]
    with open(os.path.join(input_dir, name), "r") as fh:
        data = fh.read()
    result = solve(data)
    stem = os.path.splitext(name)[0]
    try:
        os.makedirs(output_dir, exist_ok=True)
        path = os.path.join(output_dir, stem + ".out")
        with open(path, "w") as fh:
            fh.write(result)
    except OSError:
        path = os.path.join("output", stem + ".out")
        os.makedirs("output", exist_ok=True)
        with open(path, "w") as fh:
            fh.write(result)
    return 0


if __name__ == "__main__":
    sys.exit(main())

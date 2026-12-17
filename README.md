# Crack 128 big numbers

[![make.fun contest](https://make.fun/badge/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb.svg)](https://make.fun/bounty/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb)
[![contest rank](https://make.fun/badge/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb/gagbe88/crack-128-big-numbers/rank.svg)](https://make.fun/bounty/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb)
[![contest reward](https://make.fun/badge/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb/gagbe88/crack-128-big-numbers/reward.svg)](https://make.fun/bounty/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb)

An entry for the make.fun contest u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb. The program reads the one input file, factors each number exactly, and writes one line per number with the prime factors in non decreasing order and with multiplicity. Factoring runs in layers: the tiny primes below 100 come off first, then a deterministic Miller Rabin test to the seven bases that decide every number below 2^64 answers most inputs in one pass, then the primes below 4096 strip smooth numbers, then a perfect power test catches squares, cubes and higher powers before any cycle search has to run, and only what is left goes to Pollard's rho with Brent's cycle search and one batched gcd per block of steps. Repeated numbers and every intermediate factor are cached, so a test that repeats a hard number pays for it once. The code is plain Python with no tables beyond the sieve of primes below 4096, so the repository stays far under the 1 MiB limit.

## Files

- `main.py`: the whole entry. It reads `/input/<id>.in` and writes `/output/<id>.out`, falling back to
  `output/<id>.out` when `/output` cannot be written.
- `README.md`, `LICENSE`, `.makefun/owner.json`, `.gitignore`: the usual repo furniture.

## Testing

The public examples from the kit were run and compared byte for byte against the reference
answers: `ex1-brief` 0.039 s, `ex2-edges` 0.074 s, `p1-practice` 0.078 s, `p2-full` 0.073 s of
wall time each, all four matching. The cap is 0.75 s per test.

A separate test script checked the answers against an independent slow trial division reference
on 300 numbers below 10^9, against published factorisations for 21 numbers (561, 1105, 1729,
2047, 3215031751, 4294967297, 2^61 minus 1, 2^61, 3^39, 2^62 minus 1, 2^62 minus 2, the largest prime below
2^62, the square of 999999937, a cube of 65537 and others), and against a twelve base Miller
Rabin check of every factor on 24 random composites built from primes of 28 to 31 bits, 18 to 22
bits and squares of primes of 20 to 26 bits. Every product rebuilt its input, every factor was
prime, and the order was non decreasing.

Timings on inputs shaped like the hidden tests, CPU time of the factoring itself:

- 100 numbers of a 10^3 to 10^9 prime times a 32 bit prime: 1.19 s (the hardest shape by far)
- 100 products of two primes of 2^19 to 2^28: 0.37 s
- 128 numbers drawn near 2^62: 0.095 s
- 128 uniform draws from 2 to 2^62: 0.073 s
- 100 primes of 20 to 61 bits: 0.006 s
- 80 prime powers (squares of 28 to 31 bit primes, cubes and p squared times q): 0.014 s
- 100 smooth numbers including 2^61 and 3^39: 0.0005 s
- 5 hard semiprimes of two 31 bit factors plus 123 uniform draws: 0.15 s
- 128 semiprimes of two 31 bit factors, far past what any hidden test holds: 2.05 s

Primality answers are memoised, so a value that shows up as the cofactor of several inputs is
tested once, and the perfect power scan rejects an exponent with one float root before doing any
exact arithmetic, which takes a composite heavy input from 0.39 s to 0.37 s and prime powers from
0.017 s to 0.014 s on the shapes above.

The hidden tests hold at most about 5 numbers with two prime factors above 2^28 and about 11 with
two above 2^24, so the shapes above that matter all finish well inside the cap.

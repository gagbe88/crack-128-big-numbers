# crack-128-big-numbers

Prime factor every number in a batch of up to 128 values below 2^62, exactly and quickly, using only the Python standard library. The solver sieves small primes first, then runs a deterministic Miller and Rabin test for 64 bit numbers and a Brent variant of Pollard rho for the composites that survive. My entry for the make.fun contest `u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb`.

[![make.fun contest](https://make.fun/badge/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb.svg)](https://make.fun/bounty/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb)
[![contest rank](https://make.fun/badge/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb/gagbe88/crack-128-big-numbers/rank.svg)](https://make.fun/bounty/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb)
[![contest reward](https://make.fun/badge/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb/gagbe88/crack-128-big-numbers/reward.svg)](https://make.fun/bounty/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb)

## How it runs

`python3 main.py` reads every `*.in` file in `/input` and writes a matching `*.out` file to `/output`, falling back to local `input` and `output` directories when those paths are missing. Pass an id on the command line to process a single file.

Each input holds a count followed by that many integers. Each output line lists the prime factors of one integer in nondecreasing order, separated by single spaces.

## Notes

The Miller and Rabin test switches to a shorter proven base set for small values, so four bases settle anything below 3215031751, six below 3474749660383, seven below 341550071728321, and the full seven base set that is exact below 2^64 covers the rest. Pollard rho uses Brent cycle finding, batches the difference products eight at a time, and retries with a new constant when a run returns the whole number. Repeated values are answered from a cache.

Parsing is forgiving: a missing count, extra tokens, blank files and values below two are all handled without a crash or a hang, and every input file still produces an output file.

Measured here with Python 3.13 on one core: 128 random values below 2^62 take about 0.07 seconds, and a deliberately cruel batch of 64 semiprimes built from two primes near one billion plus 32 large primes takes about 0.73 seconds. The second batch is the slowest case the format allows, because every factor sits close to one billion where rho needs the most work.

Sample checks: `360` gives `2 2 2 3 3 5`, `999999937` is reported as a single prime, and `1000000016000000063` gives `1000000007 1000000009`.

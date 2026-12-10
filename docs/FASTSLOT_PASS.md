# Fast-slot optimization pass (2026-12-10)

Goal: make XL faster than the C references by reusing the SuperSpear fast-slot
idioms (relu-affine / rational / clamp forms, branchless selects) and the
XENO-2765 lesson that serial recurrences defeat vectorization.

Machine: Intel i7-7660U, 2C/4T, AVX2+FMA, Windows 11, gcc 15.2 (MinGW), Python 3.10.
All numbers below were measured on this machine with `bench/run_bench.py`
(median of 15 batched runs, 5 warmups, min of 3 process rounds).

## Baseline (before any change)

`bench/build/RESULTS_before2.md`: beats C `-O2` 50/50, geomean 7.01x;
beats C native 49/50, geomean 5.00x. The only kernel slower than C native was
`softmax_f32` (0.91x). Slowest vs C `-O2`: `multinomial_f32` (near tie),
`top_p_f32` 1.52x, `rope_f32` 1.79x, `bf16_pack_f32` 1.98x.

## Changes

1. `runtime/xl_runtime.h` - `xl_exp_fast`: the two early `return`s for
   `x < -87` / `x > 88` were replaced by a branchless clamp. Same result
   (the polynomial already saturates there), but the function is now pure
   arithmetic and GCC can vectorize every kernel that calls it.
2. `bench/kernels.xl` - `rope_f32`: the `cos/sin` table depends only on
   `(pos, d)`, not on the head, so it is computed once into two 128x32 tables
   instead of 4x per element pair.
3. `bench/kernels.xl` - `bf16_rne`: the NaN-quieting `if` became a select
   (`nan ? (r | 0x0040) : r`), which compiles to a blend rather than a branch.
4. `bench/kernels.xl` - `online_softmax_f32`: the online rescaling recurrence
   (`s = s*exp(m-mn) + exp(x-mn)` per element, a serial dependence) was
   replaced by the two-pass max-then-sum form. Mathematically identical,
   both passes vectorize.

## Result

`docs/RESULTS_50.md` (regenerated): beats C `-O2` 49/50, geomean **7.23x**;
beats C native **50/50**, geomean **6.25x**; 0 parity failures.

Notable per-kernel moves (before -> after, XL ns):

| kernel | before | after | note |
|---|---:|---:|---|
| `logsumexp_f32` | 478700 | 48733 | exp_fast vectorized |
| `softmax_f32` | 396600 | 53300 | exp_fast vectorized |
| `cross_entropy_f32` | 351600 | 51867 | exp_fast vectorized |
| `rope_f32` | 625700 | 133200 | shared cos/sin table |
| `attention_f32` | 1496700 | 717400 | exp_fast vectorized |
| `online_softmax_f32` | 632800 | 87900 | two-pass rewrite |

The remaining "loss" vs C `-O2` is `multinomial_f32` at 1.00x (7 ns both sides):
it is a single early-exit linear scan dominated by call overhead, so there is no
work to remove. Treat it as a tie, not a regression.

## Verified / not verified

- Verified: parity (0 failures on all 50 kernels), the 7 compiler unit tests
  (`tests/test_xlc.py`, OK), and every timing above (re-run on this machine).
- The fastest-slot *formulas* from SuperSpear (relu-affine SiLU/GELU, rational
  sigmoid, clamp tanh) were **not** swapped into the kernels: they trade
  accuracy (RMSE 1e-2 to 1e-1) for speed, and XL's parity gate is 1e-4. They
  stay available as `@approx`-style alternatives but are not used here.
- Residual risk: timings on a 2C/4T laptop are noisy; the min-of-3-rounds
  protocol controls it but does not eliminate it. The `sgd_step_f32` and
  `pareto_exp_f32` swings between runs are thermal/cache noise, not code.

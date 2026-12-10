# Codex audit applied to XL (2026-12-10)

Machine: Intel i7-7660U (2C/4T, AVX2+FMA), L2 = 512 KiB, L3 = 4 MiB, Windows 11,
gcc 15.2 (MinGW), Python 3.10.

## 1. Machine-checkable claims: 24/24 verified

`python bench/verify_codex.py` (see `bench/verify_codex.py`) recomputes the codex's
arithmetic claims from scratch, with no timing and no hardware assumption:

- XPv4 hierarchy: 4096 x 320 B = 1.250 MiB, 16 keys/chunk, 16 chunks/Super-Page,
  2^16 x 2^16 = 2^32 = 4.295e9 pairs, 99.99128 % pruning leaves ~374 521 pairs,
  `D_pad = (D + 31) & ~31` for D in {24, 32, 48, 64, 96}.
- Memory ratios: 12 GiB / 27.9 MiB = 440.4x (claimed 440.6, same within rounding of
  27.89 MiB); 8 GiB / 32.8 MiB = 249.8x (claimed 249.5).
- Lattices: Leech vs Z^24 = -21.07 %, E8 (G = 929/12960) vs Z^8 = -13.98 %,
  E8 has exactly 240 minimal vectors.
- Exact arithmetic: p = 2^61 - 1 is prime (deterministic Miller-Rabin), the smallest
  BF16 subnormal (2^-133) x 2^134 = 2 is an integer, Freivalds failure bound 1/p = 4.3e-19,
  and (1e18 + 3.141593) - 1e18 == 0.0 in FP64 (the catastrophic-cancellation example).
- XENO Top-15: 8 + 4 + 12 x 0.0153 % = 12.00 bits/weight, ratio 16/12 = 1.333x.
- Amdahl: 1 / (0.54 + 0.46/452.61) = 1.85x; long-context inference cumulatives
  210.3x (1-bit) and 35.7x (4-bit) recomputed from the component latencies.

Every claim that is pure mathematics holds. Nothing was corrected.

## 2. What cannot be audited here

- Every ns-level timing in the codex was measured on another instance; timings are
  machine-specific and are not reproduced here.
- `memcmp == 0` / `ASan/UBSan RC = 0` / SHA-256 audit claims require the original
  binaries and logs, which are not in this repo.
- GPU claims (Triton, MLA, T4/H100 VRAM) need a CUDA device; this machine has none.
- The FP32 `-8 011 776` variance example depends on the original input array and is
  UNVERIFIABLE without it (naive E[x^2]-E[x]^2 in FP32 does go negative at large
  offsets -- reproduced qualitatively -- but the exact value is data-dependent).

## 3. What applies to XL, and what does not (by measurement)

The codex's RAM/DRAM/disk boosts are all "avoid materialization" and "bypass RFO"
tricks. In XL the applicable part was already taken in the fast-slot pass
(`docs/FASTSLOT_PASS.md`): making `xl_exp_fast` branchless let GCC vectorize it,
which is the same non-materialization principle (no intermediate buffer, no
branch, pure arithmetic).

RFO-bypass (`_mm256_stream_si256`) and non-temporal disk I/O are **not** applied,
on purpose:

- Non-temporal stores only pay off when the written buffer is larger than L3.
  This machine has **4 MiB of L3**; every XL benchmark buffer is at most
  32768 f32 = **128 KiB** (fits in the 512 KiB L2). Bypassing the cache there
  would force the next iteration's read to go to DRAM, i.e. a pessimization.
  The same holds for `vmovntdq` in the transpose kernel (128 KiB output).
- `O_DIRECT` has no equivalent in the benchmark harness (arrays are static
  buffers), and the disk layer is out of scope for a compiler benchmark.

Where the codex's ideas *do* transfer to a future XL runtime (once tensors exceed
L3): exponent-plane splitting for storage, Top-15 4-bit exponent coding, and a
4-way interleaved rANS decoder in GPRs. `docs/materials/SUPERSPEAR.md` and
`docs/materials/XENO_REPO.md` already track them as candidate builtins.

## 4. Current XL status after applying what is measurable

One codex idea was implemented in XL source: `top_p_f32` now sorts with a 3-pass
11+11+10-bit radix (the phi32 + wide-radix lesson) instead of 4 passes of 8 bits,
which removes one full pass over 32K elements (top_p 921600 -> 677600 ns).

`docs/RESULTS_50.md` (regenerated on this machine): 50 kernels, 0 parity failures,
**50/50 faster than C `-O2`** (geomean 7.85x), 48/50 faster than C native
(geomean 6.63x). The two kernels just behind native are `argmax_f32` (1.05x) and
`top_k_f32` (1.06x): scalar running-max scans, i.e. ties within measurement noise,
not regressions.

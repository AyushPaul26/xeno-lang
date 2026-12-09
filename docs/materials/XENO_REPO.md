# XENO-2765 reusable materials for XL

## Scope

**Read**
- `README.md` (whole file)
- `docs/CPU_OPTIMAL_MASTER_PLAN.md` (whole file)
- `docs/XENO_SYSTEM.md` (whole file)
- `docs/research/FRONTIER_ARCHITECTURES_2026.md` (whole file)
- Listings of `core/`, `benchmarks/`, `usecases/`, `xenocc/`, `bindings/`, `integrations/`
- Headers/sources: `core/xeno_core.h` (declarations), `core/xeno_cross.h` (declarations),
  `core/bf16/xeno_bf16_v3.h`, `core/bf16/xeno_platform.h`, `core/bf16/xeno_container.h`,
  `core/xpv4/xeno_xpv4.h` and `xeno_xpv4_scale.h` (symbols), `core/exact/xeno_exact.h` (symbols),
  `core/xeno_vocab_horizon.h` (symbols), `usecases/part3/xeno_common.h`,
  `usecases/nonllm/xeno_common.h`, `usecases/xeno_q6q8/xeno_q6q8.h`,
  `xenocc/xenocc.py`, `xenocc/codegen/xenocc_spear_codegen.py`,
  `xenocc/include/xeno_spear_contract.h`, `xenocc/ledger/spear_ledger.json`,
  `CMakeLists.txt` (first 120 lines).

**Skipped, with reason**
- Full bodies of the large `core/*.c` and `usecases/*` programs: the API surface in the headers + the
  three design docs is enough to decide reuse; reading every implementation would not change the table.
- `bindings/mcp/node_modules/` and other vendored trees: third-party dependencies, not XENO material.
- Binary artifacts (`.exe`, `.dll`, `.o`, `.node`, `.xeno`, `.bf16`): cannot be inspected as source.
- `tests/`, `cli/`, `osfs/`, `video/`, `web/`, `xeno_py/`, `docs/` beyond the three named docs:
  outside the assigned survey scope.
- `papers/` and the 36-paper corpus: not part of the requested paths; several papers live on the
  external site, not in this repo.

**Caveats found while reading**
- `README.md` line 402 says "16 CTest suites" while the same README's headline says `21/21 CTest`.
  Treat the CTest count as a moving target; the CMake target list is the source of truth.
- Most throughput figures in the docs were measured on a Linux 8-core rig or a T4 GPU, not on this
  2C/4T laptop. Ratios (`memcmp == 0`) are machine-independent; speedups are not.
- Anything marked *(unverified)* below was inferred from includes/structure or from docs, not executed.

## Reusable components

| Component/header | What it does | Entry point | Dependencies | Reuse in XL |
|---|---|---|---|---|
| `core/xeno_core.h` | Modes 0–5 lossless codec, XN27 auto-router, XENO-SIMD v7 BF16 block + fused GEMV | `xeno_compress_auto`, `xeno_decompress_auto`, `xeno_v7_enc_blk`, `xeno_v7_dec_blk`, `xeno_v7_gemv_blk` | AVX2, OpenMP (`omp.h` included), BMI2 | runtime |
| `core/xeno_cross.h` | Per-block v7 / v7e / raw router and fast v7 decoder with non-temporal option | `xeno_v7_enc_blk`, `xeno_v7_dec_blk_fast`, `xeno_v7e_enc_blk` | AVX2, inline asm | runtime |
| `core/bf16/xeno_bf16_v3.h/.c` | Adaptive lossless BF16 codec, L1-tiled compressed GEMM fwd/bwd, SPEAR AVX2 kernels | `xeno_v3_pack_bf16`, `xeno_v3_unpack_bf16`, `xeno_v3_linear_fwd`, `spear_swiglu_fwd`, `spear_rmsnorm_avx2`, `spear_softmax_avx2` | AVX2+FMA, OpenMP optional (CMake) | runtime |
| `core/bf16/xeno_tans11_storage.c` | Zero-aware 11-bit 5-lane GPR tANS storage tier (~66.4% on real weights) | `xeno_v3_pack_bf16_storage`, `xeno_v3_unpack_bf16_storage`, `xeno_v3_storage_bound` | C99 scalar GPR tANS (no OpenMP) | runtime |
| `core/bf16/xeno_loopkv_v2.c` | SPEAR KV eviction, isometric L2 page pruning, thermodynamic audit | `xeno_loopkv_evict_scores_f32`, `xeno_loopkv_prune_l2_pages`, `xeno_loopkv_build_l2_pages` | AVX2 | runtime |
| `core/bf16/xeno_platform.h` | Portable monotonic clock and aligned alloc/free | `xeno_now_ns`, `xeno_now_sec`, `xeno_aligned_alloc`, `xeno_aligned_free` | none (Win32 / POSIX) | runtime |
| `core/bf16/xeno_container.h` | 64-byte `.xeno` file header, CRC32, read-only mmap wrapper | `xeno_crc32_compute`, `xeno_mmap_open_ro`, `xeno_mmap_close` | none for header; OS mmap for file | runtime |
| `core/xpv4/xeno_xpv4.h/.c` | Dual AABB ∩ isometric L2 branch-and-bound retrieval, exact top-k, thermodynamic softmax, Dinkelbach, QUBO/ROCS/Sharpe/Plato/Loop-CG, DP sampling | `xpv4_create`, `xpv4_query`, `xpv4_query_thermo`, `xpv4_argmax_exact`, `xpv4_qubo_solve`, `xpv4_dp_sample` | AVX2, OpenMP | runtime |
| `core/xpv4/xeno_xpv4_scale.h/.c` | Scale engines: 100M Bitbucket, GIGA-1B IVF, 36Q Kronecker Ising, per-head KV rank | `xeno_bb_create`, `xeno_bb_query_thermo`, `xeno_giga_create`, `xeno_giga_query_thermo`, `xeno_kronecker_ising_solve`, `xeno_kv_profile_head_rank` | AVX2, OpenMP | runtime |
| `core/xeno_vocab_horizon.h` | Envelope-certified LM-head argmax / Top-K / exact categorical sampling | `xeno_vh_build`, `xeno_vh_prepare_query`, `xeno_vh_eval_block_logits`, `xeno_vh_free` | AVX2 (AVX-VNNI path optional) | runtime |
| `core/exact/xeno_exact.h/.c` | Deterministic exact arithmetic: Kulisch dot, Welford buckets, integer BF16 GEMV, Freivalds mod 2^61−1 | `xeno_exact_kulisch_dot_f32`, `xeno_exact_bf16_gemv`, `xeno_exact_freivalds_matvec_f61` | AVX2, OpenMP linked by CMake | runtime |
| `core/xeno_xpv4_mmap.h` | Out-of-core XPv4: header resident, chunk payloads mapped from disk | header API (symbols not read) *(unverified)* | Win32 `MapViewOfFile` / POSIX `mmap` | runtime |
| `core/cuda/*.cu` (6 kernels + `Makefile`) | `sm_75+` XPv4 `dp4a`, Top7-3Bit v2.1, exact `dp4a`, Qwen Top15, Hölder KV, Wave3D | kernel entry points in each `.cu` | CUDA `sm_75+` | reference only (no GPU here) |
| `xenocc/xenocc.py` | Source-to-source pass: packs a BF16 tensor, writes `.incbin` blob + fused-GEMV header, substitutes template markers | CLI: `python xenocc.py <tpl.c.in> <t.bf16> <rows> <cols> <name> <out.c>` | Python 3; `xeno_pack.exe` | reference only (compiler pipeline) |
| `xenocc/codegen/xenocc_spear_codegen.py` | Emits AVX2 C99 epilogue kernels from the Pareto ledger, enforcing the YMM budget | CLI: `--ledger`, `--out`, `--ymm-budget` | Python 3 | reference only |
| `xenocc/include/xeno_spear_contract.h` | ABI contract between codegen and GEMV epilogues (op ids, YMM counts, error bounds) | `xeno_cc_can_fuse_epilogue`, `spear_kernel_desc_t` | AVX2 (`immintrin.h`) | runtime (interface header) |
| `xenocc/ledger/spear_ledger.json` | Machine-readable kernel registry (versions, YMM counts, domains, error bounds) | JSON data | none | reference only |
| `xenocc/tests/test_codegen_parity.c` | Parity test of generated epilogues against expected kernels | `main` | AVX2 | benchmark |
| `benchmarks/xeno_int8_gemv.c` (+ `.dll`) | 8-row blocked AVX2 INT8 GEMV with SmoothQuant equalisation | `gemv_blocked4`, `gemv_blocked8` *(names from plan §4)* | AVX2, OpenMP | benchmark (candidate runtime kernel) |
| `benchmarks/train_c_lm.c` | Pure-C LLaMA trainer + fused AdamW/repack, gradcheck | `main` | AVX2, OpenMP | benchmark |
| `benchmarks/frontier/bench_frontier_2026.c` | NF12 / mHC / LoopLM / SSA / Plato's Key head-to-head harness | `main` | AVX2 | benchmark |
| `benchmarks/frontier/bench_loopmax_xeno.c` | LoopMax batched verification, tiered multi-loop KV, progressive draft | `main` | AVX2 | benchmark |
| `usecases/part3/xeno_common.h` | Standalone tANS-11 8-lane engine + phi/zigzag/bit helpers + small linear solver | `xeno_tans11_comp`, `xeno_tans11_decomp`, `xeno_phi_f32`, `xeno_solve_linear` | AVX2, BMI2, FMA, OpenMP, `-lm` | runtime |
| `usecases/nonllm/xeno_common.h` | Platform shims (aligned alloc, virtual arenas) + 5-way tANS-11 engine | `amalloc`, `afree`, `arena_alloc`, tANS-11 helpers | AVX2, BMI2, FMA, OpenMP | runtime |
| `usecases/xeno_q6q8/xeno_q6q8.h` | Lossy Q6/Q8 weight packing: Top-15 exponent LUT, sign, midpoint mantissa | `xq_build_lut`, `xq6_pack`, `xq6_decode`, `xq8_pack`, `xq8_decode` | none (header-only, scalar) | builtin |
| `usecases/xeno_bucket/xeno_bucket_common.h` | Bucket-factored exact integer algebra (associative BF16 dot, Kulisch) | see header *(not read in detail)* | AVX2 | runtime |
| `usecases/xeno_batch/xeno_batch_common.h` | Batch exact-numerics helpers (bucket softmax, Top7-3Bit unpack, JIT helpers) | see header *(not read in detail)* | AVX2 | runtime |
| `usecases/xeno_suite/xenofs.h`, `xenodb.h` | Compressed VFS and columnar store headers | see headers *(not read in detail)* | OS APIs, AVX2 parts | reference only |
| `bindings/python/xenocodec/torch_v3.py` | PyTorch autograd wrapper around the BF16 codec (`XenoV3Linear`) | `XenoV3Linear` | PyTorch CPU | reference only |
| `integrations/llama.cpp/xeno_ggml_hook.c` | ggml hook injecting XENO BF16 decode into `llama.cpp` mat-vec | hook functions *(not read in detail)* | llama.cpp/ggml, AVX2 | reference only |

## Existing compiler artifacts

XENO-CC is not a full compiler: it is a **build-time source-to-source tensor pass plus a small
code generator**. Two independent pieces exist.

1. **Tensor lowering pass** (`xenocc/xenocc.py`, demo in `xenocc/demo/`).
   - `xeno_pack.exe` (built from `xenocc/xeno_pack.c`) encodes a raw BF16 tensor into `W.xeno`
     using the v7 block format of `core/xeno_core.h`.
   - The pass emits `W_blob.c`: an inline-asm `.incbin` section exposing `W_blob` / `W_blob_end`.
   - It emits `W_xeno.h`: a `static inline` `W_gemv(const float *x, float *y)` that walks the block
     directory (block count at `p+12`, offsets at `p+16 + 4*b`) and calls `xeno_v7_gemv_blk`.
   - It substitutes `/*@XENO_TENSOR@*/`, `@ROWS@`, `@COLS@` in a C template and writes the final
     `xeno.c` (see the build line in `README.md` §XENO-CC).
   - Design limits, by inspection: plain Python string templating (no IR, no AST, no type check);
     the generated accessor takes a `float` activation vector and assumes
     `XENO_V7_BLK % cols == 0` (`rpb = XENO_V7_BLK / cols`); a `cols > 16384` gives `rpb == 0`
     and a non-divisor `cols` drops the tail. It also shells out to a prebuilt Windows `.exe`.

2. **Epilogue code generator** (`xenocc/codegen/xenocc_spear_codegen.py` + `xenocc/ledger/spear_ledger.json`
   + `xenocc/include/xeno_spear_contract.h`).
   - Reads the Pareto ledger (currently `ledger_version 2.4.0`, target `x86_64_avx2_fma`, kernels
     `spear_silu_f32_v3`, `spear_gelu_f32_v3`, `spear_rope_cos_f32_v3`, `spear_rope_sin_f32_v3`).
   - Rejects any kernel whose `ymm_regs_used` exceeds the epilogue budget (default 8 of 16 YMM),
     then emits a C99/AVX2 header (`generated_spear_epilogues.h`) with a hand-written polynomial
     `spear_core_sigmoid_f32` plus one template per op.
   - The contract header defines the ABI: `spear_op_id_t`, `spear_kernel_desc_t`,
     `XENO_AVX2_YMM_TOTAL`, `XENO_GEMV4_YMM_LIVE`, and `xeno_cc_can_fuse_epilogue`.
   - The CTest `test_codegen_parity.c` checks the generated output.

**What XL can reuse**
- The **template-marker lowering pattern** (`@ROWS@`, `@COLS@`, tensor marker) as a minimal example
  of source-to-source specialization.
- The **blob + fused accessor** pattern: embed packed weights with `.incbin` and expose a typed
  accessor instead of materialising weights.
- The **ledger-driven codegen** idea: a declarative kernel registry with resource budgets (YMM
  registers) checked at generation time, plus a parity test.
- The **contract header** as an example of a small, versioned ABI between generator and runtime.
- What **not** to copy: string-templated codegen without an IR, a hardcoded float32 activation type,
  and a code path that depends on a checked-in Windows binary.

## Build environment verified here

Verified in this session on the survey machine:

| Item | Check | Result |
|---|---|---|
| C compiler | `gcc --version` | `gcc.exe (x86_64-posix-seh-rev0, Built by MinGW-Builds project) 15.2.0` |
| Python | `python --version` | `Python 3.10.4` |
| CPU | `Win32_Processor` | `Intel(R) Core(TM) i7-7660U CPU @ 2.50GHz`, 2 cores / 4 logical |
| ISA macros | `gcc -march=native -dM -E -` | `__AVX2__ 1`, `__FMA__ 1`, `__BMI2__ 1`; **no `__AVX512F__`** |
| cmake / ninja / clang | `Get-Command` | **not found on PATH** |

Consequences:
- The repo's documented CMake + CTest flow (`cmake -S . -B build -G Ninja ...`, `README.md`) **cannot
  run here as-is**: `CMakeLists.txt` requires CMake ≥ 3.18 and the Ninja generator, and neither CMake
  nor Ninja is installed.
- The practical build path on this machine is the direct `gcc` line used throughout the docs, e.g.
  `gcc -O3 -march=native -ffp-contract=off -fopenmp -Wall -Wextra -Werror -std=c99 -Icore ... -lm`.
- No CUDA toolkit/GPU is present, so `core/cuda/` is reference-only here.
- `-march=native` yields AVX2+FMA+BMI2 (Kaby Lake-U), not AVX-512, matching
  `docs/CPU_OPTIMAL_MASTER_PLAN.md` §1.2.

## Top 10 must-use

1. `core/xeno_core.h` — the canonical lossless codec, XN27 router, v7 block codec and fused GEMV;
   the widest reusable surface in the repo.
2. `core/bf16/xeno_platform.h` — tiny, dependency-free timing + aligned allocation; every runtime
   and benchmark needs it.
3. `core/bf16/xeno_bf16_v3.h` + `.c` — the unified BF16 codec/GEMM/Spear kernel API, already
   structured as a shared library.
4. `core/bf16/xeno_tans11_storage.c` — best-ratio storage tier (~66.4% real weights) with an
   explicit bound API.
5. `core/xpv4/xeno_xpv4.h` — exact branch-and-bound retrieval and thermodynamic operators; the
   algorithmic core behind most of the repo's papers.
6. `core/xeno_vocab_horizon.h` — certified LM-head argmax/Top-K/sampling; a ready-made AI-specific
   builtin.
7. `core/exact/xeno_exact.h` — deterministic/exact numerics and Freivalds verification; ideal for a
   language that promises reproducible results.
8. `usecases/part3/xeno_common.h` — self-contained tANS-11 + bit-twiddling helpers, the easiest
   engine to lift into a new runtime without the whole repo.
9. `usecases/xeno_q6q8/xeno_q6q8.h` — header-only lossy weight format; a clean model of a
   "builtin" numeric type with exact decode.
10. `xenocc/codegen/xenocc_spear_codegen.py` + `xenocc/include/xeno_spear_contract.h` +
    `xenocc/ledger/spear_ledger.json` — the only existing compiler-ish artifacts; reuse their
    ledger/budget/contract pattern for XL's code generator.

*Skipped: deep source review of every `core/*.c` and `usecases/*` program, and all `bindings/mcp/node_modules` contents. Risk: symbol-level entry-point names for `xeno_xpv4_mmap.h`, `xeno_bucket_common.h`, `xeno_batch_common.h`, `xenofs.h`, `xenodb.h` and the llama.cpp hook are marked unverified and should be confirmed before use.*

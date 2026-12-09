# SuperSpear material for XL

> Source snapshot: `C:\Users\Yuri\Documents\superspear` + `XENO-2765\SPEAR-FAST-SLOTS.md`, read 2026-12-09.
> This document extracts what XL should reuse. It adds no new measurements of its own.

## Scope note (what was read / skipped)

**Read in full**
- `superspear/PAPER.md`, `README.md`, `RELEASE_NOTES.md`
- `superspear/packages/spear-kernels/index.d.ts`, `README.md`, `package.json`, `stats.js`
- `superspear/spear-rs/README.md`, `BENCH.md`
- `superspear/c99/README.md`, `superspear/validation/README.md`
- `superspear/docs/XENO-TOP50.md`, `superspear/.spear-primitives.json`
- `XENO-2765/SPEAR-FAST-SLOTS.md`
- `superspear/ledger/*.json` (91 records): every `formula`, `fast.formula`, `metric`, `level`,
  `speed.formulaCost/exactCost/speedup` extracted with a read-only script.

**Skimmed**
- `superspear/RESEARCH-REFERENCE.md` (513 lines): headline numbers, MISRA pipeline,
  kernel tables, honesty notes.

**Skipped (time-boxed)**
- `packages/spear-kernels/index.js` / `index.cjs` (977 KB generated bundle) and
  `spear-hall-of-fame.json` (1.5 MB): they are generated from the ledger, which is the
  source of truth I read directly.
- `spear-rs/src/*` Rust source, `docs/*.html` site assets, `img2threejs`, `node_modules`,
  `REPORTS`, `paper/`, `integrations`.
- No benchmark was re-run. Every speed/accuracy number below is quoted from the material,
  tagged by harness, and is **unverified on this machine**.

**Tag legend for the Speed/Access columns**
- `model` = cost-model units (ALU/SFU: mul/add = 1, div = 4, sqrt = 2, transcendental = 20).
- `VM` = `spear-rs` interpreter bench (median ns/elem, `BENCH.md`), relative only.
- `rustc` = emitted Rust kernel compiled `-O` (`spear-rs` emit-bench).
- `AVX2` = fused C AVX2+FMA vs **scalar libm** (`SPEAR-FAST-SLOTS.md` §9).
- `WASM` = export-audit wall clock, both sides compiled to WASM.
- `measured` = wall-clock on the cited rig; machine-specific, not portable.
- `MSE` = ledger metric (training-grid). `RMSE/max` = `spear verify` on the Rust probe grid.

---

## Discovered kernels and formulas

`abs(x)` below is `|x|` in the ledger syntax. `² ³ ⁵` are powers. Fast forms are
transcendental-free unless noted.

| Kernel / formula | Exact form or approximation | Source file | Accuracy | Speed (measured/modeled) | How XL reuses it |
|---|---|---|---|---|---|
| **SiLU / Swish** | exact `x/(1+e^(−x))`; fast `1.016356·relu(x) − 0.15849` | `ledger/silu.json` | MSE 0 (L5); fast MSE 7.3e-3, RMSE 8.6e-2, max 1.47e-1 | model 26u vs 34u; VM ×1.72; rustc ×8.8; AVX2 61.9×; **in-model non-fused 0.66× (slower)** | builtin `silu` + `swiglu`; fast slot as `@approx`; codegen C/WASM |
| **GELU** | exact `0.5x(1+erf(x/√2))`; fast `1.010719·relu(x) − 0.057684` | `ledger/gelu.json` | MSE 1.55e-34 (L5); fast MSE 3.0e-3, RMSE 5.45e-2 | model 24u vs 46u; PAPER ×6.57 modelled; WASM ×2.32 edge; AVX2 151.8× | builtin `gelu`; `erf` must be A&S 7.1.26; codegen |
| **Sigmoid** | exact `1/(1+e^(−x))`; fast `0.619014·x/(1.369594+abs(x)) + 0.5` | `ledger/sigmoid.json` | MSE 0 (L5); fast MSE 4.6e-4, RMSE 2.14e-2 | model 26u/34u; VM ×1.02; rustc ×7.4; AVX2 65.5× | builtin `sigmoid` |
| **Softplus** | exact `log(1+e^x)` (log floor 1e-30); fast `0.940496·relu(x) + 0.259938` | `ledger/softplus.json` | MSE 0 (L5); fast MSE 2.87e-2, RMSE 1.69e-1 | model 41u; VM ×1.81; AVX2 188× | builtin `softplus` |
| **Mish** | exact `x·tanh(log(1+e^x))`; fast `1.030038·relu(x) − 0.137209` | `ledger/mish.json` | MSE 0 (L5); fast MSE 5.65e-3 | model 62u; VM ×2.76; AVX2 250.6× | builtin/runtime |
| **Tanh-sat** | exact `tanh(x)`; fast `1.007047·clamp(x,−0.808092,1) − 0.067587` | `ledger/tanh_sat.json` | MSE 0 (L5); fast MSE 7.2e-3 | model 20u; VM ×0.99; rustc ×17.0; AVX2 119× | builtin `tanh` |
| **SwiGLU (fused)** | exact `u·(g/(1+e^(−g)))`; fast `u·(1.020356·relu(g) − 0.198136)` | `ledger/swiglu_fused.json` | MSE 0 (L5); fast MSE 7.56e-3 | model 27u; rustc ×6.7; fast slot **donated from SiLU** (same subtree shape) | builtin `swiglu` |
| **Temperature softmax** | exact `1/(1+e^(−Δ/T))`; fast `0.556217·Δ/(T+abs(Δ)) + 0.499371` | `ledger/temperature_softmax.json` | MSE 7.4e-47 (L5); fast MSE 1.25e-3 | model 30u; VM ×1.23; AVX2 35.9× | builtin `softmax`/`sigmoid_scaled` |
| **LogSumExp2** | exact `max(a,b)+log(e^(a−max)+e^(b−max))`; fast `0.968206·max(a,b)+0.199848` | `ledger/logsumexp2.json` | MSE 0 (L5); fast MSE 3.0e-2 | model 67u; PAPER ×2.47 measured / ×8.57 modelled; VM ×3.06; AVX2 159× | builtin `logsumexp` |
| **LayerNorm / RMSNorm rsqrt** | `1/√abs(x)` (written `x/√x³`) | `ledger/layernorm_scale.json` | MSE 0 (L5) | model 6u vs 3u exact (×0.5) | builtin `rsqrt`/`rmsnorm`; AVX2 `_mm256_rsqrt_ps` + 1 Newton step (logit err 2.6e-6) |
| **RoPE rotate** | `x·cos(θ) − y·sin(θ)` (ledger: `−sin(θ)·y + x·cos(θ)`) | `ledger/rope_rot.json` | MSE 0 (L5) | model 44u vs 43u; VM ×1.11; rustc ×1.0 | builtin `rope` |
| **RoPE frequency** | `cos(1024·e^(−0.287823·x))`, i.e. `θ_i = base^(−2i/d)` | `ledger/rope_freq.json` | MSE 3.2e-28 (L5) | model 43u | builtin `rope` |
| **Gaussian kernel** | `e^(−x²/2)` | `ledger/gaussian_kernel.json` | MSE 0 (L5) | model 23u; VM ×1.14 | builtin `gaussian` |
| **Gaussian CDF Φ(x)** | exact `0.5(1+erf(x/√2))`; fast `0.598605·x/(0.745251+abs(x)) + 0.5` | `ledger/gaussian_cdf.json` | MSE 1.39e-34 (L5); fast MSE 7.6e-4 | model 23u; VM ×1.01; **×1.48 vs the real erf reference** (the ×1840 Monte-Carlo figure is withdrawn by PAPER §4.3) | builtin `normcdf` |
| **Huber loss** | exact `0.5·min(abs(x),1)² + (abs(x) − min(abs(x),1))`; fast `0.945573·abs(x) − 0.349314` | `ledger/huber_loss.json` | MSE 0 (L5); fast MSE 6.8e-3 | model 9u vs 5u; VM ×2.91 | builtin `huber` |
| **Smoothstep** | exact `x²(3−2x)`; fast `1.198499x − 0.099249` | `ledger/smoothstep.json` | MSE 0 (L5); fast MSE 1.45e-3 | model 4u; VM ×1.58 | builtin `smoothstep` |
| **Smootherstep** | exact `6x⁵ − 15x⁴ + 10x³`; fast `1.606609·clamp(x,0.19735,0.801) − 0.302433` | `ledger/smootherstep.json` | MSE 3.57e-31 (L5); fast MSE 3.13e-4 | model 12u; VM ×2.99 | builtin `smootherstep` |
| **sRGB decode** | exact `exp(2.2·log(x))` = `x^2.2`; fast `0.99175x² − 0.018028` | `ledger/srgb_decode.json` | MSE 1.06e-33 (L5); fast MSE 1.30e-4 | model 41u vs 22u; VM ×1.16 | runtime `color` module |
| **Probit quantile** | rational polynomial (Acklam-style) + Newton correction; fast 15u rational | `ledger/probit_quantile.json` | MSE 4.68e-17 (L5); fast MSE 2.36e-3 | precise 959u (cost ×0.029 vs exact); **VM ×83.94 fast gain** | runtime `probit` (used by `stats.js` VaR/p-values) |
| **Elliptic K(m)** | 4-level AGM `π/2 / AGM(1,√(1−m))`; fast `−0.864881·log(acos(m)) + 1.909222` | `ledger/elliptic_k.json` | MSE 3.77e-29 (L3); fast MSE 1.04e-3 | model 121u; VM ×17.67 | runtime special functions |
| **Kerr deflection** | `4/b + 11.781/b² + 42.667/b³`; fast `27.236·(1.1707/b)² + 0.119` | `ledger/kerr.json` | MSE 1.70e-23 (L2); fast MSE 1.47e-3 | model 17u; VM ×1.65; RESEARCH-REFERENCE ×1.93 WASM | runtime science |
| **KdV soliton** | exact `2·sech²(0.5(x−4t))`; fast `−1.6186·max(√abs(6.6677−max(3.3146,x)),0.6237)+2.9727` | `ledger/kdv_soliton.json` | MSE 0 (L5); fast MSE 1.38e-3 | model 53u; PAPER ×6.94 measured; VM ×2.24 | runtime science |
| **PMT (loan payment)** | exact `r·e^(n·ln(1+r))/(e^(n·ln(1+r))−1)`; fast `atan` hybrid | `ledger/pmt_finance.json` | MSE 0 (L5); fast MSE 4.37e-7 | model 90u; VM ×1.33; RESEARCH-REFERENCE ×1.38 vs textbook | runtime finance |
| **Concurrence (pure)** | `2·abs(a·d − b·c)` | `ledger/concurrence_pure.json` | MSE 0 (L5) | model 5u vs 7u exact; VM ×1.4; cheaper than the hand-written estimate | runtime quantum |
| **Lorentz factor** | `1/√abs(1−β²)` | `ledger/lorentz.json` | MSE 0 (L5) | model 9u; VM ×1.17 | builtin science |
| **Lambert W₀** | `x·relu(e^x)` | `ledger/lambert_w.json` | MSE 0 (L5) | model 22u; VM ×1.23 | runtime special |
| **Bessel J₂** | series head + gated tail composite; fast `−0.301178·(…+cos x)+0.311008` | `ledger/bessel_j2.json` | MSE 5.71e-6 (L4); fast MSE 9.95e-3 | model 154u; VM ×12.45 | runtime special |
| **A-weighting** | rational in `x²` with `log` and `sqrt` | `ledger/a_weighting.json` | MSE 2.6e-30 (L5) | model 45u; VM ×0.99 | runtime audio |
| **KV-cache eviction** | score `4.5·S + A + R` (sink, attention mass, recency), keep top-k | `ledger/kv_cache.json`, `validation/README.md` | retention 80.31% vs H2O 80.20%, StreamingLLM 80.07%, oracle 90.85% (PAPER protocol); keep=256 59.67% vs 56.91%, keep=128 46.26% vs 44.57% (FAST-SLOTS §10.2) | no kernel speedup claimed; policy cost 0u | runtime `kv_evict` policy |
| **Damped pendulum** | clamped carrier `max(cos t,0.6828)·cos(2.7873t)` | `ledger/damped_pendulum.json` | MSE 6.76e-4 (L2) | model 46u vs Euler-Cromer 1,500u → **×33** | runtime ODE surrogate |

---

## The fast-slot mechanism

1. **Two validated operating points per law.** The ledger stores a **precise champion**
   (lowest error ever found) and a **fast** variant (cheapest form that passes the
   level-2 validation gate). Fast slots exist for 55–65 tasks depending on the version
   (55 in the current ledger, 64 in `BENCH.md`).
2. **What a fast slot is.** A transcendental-free algebraic form, usually 2–8 cost units:
   relu-affine (`a·relu(x)+b`), rational (`a·x/(c+abs(x))+0.5`), clamp-affine, or hinge /
   piecewise-linear. FP16-safe (only relu/mul/add/min/max).
3. **How they are produced.** Padé/Taylor substitution, git-history backfill,
   constant refinement, and **donation between sister tasks with the same subtree shape**
   (`swiglu_fused` inherits SiLU's 3-unit relu slot instead of a 23-unit Padé).
4. **A fast slot is not automatically faster.** `BENCH.md` measures 6 fast slots slower
   than their champion (`erf_prob` ×0.77, `fog_exp2` ×0.69, `amp_damp_fid` ×0.58, …).
   Measured wall clock is authoritative; the ledger drops any fast slot that measures slower.
5. **Refit ladder** (`SPEAR-FAST-SLOTS.md` §4): 2-param → hinge `relu(x−c)` → piecewise-linear
   hat basis K=8/K=16. Error falls ~4× per doubling of K at ~2 ops/knot
   (SiLU RMSE 8.56e-2 → 1.84e-2 → 4.18e-3).
6. **Domain-restricted refit** (§7): fitting on the high-density range and clipping the tail
   is the practical recipe. Real Qwen2.5 SiLU activations: median `abs(x)` 0.62, p99 2.96,
   p99.9 4.93, max 39.91.

## Codegen backends

| Backend | Where | Notes |
|---|---|---|
| **JS** | `packages/spear-kernels` (`precise.js`, `.eval`) | reference closure |
| **WASM** | hand-rolled encoder `src/lib/spear/wasm.ts` | f64 in/out, imports `env.*` |
| **MISRA-C:2012 C99** | `toMisraC` + `lintMisraC`, `c99/README.md` | `float32_t`, no malloc, branchless, no loops, no `powf` |
| **CUDA C** | `precise.c` (`__device__`) | per kernel |
| **PyTorch** | `precise.py` (`torch.*`) | per kernel |
| **Triton** | `spear-rs emit --triton` | generation is tested (`ast.parse`), GPU execution is **not** claimed |
| **Rust** | `spear-rs emit` | scalar `#[inline(always)]` + fused `*_into` slice pass |

## Parity & safety rules XL must inherit

These rails are part of the numerical contract. Discovered formulas were evolved against
them, so a bare operator is **not** an equivalent substitution.

1. **Protected division (`pdiv`).** Denominator floored at ±1e-4 with sign preserved;
   result clamped to ±1e4. Several champions exploit this as free saturation
   (the Gaussian CDF's tiny divisor is a hard plateau). Never lower `pdiv` to bare `/`.
2. **`exp` input clamped to ±50** to avoid `inf`.
3. **`log` input floored at 1e-30.**
4. **`asin` / `acos` input clamped to ±1.**
5. **`sqrt` is `sqrt(abs(x))`** — the engine does not distinguish the sign.
6. **`erf` is Abramowitz & Stegun 7.1.26**, same constants *and same order*, for bit parity
   with `math-utils.ts` (and the WASM `env.erf` helper in the kernels README).
7. **WASM import surface** (`env.*`): `exp, sin, cos, atan, asin(clamped), log(floored),
   tanh, acos(clamped), erf`.
8. **Parity tolerance.** C↔WASM↔JS within **1e-4 relative** by default, **1e-3** for 8
   documented kernels. No ULP bound is published anywhere in the material: XL must define
   its own ULP budget, because the contract is relative error, not bit-exactness.
9. **MISRA-C:2012 constraints.** Zero dynamic allocation, branchless (`fminf`/`fmaxf`),
   fixed-width types, no loops, FMA-friendly Horner shapes, `powf` forbidden. Static lint
   is **not** formal MISRA certification (`c99/README.md`).
10. **f32 contract.** The C99 backend emits binary32 on supported GCC targets and is *not*
    bit-equivalent to the f64 interpreter or the Rust backend in general. `--f32` rounds
    constants to 9 decimals and keeps the tree structure.
11. **Domain discipline.** Domains are declared for only 40/90 tasks; the rest use heuristic
    spans for timing. Kernels are accurate **on their benchmark domains only**; extrapolation
    is not guaranteed. XL should carry the domain with every `@approx` and reject/clamp
    out-of-domain inputs by policy.
12. **OOD gate.** Discovery already scores candidates on an extrapolation band outside the
    training support; XL's optimizer should keep the same "feasible dominates infeasible" rule.
13. **Fast-slot promotion gate.** Promote on deterministic downstream metrics (top-1
    agreement, max relative logit error), and only after measuring on the target harness.

---

## Top 10 must-use

1. **Protected-division rail set** (`pdiv`, `exp±50`, `log 1e-30`, `asin/acos±1`, `sqrt|x|`,
   A&S `erf`) as XL's numeric substrate. Everything else assumes it.
2. **Cross-backend parity harness**: JS ↔ WASM ↔ C ↔ Rust ↔ torch, op-by-op tests plus a
   permanent CI sweep over all ledger champions.
3. **Dual operating points** per kernel (`precise` + validated `fast`) with an explicit
   accuracy/latency budget in the type or attribute system.
4. **The fast-slot algebra**: relu-affine, rational sigmoid, clamp-affine, hinge, and the
   piecewise-linear hat basis (K=8/16) as a precision knob.
5. **RoPE**: rotation `x·cosθ − y·sinθ` and frequency `θ_i = base^(−2i/d)`.
6. **RMSNorm / LayerNorm rsqrt**: `1/√x`, with `_mm256_rsqrt_ps` + one Newton step.
7. **Softmax glue**: temperature-scaled sigmoid and the LogSumExp2 max-shifted form.
8. **Fused SwiGLU**: `u·silu(g)`, inheriting SiLU's fast slot by subtree shape.
9. **MISRA-C:2012 C99 lowering rules** (branchless, no malloc, fixed-width, Horner) as a
   first-class XL codegen target.
10. **KV-cache eviction policy** `4.5·S + A + R` as a runtime decision primitive that beats
    H2O/StreamingLLM on retained attention mass.

---

## Caveats, contradictions and unverified claims

- **Version drift.** `RELEASE_NOTES.md` describes a 48-task registry and the ×1840 Gaussian
  CDF figure; `README.md`/`RESEARCH-REFERENCE.md` describe 90 tasks and 60 exact solves;
  `PAPER.md` explicitly **withdraws** the ×1840 figure. Treat the ledger as authoritative
  and the narrative docs as versioned snapshots.
- **Speed numbers never agree across harnesses** (they are not supposed to): SiLU is
  VM ×1.72, `rustc` ×8.8, AVX2 61.9× vs scalar libm, WASM ×2.12, and 0.66× inside a
  framework. KdV is ×6.94 in PAPER but ×2.24 in `BENCH.md`. Always quote the harness.
- **AVX2 speedups are against scalar `libm`**, not against vectorized SIMD `exp/erf` or
  fused framework kernels. Against those, gains shrink.
- **The in-model result is an honest negative**: swapping `F.silu` for a multi-op fast
  formula made Qwen2.5-0.5B slower (0.66× prefill, 0.74× generation) and dropped top-1 to
  0.612 until fused in C (pw8: 2.75× bare-op, top-1 0.913). Fuse; never ship multi-op Python.
- **Discrepancy in the sigmoid fast slot**: `SPEAR-FAST-SLOTS.md` §1 lists
  `0.605014·x/(1.24384+abs(x))+0.5`, the current ledger has
  `0.619014·x/(1.369594+abs(x))+0.5`. The ledger value is used above.
- **KV retention differs by protocol**: 80.31% (PAPER, distilgpt2, 72 samples) vs 59.67%
  (FAST-SLOTS §10.2, Qwen2.5, seq 2048, keep=256). Both beat H2O, but they are different
  experiments and must not be averaged.
- **Unverified here**: every ns/element, speedup and retention number. No benchmark was
  re-run; no ULP bound exists to verify against.
- **Not a safety certification**: MISRA lint and sampled parity checks are engineering
  gates, not formal verification. README says so explicitly.

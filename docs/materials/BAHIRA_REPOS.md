# BAHIRA REPOSITORY SURVEY (for XL)

## Scope

- **Inspected:** 72 local units — 69 clones in `C:\Users\Yuri\Documents\xeno-repos`, the profile repo `C:\Users\Yuri\Documents\bahira`, the SPEAR engine checkout `C:\Users\Yuri\Documents\superspear`, and `C:\Users\Yuri\Documents\XENOCODEX\xenocodex.txt` (a single 37,843-byte master codex file, not a git clone).
- **How:** manifest-level only. For each repo: README first lines, top-level file/directory listing, build manifest presence (Makefile / Cargo.toml / package.json / pyproject.toml). No source file was deep-read. Prices/claims quoted below come from the READMEs, not from re-running the code.
- **Remote enumeration:** network to GitHub **was available** in this session. `GET https://api.github.com/users/bahira/repos` returns **155 public repos** (100 + 55 across two pages). The 69 `xeno-repos` clones plus `bahira` and `superspear` are a subset; the remaining 84 are unrelated/product repos (landing pages, CRM/marketing automations, templates, `SentinelOS`, `SpearVM`, `TensorFold`, `omega-inference`, `franken-spear`, `pomerado`, etc.) and were **not** cloned or inspected. Local clones are authoritative for this survey.
- **Not reached:** repo internals below top level (except where a named subdirectory was listed), test suites, benchmark corpora, and all non-cloned remote repos. `XENOCODEX` has no directory structure at all — one text file.

## Repository table

Priority is for XL (an AI-optimized programming language): **high** = semantics/compiler/numeric core or exact-retrieval primitive, **med** = useful algorithm or domain lifting, **low** = evidence, demos, or peripherals.

| Repo | Purpose (1 line) | Language/stack | Useful artifact for XL (specific file/API) | Priority |
|---|---|---|---|---|
| `xeno` | Lossless multi-format compressor: Subbotin range coder, 6 modes, entropy router XN27, SIMD v7 decoder | C11, Python CLI, Makefile | `core/xeno_core.h`, `core/xeno_cross.h`, `core/xeno_lib.c` | high |
| `xeno-exact-numerics` | Exact, associative BF16/int arithmetic (bucket-by-exponent dot products, dual-blind matmul) | C11 | `usecases/xeno_bucket`, `usecases/xeno_plusultra`; README identity `(-1)^S*(128+M)` | high |
| `xeno-codex-v8-repro` | Independent re-run of five Codex v8.0 programs on a 2-core machine | C11 | `xpv4_core.h`, `xpv4_core_d64.h`, `test_qubo40_v2.c`, `test_schrod.c` | high |
| `xeno-photon` | PHOTON reverse-engineering + XENO-PHOTON 3-tier INT8 BVH retrieval; Codex v4→v9 monographs | C, Python, PyTorch binding | `code/libxpv4.h`, `code/libxpv4.c`, `code/xpv4_torch.py`, `PAPER.md`, `CODEX-V9.0.md` | high |
| `xeno-papers` | Written record of XENO: consolidated monographs and T4 rerun | Markdown, Jupyter | `XENO_PAPER_CODEX_v2.md`, `XENO_PAPER_CODEX_v3.md`, `XENO_T4_RERUN_2026-12-04.md`, `notebooks/XENOCLEAN_T4_2026-12-04.ipynb` | high |
| `xeno-kv` | KV-cache compression/pruning: RoPE-aware AR(2)+tANS, Hölder page pruning, semantic eviction | C11 | `xeno.h`, `xeno_rope_kv.c`, `xeno_system.c`, `features/07_kv_semantic_eviction.c` | high |
| `xeno-selfspec` | Speculative decoding where draft and verifier are the same model at different precision tiers | C11 | `xeno_system.c`, `unified4k_selfspec.c` | high |
| `xeno-unified4k` | Per-4096-weight-tile router between Top7-3Bit, v7-4Bit and v6-tANS | C11 | `unified4k_selfspec.c`, `reimpl/` | high |
| `xeno-moe` | ZeroCopy-MoE: route Top-2 experts, decode only selected experts in-register | C11 | `zerocopy_moe.c` | high |
| `xeno-llamacpp` | GGML types `XENO_Q6`/`XENO_Q8` for llama.cpp + AVX2 Q8 dot | C11, ggml-style headers | `xeno_ggml_types.h`, `xeno_q6q8.h`, `test_xeno_types.c` | high |
| `xenocc` | Compiler pass: embed compressed tensors, rewrite consumer loop into `xeno_v7_gemv_blk` | C + build pass | `core/xeno_core.h`, `xenocc/` | high |
| `xpv4-avx512` | AVX-512 VNNI (`vpdpbusd`/`vpdpwssd`) bounds kernels, bit-identical to AVX2 | C11 + AVX-512 intrinsics | `xp512.h`, `xp512_kernels.c`, `xp_avx512.c` | high |
| `xpv4-exact-vecdb` | Zero-build exact vector search: dual AABB/ball branch-and-bound, 100% recall | C11 | `src/xp_uc2_vecdb.c`, `docs/`, `test/` | high |
| `xpv4-exact-vec-d128` | Exact Top-K over 2^20 vectors at D=128, page+chunk pruning | C11 (AVX2) | `xp_vec_d128.c` | high |
| `xpv4-d128` | GQA attention at D=128 over 1M keys, brute-force FP32 softmax check | C11 (AVX2) | `xp_d128_gqa.c`, `xp512_d128.h`, `xp512_d128.c` | high |
| `xpv4-kv-router` | Keep full KV in CPU DRAM, route hot chunks + 268-byte summary over PCIe | C11 | `src/` (engine), `xp_kv_router.c` equivalent, `docs/` | high |
| `xpv4-kvrouter-d128` | Top-K page routing over 2^20-key KV cache at D=128 | C11 | `xp_kvrouter_d128.c` | high |
| `xpv4-moe-d128` | Per-expert top-M token routing over 2^20 tokens at D=128 | C11 | `xp_moe_d128.c` | high |
| `xpv4-tristream-d128` | Energy-weighted T0 stream (25% dims) measured against exact score | C11 | `xp_tristream_d128.c` | high |
| `xpv4-xenosort` | Restore locality: SimHash→Gray→radix sort before building XPv4 index | C11 | `xp_xenosort.c`, `run.sh` | high |
| `xpv4-xenosort-d128` | Same locality reorder, D=128, measured against dual bound | C11 | `xp_xenosort_d128.c` | high |
| `xpv4-omp` | Orthogonal Matching Pursuit over 1M-atom Gabor dictionary | C11 | `xp_omp.c`, `diag_omp.py` | med |
| `xpv4-omp-d128` | OMP over 2^20 atoms, D=128, `UB_abs = max(UB(+r), UB(-r))` | C11 | `xp_omp_d128.c` | med |
| `xpv4-lattice-sieve` | Nearest-pair sieve over 64D cloud, 4-way AVX2 int8 dot | C11 (AVX2) | `xp_lattice_sieve.c` | med |
| `xpv4-lattice-sieve-d128` | Lattice sieve at D=128 over 2^20 points | C11 | `xp_lattice_sieve_d128.c` | med |
| `xpv4-lattice-d128` | CVP lifting `K_v=[v,||v||^2]`, `Q=[2q,-1]` at D=128 | C11 | `xp_lattice_d128.c` | med |
| `xpv4-fgt-63d` | Exact Gaussian KDE / mean-shift in 63D via lifted dot product | C11 | `src/` | med |
| `xpv4-fgt-d128` | 127-d Gaussian KDE lifted to D=128 | C11 | `xp_fgt_d128.c` | med |
| `xpv4-rocs` | Continuous Tanimoto (ROCS) over 1M conformers via Dinkelbach | C11 | `xp_rocs.c` | med |
| `xpv4-rocs-d128` | Tanimoto ratio at D=128, Dinkelbach + dual bound | C11 | `xp_rocs_d128.c` | med |
| `xpv4-sharpe` | Constrained Sharpe maximization over 1M portfolios via Dinkelbach | C11 | `xp_sharpe.c` | med |
| `xpv4-sharpe-d128` | Sharpe ratio at D=128 | C11 | `xp_sharpe_d128.c` | med |
| `xpv4-coulomb` | Softened 1/r over 1M particles, 14-Gaussian SOG + Morton-3D multipole BVH | C11 | `coulomb.c` | med |
| `xpv4-crispr` | Exact CRISPR off-target screen over 1M loci, 16-nt one-hot in 64D | C11 | `xp_crispr.c` | med |
| `xpv4-crispr-d128` | 32-mer CRISPR search at D=128, Hamming lifting | C11 | `xp_crispr_d128.c` | med |
| `xpv4-shannon-map` | Exact ML soft decoding over 2^20 codewords of a (64,20) code | C11 | `xp_shannon_map.c` | med |
| `xpv4-shannon-d128` | Soft-MAP decoding of a 2^20-codeword (128,20) code | C11 | `xp_shannon_d128.c` | med |
| `xpv4-ising-20q` | Exact ground state of 20-spin Ising/QUBO, 8 Hamiltonians at once | C11 | `xp_ising_20q.c` | med |
| `xpv4-quantum-d128` | 20-qubit hypercube ground state + Gibbs thermodynamics at D=128 | C11 | `xp_quantum_d128.c` | med |
| `xpv4-qubo-verify` | Independent optimality certificate for 32/36/40-qubit QUBO | C11 | `xp_qubo_verify.c` | med |
| `xpv4-hopfield-thermo` | Hopfield recall + Boltzmann free-energy oracle over XPv4 hierarchy | C11 | `src/xp_hopfield_thermo.c` | med |
| `xpv4-hopfield-d128` | Thermodynamic oracle over 2^20 patterns at D=128 | C11 | `xp_hopfield_d128.c` | med |
| `xpv4-policy-brain` | Weightless controller over 1M (state, action) experiences, live one-chunk patch | C11 | `xp_policy_brain.c` | med |
| `xpv4-policy-d128` | Softmax-weighted mean action at D=128, int8 vs FP32 paths | C11 | `xp_policy_d128.c` | med |
| `xpv4-reasoner-6hop` | Six-hop hetero-associative reasoning over 1M memories, PHOTON baseline | C11 | `xp_reasoner_6hop.c` | med |
| `xpv4-reasoner-d128` | Six-hop reasoning at D=128, top-K + softmax value propagation | C11 | `xp_reasoner_d128.c` | med |
| `xpv4-plato-telepathy` | Cross-model latent transfer with zero KV rebuild via Procrustes key `(R,s)` | C11, Python check | `xp_plato_telepathy.c`, `procrustes_check.py` | med |
| `xpv4-plato-d128` | Plato transfer at D=128, Higham polar iteration | C11 | `xp_plato_d128.c` | med |
| `xpv4-sonar-3d` | SRP-PHAT 3D localization over 1M voxels, 8 sensors | C11 | `xp_sonar_3d.c` | med |
| `xpv4-sonar-d128` | SRP-PHAT at D=128 with GCC-PHAT query | C11 | `xp_sonar_d128.c` | med |
| `xpv4-splat-ray` | 1M-splat CPU ray tracing via Veronese–Plücker lifting + Morton sort | C11 | `splat.c` | med |
| `xpv4-splatray-d128` | Splat ray score at D=128 | C11 | `xp_splatray_d128.c` | med |
| `xpv4-symreg` | Symbolic physics discovery over 1M-equation genome by correlation | C11 | `xp_symreg.c` | med |
| `xpv4-symreg-d128` | Symbolic regression at D=128, Pearson R as dot product | C11 | `xp_symreg_d128.c` | med |
| `xpv4-grain-audio` | Granular synthesis with exact grain index vs 16:1 page-mean path | C11 | `src/xp_grain_audio.c`, `exact.wav`/`coarse.wav` | low |
| `xpv4-grain-audio-d128` | Nearest-grain retrieval at D=128 over 2^16 grains | C11 | `xp_grain_d128.c` | low |
| `xpv4-cuda-d128` | GPU port of D=128 pruning | CUDA | `xp_d128.cu`, `hostsim.c` — **README says compile-unverified, never run** | low |
| `xpv4-gwt-swarm-d64` | Robust IRLS Plato key + swarm reimplementation at D=64 | C11 + Makefile | `xp_gwt_swarm.c` | low |
| `xeno-gpu` | WebGPU shaders + extracted CUDA prototypes from Codex v3.0 T4 | WGSL, CUDA | `web/`, `cuda/`, `usecases/` — **not executed on GPU here** | med |
| `xeno-kernel` | Bare-metal x86-64 UEFI kernel that runs the XENO codec without libc | x86-64 asm + C | `kernel.asm`, `xeno_k.c`, `payload.xn27`, `build_xeno_kernel.ps1` | med |
| `xeno-zcomp` | GPR-only tANS-11 for Linux zram/zcomp (no FPU state) | C11 | `xp_zcomp.c` | med |
| `xeno-osfs` | Transparent compressed filesystem (LD_PRELOAD shim / Windows IAT hook) | C (Linux/Windows) | `core/xeno_core.h`, `osfs/` | med |
| `xeno-db` | Compressed columnar OLAP store with min/max pushdown | C11 | `suite/xenodb.c`, `miracles/xenodb.c`, `xenodb_demo.py` | med |
| `xeno-video` | Lossless screen-capture video codec, 4.5x vs FFV1 | C core + Python | `video/`, `data/` | low |
| `xeno-quantum` | Sparse compressed state-vector quantum simulator (Hadamard in compressed space) | C11 | `top20.c` | med |
| `xeno-prototypes` | Ten standalone research prototypes (compression, KV eviction, 3DGS, SIMD range coder) | C11 | `features/`, `xeno.h` | med |
| `xeno-dna` | Synthetic-DNA storage: homopolymer-free 6-trit byte encoding + algebraic self-healing | C11 | `trinity.c` | low |
| `xeno-bench` | Reproducible benchmarks on real corpora (BF16 vs zlib/lzma, video vs FFV1/x264) | Python, Node | `bench_py.py`, `bench_js.mjs`, `bench_video.py` | low |
| `xenocodec` | PyPI package `xenocodec` (`import xeno_py`): BF16 codec bindings, tensor container, vector index | Python, pyproject | `pyproject.toml`, `xeno_py/`, `tests/` | med |
| `bahira` | Profile + paper index site (`bahira.github.io/bahira`), 30+ XENO papers as MD/HTML/PDF | Markdown, HTML, Python exporter | `docs/llms.txt`, `docs/papers/XPv4.md`, `docs/papers/Sub-11 ms ... 1.074 Billion ... .md`, `ENGINEERING-PORTFOLIO.md` | med |
| `superspear` | SPEAR Lab: symbolic regression engine compiling closed forms to verified WASM/C99/Python-PyTorch; Rust core + MCP | TypeScript/Next.js, Rust, C99, WASM | `spear-rs/src/ir.rs`, `spear-rs/src/emit.rs`, `spear-rs/src/eval.rs`, `packages/spear-kernels/index.js`, `c99/README.md` | high |
| `XENOCODEX` (file) | XENO-PHOTON master codex v8.0: full math spec, silicon structures (AVX2/CUDA `__dp4a`), repro data, empirical registry | Plain text (37.8 KB) | `C:\Users\Yuri\Documents\XENOCODEX\xenocodex.txt` | high |

## Cross-repo capabilities

**1. Exact / bit-exact numerics**
- `xeno` (`core/xeno_core.h`), `xeno-exact-numerics` (bucket-by-exponent int64 identity, dual-blind matmul), `xpv4-avx512` (AVX-512 VNNI bit-identical to AVX2), `xeno-llamacpp` (`xeno_ggml_types.h` Q6/Q8 blocks), `xenocodec` (`xeno_py` BF16 save/load).
- Shared invariant across the ecosystem: `memcmp == 0` or the claim is not made. XL needs a first-class `exact` numeric type and an assert/verify primitive for this.

**2. XPv4 exact retrieval (the dominant theme)**
- Engine: `xpv4-exact-vecdb` (`src/xp_uc2_vecdb.c`), `xpv4-exact-vec-d128` (`xp_vec_d128.c`), `xeno-photon/code/libxpv4.h` (portable library + PyTorch binding), `xeno-codex-v8-repro/xpv4_core.h` (minimal core header).
- Page hierarchy: pages of 256, chunks of 16; per block int8/float box `[L,U]`, centroid `mu`, exact radius `R`.
- Pruning bound (repeated verbatim in ~50 READMEs): `UB(B) = min( sum_d max(Q_d L_B[d], Q_d U_B[d]), <Q,mu_B> + |Q| R_B )` — Hölder for the box, Cauchy–Schwarz for the ball.
- Exactness proof pattern: bound is provably `>= max_t <Q,K_t>`, survivors reranked in FP32, recall checked 100% against brute force. `xpv4-qubo-verify` extends this to an optimality certificate.

**3. Domain liftings onto XPv4 (D=64 and D=128 variants)**
- Lifting identity `K=[x, -0.5||x||^2]` appears in `xpv4-fgt-*`, `xpv4-policy-*`; quadratic liftings `K=[x,||x||^2]` in `xpv4-lattice-*`, `[x,-||x||^2]` with parametric query in `xpv4-rocs-*` and `xpv4-sharpe-*` (Dinkelbach fractional programming); Veronese–Plücker in `xpv4-splatray-*`; one-hot Hamming in `xpv4-crispr-*`; `±1` sign vectors in `xpv4-ising-20q`, `xpv4-shannon-*`, `xpv4-quantum-d128`; Gauss-lifted phase in `xpv4-sonar-*`; Procrustes `(R,s)` in `xpv4-plato-*`; OMP residual in `xpv4-omp-*`; CP/atom pursuit in `xpv4-gwt-swarm-d64`.
- Each lifting is a candidate XL type: a vector space with an exact inner product plus an indexable bounding structure.

**4. Compression codecs**
- `xeno` (6 modes + XN27 router + v7/Top15-4Bit), `xeno-unified4k` (per-tile router), `xeno-moe` (decode-only-selected-experts), `xeno-kv` (RoPE AR(2) + tANS-11), `xeno-db` (pushdown without decompress), `xeno-video`, `xeno-zcomp` (tANS-11, GPR only), `xeno-llamacpp` (GGML block types), `xeno-dna` (6 trits/byte, differential bases), `xeno-osfs` (transparent FS layer).

**5. Kernels / SIMD**
- `xpv4-avx512` (`xp512_kernels.c`, int16×int16 → int32 VNNI), `xeno` v7 decoder (hand-written x86-64), `xpv4-lattice-sieve` (4-way AVX2 int8 dot), `xeno-llamacpp` (AVX2 Q8 dot), `xv4-omp`, `xeno-gpu/web` (WGSL). `xeno-kernel` shows the codec running with no OS/libc at all.

**6. GPU**
- `xeno-gpu` (WebGPU shaders + verbatim CUDA notebook sources, not compiled here), `xpv4-cuda-d128` (`xp_d128.cu` + `hostsim.c`; README: **COMPILE-UNVERIFIED**, never run). Treat GPU claims as unverified.

**7. Self-speculation / precision tiers**
- `xeno-selfspec` (`xeno_system.c`), `xeno-unified4k` (`unified4k_selfspec.c`), `xpv4-tristream-d128` (T0 energy stream). Same-model draft at T0/T1, exact v7 GEMV verify of K+1 tokens.

**8. MoE**
- `xeno-moe` (`zerocopy_moe.c`), `xpv4-moe-d128` (top-M token routing per expert). Router exactness is the shared claim.

**9. KV cache**
- `xeno-kv` (`xeno_rope_kv.c`, `xeno_system.c`, `features/07_kv_semantic_eviction.c`), `xpv4-kv-router`, `xpv4-kvrouter-d128`.

**10. Quantum / spin / partition functions**
- `xeno-quantum` (`top20.c`, compressed state vector), `xpv4-ising-20q`, `xpv4-quantum-d128`, `xpv4-qubo-verify`, `xpv4-hopfield-thermo`, `xpv4-hopfield-d128`.

**11. Scientific / geometric / financial liftings**
- Physics: `xpv4-coulomb`. Chemistry: `xpv4-rocs*`, `xpv4-crispr*`. Audio: `xpv4-grain-audio*`. Sensing: `xpv4-sonar*`. Graphics: `xpv4-splat-ray*`. Finance: `xpv4-sharpe*`. Coding theory: `xpv4-shannon-*`. Control: `xpv4-policy-*`. Symbolic: `xpv4-symreg*`, `xpv4-reasoner-*`, `xpv4-plato-*`.

**12. Compiler / toolchain / packaging**
- `xenocc` (tensor-aware compiler pass), `xenocodec` (Python bindings), `superspear` (`spear-rs/src/ir.rs`, `emit.rs`, `eval.rs`; `packages/spear-kernels` WASM/C99/PyTorch emission), `xeno-llamacpp` (external format integration).

**13. Specification / evidence**
- `XENOCODEX/xenocodex.txt` (master math spec), `xeno-papers/XENO_PAPER_CODEX_v2.md` and `v3`, `xeno-photon/CODEX-V5..V9`, `bahira/docs/papers/*.md` (30+ paper index), `xeno-codex-v8-repro` (cross-machine reproduction), `xeno-bench`.

## Top 10 must-mine

1. `C:\Users\Yuri\Documents\XENOCODEX\xenocodex.txt` — master codex: full math, silicon structures, hyperparameters, empirical registry.
2. `C:\Users\Yuri\Documents\xeno-repos\xeno-photon\code\libxpv4.h` (+ `libxpv4.c`, `xpv4_torch.py`) — the only public XPv4 library API in the ecosystem.
3. `C:\Users\Yuri\Documents\xeno-repos\xeno-codex-v8-repro\xpv4_core.h` (+ `xpv4_core_d64.h`) — compact, readable XPv4 core.
4. `C:\Users\Yuri\Documents\xeno-repos\xeno\core\xeno_core.h` (+ `xeno_cross.h`, `xeno_lib.c`) — the compression engine every other XENO repo depends on.
5. `C:\Users\Yuri\Documents\xeno-repos\xeno-exact-numerics\usecases\xeno_bucket` (+ `xeno_plusultra`, README) — exact associative arithmetic; the semantic foundation for XL numeric types.
6. `C:\Users\Yuri\Documents\xeno-repos\xpv4-avx512\xp512.h` + `xp512_kernels.c` — exact int16 VNNI bound kernels and scalar oracle.
7. `C:\Users\Yuri\Documents\xeno-repos\xeno-kv\xeno_rope_kv.c` + `xeno_system.c` + `features\07_kv_semantic_eviction.c` — RoPE-aware KV compression and page pruning.
8. `C:\Users\Yuri\Documents\xeno-repos\xeno-llamacpp\xeno_ggml_types.h` + `xeno_q6q8.h` — concrete quantized block types and dot-product API for an AI runtime.
9. `C:\Users\Yuri\Documents\superspear\spear-rs\src\ir.rs` + `emit.rs` + `packages\spear-kernels\index.js` — symbolic IR and multi-backend kernel emission (WASM/C99/PyTorch), closest thing to an XL compiler front end.
10. `C:\Users\Yuri\Documents\xeno-repos\xeno-unified4k\unified4k_selfspec.c` + `xeno-selfspec\xeno_system.c` — per-tile routing and self-speculative precision tiers, i.e. how XL would express mixed-precision execution.

Also worth opening early: `C:\Users\Yuri\Documents\xeno-repos\xeno-papers\XENO_PAPER_CODEX_v2.md` and `C:\Users\Yuri\Documents\bahira\docs\papers\XPv4.md` for the consolidated theory.

## Caveats

- All performance numbers are the READMEs' own claims on an i7-7660U / 2-core WSL machine unless stated otherwise; nothing was re-run during this survey.
- GPU material (`xeno-gpu`, `xpv4-cuda-d128`) is explicitly unverified upstream.
- 84 remote bahira repos are not cloned locally and were not surveyed; if the user wants "all repos", they must be cloned first (network was available in this session).

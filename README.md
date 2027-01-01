# HerculeX's sheet tracing, 1.7 to 2.3 times faster on processors, with the same files

*Part of my **Vesuvius Challenge** open-source portfolio: [vesuvius-worklog](https://github.com/mh0pe/vesuvius-worklog) · [fast-ink-maps](https://github.com/mh0pe/fast-ink-maps) · [vesuvius-accelerators](https://github.com/mh0pe/vesuvius-accelerators) · [vesuvius-hunt-skill](https://github.com/mh0pe/vesuvius-hunt-skill) · [marks-between-scans](https://github.com/mh0pe/marks-between-scans) · [cut-and-rejoin](https://github.com/mh0pe/cut-and-rejoin) · [**faster-herculex**](https://github.com/mh0pe/faster-herculex) · [awesome-project-vesuvius](https://github.com/mh0pe/awesome-project-vesuvius) · [Research Preprints](https://github.com/mh0pe/vesuvius-worklog/tree/main/papers)*

[![CI](https://github.com/mh0pe/faster-herculex/actions/workflows/ci.yml/badge.svg)](https://github.com/mh0pe/faster-herculex/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Data: CC BY-NC 4.0](https://img.shields.io/badge/Data-CC%20BY--NC%204.0-lightgrey.svg)](DATA.md)
[![C11](https://img.shields.io/badge/C-gnu11-00599C.svg)](CONTRIBUTING.md)
[![OpenMP](https://img.shields.io/badge/Parallel-OpenMP-2E8B57.svg)](#what-changed)

> **Companion research preprints:**
> - **01** — [Sheet-switch frequency and surface size after cutting and rejoining](https://github.com/mh0pe/vesuvius-worklog/blob/main/papers/01-sheet-switch-frequency-and-surface-size-cut-and-rejoin.md) ([PDF](https://github.com/mh0pe/vesuvius-worklog/blob/main/papers/pdf/01-sheet-switch-frequency-and-surface-size-cut-and-rejoin.pdf) · [TeX](https://github.com/mh0pe/vesuvius-worklog/blob/main/papers/latex/01-sheet-switch-frequency-and-surface-size-cut-and-rejoin.tex))
> - **05** — [Correlated turn-number errors in repeated tracing](https://github.com/mh0pe/vesuvius-worklog/blob/main/papers/05-correlated-turn-number-errors-in-repeated-tracing.md) ([PDF](https://github.com/mh0pe/vesuvius-worklog/blob/main/papers/pdf/05-correlated-turn-number-errors-in-repeated-tracing.pdf) · [TeX](https://github.com/mh0pe/vesuvius-worklog/blob/main/papers/latex/05-correlated-turn-number-errors-in-repeated-tracing.tex))
> - **14** — [Non-uniqueness in exact turn assignments](https://github.com/mh0pe/vesuvius-worklog/blob/main/papers/14-non-uniqueness-in-exact-turn-assignments.md) ([PDF](https://github.com/mh0pe/vesuvius-worklog/blob/main/papers/pdf/14-non-uniqueness-in-exact-turn-assignments.pdf) · [TeX](https://github.com/mh0pe/vesuvius-worklog/blob/main/papers/latex/14-non-uniqueness-in-exact-turn-assignments.tex))
> - **22** — [Formal equivalence and exact acceleration in virtual unrolling](https://github.com/mh0pe/vesuvius-worklog/blob/main/papers/22-formal-equivalence-and-exact-acceleration-in-virtual-unrolling.md) ([PDF](https://github.com/mh0pe/vesuvius-worklog/blob/main/papers/pdf/22-formal-equivalence-and-exact-acceleration-in-virtual-unrolling.pdf) · [TeX](https://github.com/mh0pe/vesuvius-worklog/blob/main/papers/latex/22-formal-equivalence-and-exact-acceleration-in-virtual-unrolling.tex))
> - **00** — [Reassessment of 1,109 methods set aside](https://github.com/mh0pe/vesuvius-worklog/blob/main/papers/00-reassessment-of-methods-set-aside.md) ([PDF](https://github.com/mh0pe/vesuvius-worklog/blob/main/papers/pdf/00-reassessment-of-methods-set-aside.pdf) · [TeX](https://github.com/mh0pe/vesuvius-worklog/blob/main/papers/latex/00-reassessment-of-methods-set-aside.tex))

[HerculeX](https://github.com/adambetka2/HerculeX) by Adam Betka (MIT) follows papyrus sheets through X-ray micro-CT scans of Herculaneum scrolls. These patches make its CPU tracing step (`unroll-trace` in `--mode m7`) **1.7 to 2.3 times faster** on ordinary processors, and accelerate its standalone single-core turn-number solver **6.0 times** on AVX-512 Xeon CPUs — changing how the step computes, not what it finds. Across all 12 benchmark configurations (**10,883** emitted files checked by SHA-256), every file matched byte for byte.

This repository provides two behavior-equivalent patches against HerculeX commit `c1fe85f` (22 December 2026):

- [`faster-herculex.patch`](faster-herculex.patch) — the original commented patch used by [`check/check.sh`](check/check.sh) and [`bench/build.sh`](bench/build.sh).
- [`faster-herculex-upstream.patch`](faster-herculex-upstream.patch) — the upstream PR patch formatted strictly to HerculeX's `.clang-format` (`<= 100`-char lines, zero comments in added C/header code) with `.clang-tidy` findings resolved and `HX_TURNS_*` switches documented in `unroll/winding/README.md`.

```mermaid
flowchart LR
    A["Surface Prediction Slab (m7 OME-Zarr)"] --> B["Masked Half-Tensor & Auto-Vec Blur (unroll/trace.c)"]
    B --> C["Cell Binning & Stable OpenMP Merge Sort (unroll/psort.h)"]
    C --> D["Kept-Flow Turn Solver & Patch Tying (level_turns*.h)"]
    D --> E["Term-by-Term Proof (Fallback to HX_TURNS_OLD)"]
    E --> F["Byte-Identical surfels.bin & tifxyz Meshes"]
```

## Table of Contents

- [Results](#results)
- [Visual Parity](#visual-parity)
- [What changed](#what-changed)
- [Equivalence & Fuzz Verification](#equivalence--fuzz-verification)
- [Use it](#use-it)
- [Repeat the tests](#repeat-the-tests)
- [Docker](#docker)
- [Limits](#limits)
- [Contributing & Support](#contributing--support)
- [Credit, Data & License](#credit-data--license)
- [How it was made](#how-it-was-made)

## Results

![CPU speedup and stage breakdown across all 12 benchmark configurations and standalone turn solver](results/herculex-speedup.png)

*Rebuild deterministically from [`results/times.csv`](results/times.csv) and [`results/check.txt`](results/check.txt) via `python3 scripts/build_chart.py`.*

Each row runs the same input through baseline HerculeX `c1fe85f` and the patched build in alternating order, swapping run order each round. Times are means. "All files" compares every emitted file by SHA-256 (excluding only wall-clock `seconds` fields in `record.json`).

| Input | Step | Machine | Runs each | HerculeX, s | With the patch, s | Times faster | All files |
| --- | --- | --- | ---: | ---: | ---: | ---: | --- |
| PHerc. 1299, whole slab | traced | A | 3 | 366 | 191 | 1.9 | 2 the same |
| PHerc. 1299, whole slab | traced, every sheet written | A | 2 | 354 | 204 | 1.7 | 3,950 the same |
| PHerc. 332, whole slab | traced | B | 2 | 293 | 129 | 2.3 | 2 the same |
| PHerc. 332, next slab | traced | B | 1 | 305 | 143 | 2.1 | 2 the same |
| PHerc. 332, whole slab | traced, every sheet written | B | 1 | 301 | 154 | 2.0 | 1,202 the same |
| PHerc. 332, both slabs joined | joined into surfaces | B | 2 | 331 | 327 | 1.0 | 1,933 the same |
| PHerc. 1299, block | traced, every sheet written | A | 2 | 82 | 47 | 1.7 | 1,160 the same |
| PHerc. 332, block | traced, every sheet written | A | 2 | 105 | 56 | 1.9 | 722 the same |
| PHerc. 1203, block | traced, every sheet written | A | 2 | 100 | 54 | 1.8 | 1,904 the same |
| PHerc. 1299, block | traced | A | 2 | 74 | 41 | 1.8 | 2 the same |
| PHerc. 332, block | traced | A | 2 | 87 | 47 | 1.8 | 2 the same |
| PHerc. 1203, block | traced | A | 2 | 97 | 51 | 1.9 | 2 the same |

- **Total verified files:** **10,883** SHA-256 matched files across all 12 benchmark configurations (`46` interleaved runs in [`results/times.csv`](results/times.csv)).
- **The full job:** two neighboring slabs of PHerc. 332, traced and joined into finished surfaces, took `929 s` with HerculeX and `599 s` with the patch (`1.5×` faster). Joining takes as long as before; downloading is excluded.
- **"Traced"** matches HerculeX's default per-slab mode (`--skip-emit`: writes traced points and `record.json`, leaving surface emission to `unroll-stitch`). **"Every sheet written"** also emits each sheet as a `tifxyz` surface.
- **Peak memory:** down `0.2 GB` on blocks (`2.5` to `2.3 GB`); up by at most `0.3 GB` on whole slabs (`6.0` to `8.4 GB`).
- **Machine A:** 4 cores of a 2.1 GHz Intel Xeon with AVX-512, 15 GB RAM. **Machine B:** 4 cores / 8 threads of an AMD EPYC 7B12 without AVX-512, 50 GB RAM (Colab CPU). Both: Ubuntu 24.04, `gcc 13.3`.
- **Input dimensions:** each block is `512 × 1400 × 1400` voxels; each whole slab is `768` Z-slices cropped to the papyrus outline.
- **Standalone turn-number solver** ([`results/check.txt`](results/check.txt), 1 core, Machine A, `1299-z2304-3072`): **`43.503 s`** with HerculeX's solver, **`7.244 s`** with AVX-512 (**`6.0×`** faster), and **`9.785 s`** with plain scalar code (`HX_TURNS_PLAIN=1`, **`4.4×`** faster).

## Visual Parity

| | |
| --- | --- |
| ![PHerc. 332](pictures/PHerc0332.png) | ![PHerc. 1203](pictures/PHerc1203.png) |
| ![PHerc. 1299](pictures/PHerc1299.png) | Each color is a turn number (colors repeat after 64). Gray is the public sheet prediction. |

## What changed

1. **Sheet search (`unroll/trace.c`, `unroll/psort.h`).** Half-resolution structure-tensor eigendecompositions run only where papyrus can be (`s_crest >= s_min` inside the tile box), `blur_axis_job` separates interior spans for auto-vectorization, crest cells are binned before parallel per-run sorting, and large host sorts run on all cores via a stable OpenMP merge sort (`hx_psort`) that preserves tie ordering. This produces most of the end-to-end gain.
2. **Turn numbers (`unroll/winding/level_turns.h`, `unroll/winding/level_turns_engine.h`).** Every patch of papyrus receives an integer turn number around the scroll via steepest-descent minimum cuts. Baseline HerculeX recomputes all distances on every cut. The new solver ties provably inseparable patches, maintains one residual flow across cuts, updates only modified neighborhoods (with optional runtime-dispatched AVX-512 scans), proves optimality term by term at the end, and falls back to HerculeX's original solver if any check fails.

`unroll-stitch` and the WSM mesh step call the same `hx_level_minimize` entry point, so the turn-number solver reaches them too. Joining two PHerc. 332 slabs wrote the exact same `1,933` files either way.

## Equivalence & Fuzz Verification

Verified locally on Ubuntu 24.04 (`x86_64`, `gcc 13.3.0`, `clang-format 18.1.3`, `clang-tidy 18.1.3`, `ClangIR 20.0.0git` commit `71c88721df93`, `zword 0.2.6` commit `6c4807691b93`):

| Check | Target | Result |
| --- | --- | --- |
| `bash check/check.sh` (original patch) | `tests/level_turns_golden.c`, `small-1299`, `1299-z2304-3072`, `fuzz 21 10` | `golden test passed`; `small-1299` `cuts 97`, `lowest price 1528443` (`SAME` on `OLD`/`THREADS`/`PLAIN`); `1299-z2304-3072` `cuts 126`, `lowest price 20228206` (`SAME` on `OLD`/`THREADS`/`PLAIN`); `75` fuzz puzzles (`37` with `> 20` cuts), `0` different, `0` refused; `ALL SAME` |
| Formatted upstream PR tree (`check.sh` loop) | `tests/level_turns_golden.c`, `small-1299`, `1299-z2304-3072`, `fuzz 21 10` | `golden test passed`; both real puzzles `SAME` on `OLD`/`THREADS`/`PLAIN`; `93` fuzz puzzles (`45` with `> 20` cuts), `0` different, `0` refused; `ALL SAME` |
| HerculeX CPU golden tests (no extra libs) | `level_turns_golden`, `level_device_golden`, `trace_mutex_golden`, `trace_tiles_golden`, `parallel_blocks_golden.sh` | All `5/5` passed (`827` merges, `931` conflicts matched in `trace_mutex_golden`) |
| `ClangIR` (`-std=gnu11 -O3 -ffp-contract=off -fclangir`, no `-fopenmp`) | `unroll/psort.h` (formatted + macro-paren cleanup vs unformatted) | `0` `.cir` diff lines, `0` `.ll` diff lines; mutant (`< 0` → `<= 0` in `hx_lower`) rejected (`16` `.ll` diff lines) |
| `GCC -O2` & `-O3 -ffp-contract=off -fopenmp -fno-ident -g0` + `zword 0.2.6` | `unroll/psort.h` (formatted + macro-paren cleanup vs unformatted) | Identical `.so` SHA-256 (`b1ca63c82c54433f...`) at `-O2` and `-O3`; `0` `zword` diff on `test_lower_i32` & `test_psort_i32`; mutant rejected (SHA-256 changed, `zword` `mut_diff = 2` on `test_lower_i32`) |
| `ClangIR` + `GCC -O2/-O3` + `zword 0.2.6` | `level_solver.c` + `level_turns*.h` (pure comment-strip + `clang-format` vs unformatted) | `0` `.cir` diff, `0` `.ll` diff; identical `.so` SHA-256 (`8121b8aec44f6581...`) at `-O2` and `-O3`; `11/11` exported symbols `0` `zword` diff; mutant (`by == -1` → `by == -2`) rejected (`94` `.ll` diff lines, SHA-256 changed, `zword` rejected) |
| `clang-format` / `clang-tidy` | 7 touched C/header files vs `HerculeX/.clang-format` & `.clang-tidy` | `0` format diffs (`<= 100` chars, `0` comments in added code); `psort.h` `0` tidy errors; `level_turns_golden.c` & `level_turns_engine.h` tidy errors fixed (`AHEAD` parens, `by = FN(shift)(...)` extracted from `if`, `memcmp(...) != 0`) |

Notes on verification scope:

- Extracting `by = FN(shift)(s, down, step, 0)` from the `if (... || ...)` condition for `clang-tidy` `bugprone-assignment-in-if-condition` renumbers LLVM SSA blocks (`78` `.cir` / `92` `.ll` lines vs the pure-format IR) and shifts GCC section offsets, so the formatted upstream PR tree was additionally re-verified end-to-end with `golden`, both real puzzles, and `93` fuzz puzzles (`ALL SAME`).
- `ClangIR` ran without `-fopenmp` (GCC `omp.h` incompatibility); OpenMP paths were verified with `GCC -O2`/`-O3 -fopenmp` + `zword 0.2.6` + runtime tests.
- Building full `unroll-trace` and running `HerculeX` tests requiring `libcurl`, `blosc`, `json-c`, `libtiff-4`, `libjpeg`, `libzip`, `libzstd`, `libdeflate`, `nvcc`, or Apple Metal was not possible on this sandbox VM; `shellcheck`, `shfmt`, and `HerculeX`'s pinned `clang-format 23.1.5` / `clang-tidy 23.1.4` are also not preinstalled locally (checked with Ubuntu 24.04 `18.1.3` instead).

## Use it

```bash
git clone https://github.com/adambetka2/HerculeX && cd HerculeX
git checkout c1fe85f
git apply /path/to/faster-herculex-upstream.patch
bash unroll/build.sh
```

HerculeX's Colab route (`./run.sh unroll --mode m7 SCROLL SCAN colab SESSION`) traces on a CPU VM by default, so it gains immediately. Environment switches (documented in `unroll/winding/README.md` in the upstream patch):

- `HX_TURNS_OLD=1` — fall back to HerculeX's original turn solver
- `HX_TURNS_SHRINK=0` — disable patch tying (`2` rounds by default)
- `HX_TURNS_PLAIN=1` — disable AVX-512 neighbor scans
- `HX_TURNS_RELOOK=3` — fraction controlling distance recomputation cadence
- `HX_TURNS_THREADS=1` — threads per puzzle (`1` by default)
- `HX_TURNS_TIMES=1` — print per-stage solver timings to `stderr`

## Repeat the tests

**Turn-number solver alone** (~90 s; requires `git`, `gcc`, `xz`):

```bash
bash check/check.sh /tmp/check
```

**Tracing step** (requires HerculeX's native build libraries plus Python with NumPy, SciPy, and Pillow):

```bash
W=/tmp/work
bash bench/build.sh "$W"                                         # HerculeX twice: baseline and patched
python3 bench/fetch.py "$W" block PHerc0332                      # or PHerc1203, PHerc1299 (~1 GB each)
python3 bench/run.py "$W" PHerc0332-block-4000 --rounds 2        # slab mode (--skip-emit)
python3 bench/run.py "$W" PHerc0332-block-4000 --rounds 2 --mesh # also emit every sheet as tifxyz
```

**Whole slabs and stitching** (5–8 GB disk per slab, 16 GB RAM):

```bash
python3 bench/fetch.py "$W" slab PHerc0332
python3 bench/fetch.py "$W" slab PHerc0332 4032
python3 bench/run.py "$W" PHerc0332-slab-3456 PHerc0332-slab-4032
python3 bench/run.py "$W" --stitch PHerc0332-slab-3456 PHerc0332-slab-4032
```

**Benchmark figure** (requires `matplotlib` and `numpy`):

```bash
python3 scripts/build_chart.py
```

## Docker

```bash
docker build -t faster-herculex:ci .
docker run --rm faster-herculex:ci
```

## Limits

- **Tracing step only.** Downloading, stitching (`1.01×`), layout, and ink reading take the same time as before.
- **`--mode m7` on Linux CPUs only.** On NVIDIA GPUs HerculeX runs tracing on the card, and its default mode (`wsm`) requires CUDA.
- **Performance only.** This patch preserves HerculeX's exact answers and does not fix wrong turns.
- **Not tested:** macOS/Apple silicon (host sorts fall back to `qsort`), ARM CPUs, `> 8` threads, or CUDA/GPU test suites.
- **Compiler flags:** compiling with `-march=native` also requires `-ffp-contract=off`, or floating-point contraction can change output bytes.
- **Memory:** large parallel sorts allocate one temporary copy and fall back to libc `qsort` when memory is tight. Byte parity was verified against Ubuntu 24.04 glibc's tie ordering.
- **Cached slabs:** HerculeX hashes stage source digests, so previously traced slabs rerun after applying the patch.

## Contributing & Support

See [`CONTRIBUTING.md`](CONTRIBUTING.md) for local verification, formatting rules matching `adambetka2/HerculeX`, and data hygiene guidelines. Open issues or pull requests on GitHub.

## Credit, Data & License

HerculeX is Adam Betka's work, and most of the surrounding code is his. Code and patches here are released under the [MIT License](LICENSE). The author of HerculeX has not reviewed or endorsed this patch.

Scroll-derived puzzles, axis files, and figures stay under **CC BY-NC 4.0** — see [`DATA.md`](DATA.md) for full details and per-scan IDs. Mandatory citation (**EduceLab-Scrolls**):

> Stephen Parsons, C. Seth Parker, Christy Chapman, Mami Hayashida, and W. Brent Seales. 2023. *EduceLab-Scrolls: Verifiable Recovery of Text from Herculaneum Papyri Using X-ray CT.* arXiv:2304.02084. https://arxiv.org/abs/2304.02084

## How it was made

AI agents wrote the code, ran the tests, and reviewed each other's work under my direction. No outside expert has checked it.

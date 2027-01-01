# Contributing to `faster-herculex`

Contributions that improve CPU performance, proof coverage, benchmark reproducibility, or upstream `HerculeX` compatibility are welcome via GitHub Issues and Pull Requests.

## Prerequisites & Local Verification

The standalone turn-solver verifier needs `git`, `gcc`, and `xz`:

```bash
bash check/check.sh /tmp/faster-herculex-check
```

This checks out `adambetka2/HerculeX` at `c1fe85f`, applies [`faster-herculex.patch`](faster-herculex.patch), compiles `tests/level_turns_golden.c`, `check/solve.c`, and `check/fuzz.c`, and verifies exact byte-for-byte parity on both committed real puzzles (`small-1299`, `1299-z2304-3072`) plus randomized fuzz cases across `HX_TURNS_OLD=1`, `HX_TURNS_THREADS=1`, and `HX_TURNS_PLAIN=1`.

To rebuild the benchmark chart from [`results/times.csv`](results/times.csv) and [`results/check.txt`](results/check.txt):

```bash
python3 scripts/build_chart.py
```

## Formatting & Upstream `HerculeX` Rules

When preparing patches against `adambetka2/HerculeX`, match its repository conventions:

- Zero comments in added C/header code; line length `<= 100` characters.
- Format all touched C/header files with `clang-format --style=file -i` against `HerculeX/.clang-format`.
- Check modified files with `clang-tidy` against `HerculeX/.clang-tidy` (`WarningsAsErrors: "*"`).
- Keep `-ffp-contract=off` whenever compiling with `-march=native` so floating-point contraction cannot alter tie ordering or output bytes.
- Preserve SHA-256 byte-for-byte parity across every emitted file (`record.json` wall-clock fields excluded) before claiming equivalence.

## Docker Verification

```bash
docker build -t faster-herculex:ci .
docker run --rm faster-herculex:ci
```

## Data & Licensing Policy

- Code and patches are licensed under the MIT License ([`LICENSE`](LICENSE)).
- Derived scroll puzzles, figures, and axis files stay under **CC BY-NC 4.0** with mandatory **EduceLab-Scrolls** (`arXiv:2304.02084`) attribution — see [`DATA.md`](DATA.md).
- Never commit downloaded CT volumes, model weights, credentials, or restricted/unpublished papyrus specimen outputs.

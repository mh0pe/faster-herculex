#!/bin/bash
# check.sh WORKDIR: fetches HerculeX, applies the patch and compares the new turn number solver with HerculeX's own,
# byte for byte, on two real puzzles and on random ones, one core each. Needs git, gcc and xz. About a minute and a half.
set -eu
H=$(cd "$(dirname "$0")" && pwd); W=$(mkdir -p "$1" && cd "$1" && pwd); cd "$W"
[ -d hx ] || git clone -q https://github.com/adambetka2/HerculeX hx
[ -f tree/.patched ] || { rm -rf tree; git -C hx worktree prune; git -C hx worktree add -q --detach "$W/tree" c1fe85f; git -C tree apply "$H/../faster-herculex.patch"; touch tree/.patched; }
I="-Itree/unroll/winding -Itree/unroll/winding/threads_cuda -I$H"
gcc -std=gnu11 -O3 -w -fopenmp $I "$H/solve.c" -lm -o solve & gcc -std=gnu11 -O3 -w -fopenmp $I "$H/fuzz.c" -lm -o fuzz &
gcc -std=gnu11 -O2 -w -fopenmp $I tree/tests/level_turns_golden.c -lm -o golden & wait
bad=0; if ./golden; then echo "golden test passed"; else bad=1; fi
export OMP_NUM_THREADS=1
for n in small-1299 1299-z2304-3072; do
 xz -dkc "$H/puzzles/$n.puzzle.xz" > $n.puzzle; xz -dkc "$H/puzzles/$n.answer.xz" > $n.answer
 for s in HX_TURNS_OLD=1 HX_TURNS_THREADS=1 HX_TURNS_PLAIN=1; do
  rm -f out.x; r=$(env $s ./solve $n.puzzle out.x) && cmp -s out.x $n.answer && v=SAME || { v=DIFFERENT; bad=1; }
  echo "$n [$s] $r $v"; done; done
unset OMP_NUM_THREADS; ./fuzz 21 10 || bad=1
[ $bad = 0 ] && echo "ALL SAME" || { echo "SOMETHING DIFFERS"; exit 1; }

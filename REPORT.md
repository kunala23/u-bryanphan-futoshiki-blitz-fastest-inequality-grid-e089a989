# Report

- Slug: u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989
- Title: Futoshiki Blitz: Fastest Inequality Grid Solver
- Entry fee: $0 (entry_fee verified null via requirements API)
- Deadline: 2026-12-21T01:00:00Z (21 Dec 2026 08:00 WIB)
- Repo: https://github.com/kunala23/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989

## RULES summary

- Entrypoint `main.py` at repo root, run as `python3 -P -s main.py` (Python 3.13, stdlib only, no network).
- Each run reads one batch from `/input/<id>.in` (or `$MAKEFUN_INPUT_DIR`) and writes solved grids to `/output/<id>.out` (or `$MAKEFUN_OUTPUT_DIR`). Stdout is not read in grading.
- Input: T (1..32) puzzles; each `N K` (N 4..8), N rows of givens (0 = empty), K inequality lines `r1 c1 r2 c2` meaning cell1 < cell2. Unique solution per puzzle.
- Output: each solved grid, N lines of N space-separated numbers, in input order; compared number by number.
- Gate: pass every hidden test (10 files, ~8-32 puzzles each) within 1.9 s wall per test; among passers, least CPU time (net of null entry) wins. Repo at most 1 MiB, deterministic output.

## Entry description

Bitmask-domain constraint solver. Queue-driven propagation removes singleton values from row/column peers, trims inequality bounds through empty cells (smaller cell below the larger's max, larger above the smaller's min), and assigns hidden singles in each row/column. Search branches on the MRV cell, tie-broken by inequality degree, copying the small domain list per branch. Falls back to stdin/stdout when no input file exists (brief's sample check).

## Local test result

All 3 public examples match reference output exactly (diff clean): ex1-brief, ex2-edges, p1-practice (31 puzzles). Practice file ~0.05 s/run locally over 30 runs (Python 3.12, including interpreter start), well under the 1.9 s cap. Brief sample via stdin also matches expected grid.

Build-only: coordinator bundles and submits; nothing submitted, paid, claimed, or posted by this worker.

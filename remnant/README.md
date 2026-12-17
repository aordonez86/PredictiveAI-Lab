# REMNANT 3.0

REMNANT compares deterministic ordering policies for discrete textile strip
layouts. The benchmark uses 30 original synthetic instances, five policies
and an independent Python reconstruction check for every placed piece.

## Reproduce

Use C++20 and Python 3.12 from this directory.

    g++ -std=c++20 -O2 -Wall -Wextra -Wpedantic pack.cpp -o pack
    g++ -std=c++20 -O2 -Wall -Wextra -Wpedantic exact.cpp -o exact
    python -m unittest -v
    python benchmark.py
    python exact_benchmark.py
    python dashboard.py

Open `marker.html` locally. `results-v2.json` stores the seed, SHA-256 fixture
digest, case-level results and summary. CI regenerates the results and rejects
a diff, so a changed algorithm requires an explicit benchmark update.

## Result

On the frozen seed-86 benchmark, input order averaged 16.733 rows. The local
adjacent-swap policy averaged 14.567 and tied for the shortest observed layout
on 28 of 30 cases. Its mean gap above the area lower bound was 3.167 rows.
The lower bound ignores geometry and is not proof of optimality. Best ties are
comparisons among the five implemented policies only.

The exact C++ solver enumerates every legal discrete placement for 12 smaller
seed-4 instances and proves the minimum strip height within the declared grid
model. The local heuristic matched 10 of 12 exact results. Its mean certified
gap was 0.167 rows and its maximum gap was one row. The solver explored 3,343
nodes in total on the committed cases. These certificates do not extend to the
larger 30-case benchmark or to continuous industrial patterns.

The input format begins with strip width and piece count. Each piece supplies
height, a half-turn permission flag and a rectangular mask using `#` and `.`.
The current model uses square cells, zero clearance and at most a 180-degree
turn. It omits grain tolerance, continuous curves, seam allowance, matched
prints, defect zones and multiple fabric rolls. No commercial pattern files or
private production data are included.

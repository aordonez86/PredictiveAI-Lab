# REMNANT

Compare strip layouts for six synthetic textile pieces. Each occupied grid
cell represents a square of fabric. A reversible piece permits a half turn.
The scan tries the earliest row, original orientation first, then leftmost
position within each orientation. Run from this directory with C++17 and
Python 3.12 (standard library).

    g++ -std=c++17 -O2 -Wall -Wextra pack.cpp -o pack
    python demo.py

Open marker.html locally and edit the unit cost. Each letter identifies
one piece. The Python verifier checks the entire recovered mask of every
piece, orientation, identity and strip width. The synthetic sample uses
65 cells. Input order takes 11 rows (45 empty cells), descending height
takes 9 (25 empty). This heuristic has no optimality guarantee.

Edit sample.txt to try another layout. First line gives width (1–100)
and piece count (1–26). Each piece starts with row count (1–100) and
rotation flag (0 or 1), followed by equal-width rows of # and . with
at least one filled cell per row. Trim empty exterior columns. The model
assumes square cells, zero clearance and reusable half-turns only when
flagged. It omits continuous curves, seam allowances and defect zones.
All fixtures are original synthetic examples. No third-party pattern data.

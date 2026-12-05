import argparse
from pathlib import Path
from vector.engine import Index, ROOT

parser = argparse.ArgumentParser()
parser.add_argument('--corpus', type=Path, default=ROOT / 'data/cards.tsv')
parser.add_argument('--output', type=Path, default=ROOT / 'index.npz')
args = parser.parse_args()
Index.build(args.corpus).save(args.output, args.corpus)

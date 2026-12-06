"""Evaluate a user-supplied copy of the published FT06 benchmark."""
import argparse
import json
import tempfile
from pathlib import Path
from evaluate import run

parser = argparse.ArgumentParser()
parser.add_argument('binary')
parser.add_argument('source', type=Path)
args = parser.parse_args()
with tempfile.TemporaryDirectory() as directory:
    path = Path(directory) / 'ft06.txt'
    path.write_text('\n'.join(line for line in args.source.read_text().splitlines()
                              if not line.lstrip().startswith('#'))+'\n')
    result = {'source':'https://github.com/tamy0612/JSPLIB/blob/master/instances/ft06',
              'known_optimum':55}
    for method in ('ordered','shortest'):
        result[method] = run(args.binary,path,method)['makespan']
    result['genetic'] = [run(args.binary,path,'genetic',seed,200)['makespan'] for seed in range(10)]
    print(json.dumps(result,indent=2))

import subprocess
from pathlib import Path

sample = Path('sample.txt').read_text()
lines = iter(sample.splitlines())
width, count = map(int, next(lines).split())
pieces = {}
for i in range(count):
    height, turn = map(int, next(lines).split())
    mask = [next(lines) for _ in range(height)]
    pieces[chr(65+i)] = [mask, [row[::-1] for row in mask[::-1]]][:1+turn]

html = """<!doctype html><meta charset=utf-8><title>Remnant</title>
<style>body{background:#101416;color:#abf2d7;font:18px monospace;margin:5%}
pre{letter-spacing:.42em;line-height:1.08}input{font:inherit}</style>
<h1>REMNANT / Synthetic marker</h1>
<label>USD per cell <input id="rate" type="number" min="0" value="1" step=".01"></label>"""
for mode in ['Input order', 'Tallest first']:
    command = ['./pack'] + (['height'] if mode == 'Tallest first' else [])
    rows = subprocess.check_output(command, input=sample, text=True).splitlines()
    assert all(len(row) == width for row in rows)
    assert set(''.join(rows)) - {'.'} == set(pieces)
    for name, allowed in pieces.items():
        points = [(x,y) for y,row in enumerate(rows) for x,c in enumerate(row) if c == name]
        left = min(x for x,y in points)
        right = max(x for x,y in points)
        top = min(y for x,y in points)
        bottom = max(y for x,y in points)
        shape = [''.join('#' if c == name else '.' for c in row[left:right+1])
                 for row in rows[top:bottom+1]]
        assert shape in allowed
    waste = sum(row.count('.') for row in rows)
    metrics = f'{mode} · {len(rows)} rows · {waste} unused cells'
    print(metrics)
    html += f'<h2>{metrics}</h2><output data-waste="{waste}"></output><pre>'+'\n'.join(rows)+'</pre>'
Path('marker.html').write_text(html+"""<script>
const rate=document.querySelector('input');
rate.oninput=()=>document.querySelectorAll('output').forEach(o=>{
 o.textContent=rate.validity.valid?'Unused material USD '+(o.dataset.waste*rate.value).toFixed(2):'Check cost';
});
rate.oninput();
</script>""")

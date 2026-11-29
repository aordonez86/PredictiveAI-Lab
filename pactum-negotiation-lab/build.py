"""Generate a portable HTML application from recorded training results."""
from pathlib import Path
import json

ROOT=Path(__file__).resolve().parent

def build():
    result=json.loads((ROOT/"results.json").read_text())
    payload=json.dumps(result,separators=(",",":")).replace("<","\\u003c")
    template=(ROOT/"template.html").read_text()
    assert template.count("MODEL_JSON")==1
    (ROOT/"index.html").write_text(template.replace("MODEL_JSON",payload))

if __name__=="__main__":
    build()

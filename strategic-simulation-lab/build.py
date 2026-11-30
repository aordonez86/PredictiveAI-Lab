from engine import ROOT
import json
def build():
    template=(ROOT/"template.html").read_text()
    data=json.dumps(json.loads((ROOT/"results.json").read_text()),separators=(",",":")).replace("<","\\u003c")
    (ROOT/"index.html").write_text(template.replace("MODEL_JSON",data).replace("APP_JS",(ROOT/"ui.js").read_text()))
if __name__=="__main__":
    build()

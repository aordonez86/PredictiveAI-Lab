import json
from pathlib import Path
from sklearn.calibration import CalibratedClassifierCV
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score,precision_recall_fscore_support,accuracy_score
from sklearn.pipeline import make_pipeline
from custodia import messages,split,rules

def model(analyzer,ngram):
    base=make_pipeline(TfidfVectorizer(analyzer=analyzer,ngram_range=ngram,min_df=2,sublinear_tf=True),LogisticRegression(max_iter=1000,C=3,random_state=86,class_weight="balanced"))
    return CalibratedClassifierCV(base,method="sigmoid",cv=5)

def report(name,truth,probability):
    predicted=[int(p>=.5) for p in probability];precision,recall,f1,_=precision_recall_fscore_support(truth,predicted,average="binary",zero_division=0);confidence=[max(p,1-p) for p in probability];selected=[i for i,c in enumerate(confidence) if c>=.75]
    return {"model":name,"precision":round(precision,4),"recall":round(recall,4),"f1":round(f1,4),"pr_auc":round(average_precision_score(truth,probability),4),"abstention_coverage":round(len(selected)/len(truth),4),"selective_accuracy":round(accuracy_score([truth[i] for i in selected],[predicted[i] for i in selected]),4) if selected else None}

def main():
    train,test=split(messages());x_train=[r.text for r in train];y_train=[r.label for r in train];x_test=[r.text for r in test];y_test=[r.label for r in test];rows=[]
    rule_probability=[min(1,.18+.22*len(rules(text))) for text in x_test];rows.append(report("Transparent rules",y_test,rule_probability))
    for name,analyzer,ngram in (("Word TF-IDF","word",(1,2)),("Character TF-IDF","char_wb",(3,5))):
        fitted=model(analyzer,ngram).fit(x_train,y_train);rows.append(report(name,y_test,fitted.predict_proba(x_test)[:,1]))
    output={"schema":1,"synthetic_messages":1000,"train_messages":len(train),"test_messages":len(test),"held_out_families":sorted({r.family for r in test}),"threshold":.5,"abstention_confidence":.75,"results":rows};Path("results.json").write_text(json.dumps(output,indent=2)+"\n")
    lines=["Model | Precision | Recall | F1 | PR-AUC | Coverage | Selective accuracy","---|---:|---:|---:|---:|---:|---:"]+[f'{r["model"]} | {r["precision"]:.3f} | {r["recall"]:.3f} | {r["f1"]:.3f} | {r["pr_auc"]:.3f} | {r["abstention_coverage"]:.3f} | {r["selective_accuracy"] if r["selective_accuracy"] is not None else "NA"}' for r in rows];Path("results.md").write_text("\n".join(lines)+"\n")
    best=max(rows,key=lambda r:r["pr_auc"]);Path("index.html").write_text(f'''<!doctype html><meta charset="utf-8"><title>CUSTODIA</title><style>body{{background:#0b1012;color:#dce7e3;font:16px monospace;margin:5%;max-width:76rem}}table{{border-collapse:collapse;width:100%}}td,th{{padding:.65rem;text-align:left;border-bottom:1px solid #344}}strong{{color:#8ee7cd}}</style><h1>CUSTODIA / Synthetic fraud-message audit</h1><p>1,000 synthetic messages · three held-out scenario families · local evaluation</p><pre>{chr(10).join(lines)}</pre><p><strong>Highest test PR-AUC {best["pr_auc"]:.3f}</strong> · This prototype provides caution signals and official verification steps. It does not determine whether a real message is criminal.</p>''');print("\n".join(lines))
if __name__=="__main__":main()

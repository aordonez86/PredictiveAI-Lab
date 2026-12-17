import argparse
from custodia import messages,split,redact,rules
from evaluate import model
parser=argparse.ArgumentParser();parser.add_argument("message");args=parser.parse_args();train,_=split(messages());classifier=model("char_wb",(3,5)).fit([r.text for r in train],[r.label for r in train]);clean=redact(args.message);probability=float(classifier.predict_proba([clean])[0,1]);confidence=max(probability,1-probability)
print({"redacted":clean,"signals":rules(clean),"caution_probability":round(probability,3),"decision":"review official channel" if confidence<.75 else ("caution" if probability>=.5 else "lower caution"),"limitation":"synthetic research model"})

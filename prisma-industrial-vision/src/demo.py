"""Generate original synthetic inspection examples for the offline dashboard."""
import base64
import io
import json
from pathlib import Path
import numpy as np
from PIL import Image
from prisma import SIZE, features, confusion, dice

ROOT=Path(__file__).resolve().parents[1]


def encoded(array,format="PNG"):
    out=io.BytesIO()
    Image.fromarray(array).save(out,format=format,quality=75)
    return "data:image/"+format.lower()+";base64,"+base64.b64encode(out.getvalue()).decode()


def fixture(seed,defect):
    rng=np.random.default_rng(seed)
    y,x=np.mgrid[:SIZE,:SIZE]
    cloth=.48+.035*np.sin(x*2)+.035*np.sin(y*2)+rng.normal(0,.025,(SIZE,SIZE))
    seam=(np.abs(y-55)<2)&(x%11<6)
    cloth[seam]=.82
    mask=np.zeros((SIZE,SIZE),dtype=bool)
    if defect:
        mask=(abs(y-61)<4)&(x>45)&(x<75)
        cloth[mask]=.22
    rgb=np.repeat(np.clip(cloth,0,1)[...,None],3,axis=2)
    return rgb,mask


def main():
    rows=[]
    for i,defect in enumerate((False,True)):
        rgb,mask=fixture(i+41,defect)
        score=features(rgb)[:,:,1]
        predicted=score>=.07
        img=(rgb*255).astype(np.uint8)
        overlay=img.copy()
        overlay[predicted]=(0.45*overlay[predicted]+.55*np.array([245,115,75])).astype(np.uint8)
        rows.append({"label":"Synthetic defect" if defect else "Synthetic normal",
                     "image":encoded(img,"JPEG"),"overlay":encoded(overlay,"JPEG"),"mask":encoded(mask.astype(np.uint8)*255),
                     "pixel_dice":dice(confusion(mask,predicted))})
    (ROOT/"public/demo.json").write_text(json.dumps({"synthetic":True,"threshold":.07,"examples":rows})+"\n")


if __name__=="__main__":main()

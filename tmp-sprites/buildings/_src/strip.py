import sys
from PIL import Image
import os
D=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), '')
names=sys.argv[2:]; out=sys.argv[1]
ims=[Image.open(D+n+'.png') for n in names]
import json
mf=json.load(open(D+'manifest.json'))
ws=[mf[n]['w'] for n in names]; H=max(mf[n]['h'] for n in names)
o=Image.new('RGBA',(sum(ws)+4*len(ws),H),(200,220,200,255))
x=0
for n,im,w in zip(names,ims,ws):
    o.alpha_composite(im.crop((0,0,w,mf[n]['h'])),(x,H-mf[n]['h'])); x+=w+4
sc=int(sys.argv[0:1] and 2)
o.resize((o.width*2,o.height*2),Image.NEAREST).save(out)

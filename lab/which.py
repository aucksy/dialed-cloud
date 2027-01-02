"""Reads the pictures of lab/editor.py: which field changed after a finger on each one?   python lab/which.py <folder with the pictures>"""
import glob,re,os,sys,math
import xml.etree.ElementTree as ET
import numpy as np
from PIL import Image
sys.path.insert(0,'forge'); import areas
F=dict(l.strip().split(' | ') for l in open('lab/edit.txt'))
for f,d in F.items():
    fac=glob.glob(f'{sys.argv[1]}/**/{f}-2edit1.png',recursive=True)
    if not fac: continue
    fac=os.path.dirname(fac[0]); S=list(ET.parse(f'{d}/app/src/main/res/raw/watchface.xml').getroot().iter('ComplicationSlot')); ids=[s.get('slotId') for s in S]
    x=open(f'{fac}/{f}-2edit1.xml',encoding='utf8').read(); B=[]
    for k in re.findall(r'<node[^>]*>',x):
        t=re.findall(r'(?:text|content-desc)="([^"]+)"',k); b=[int(v) for v in re.search(r'bounds="\[(-?\d+),(-?\d+)\]\[(-?\d+),(-?\d+)\]"',k).groups()]
        if t and b!=[0,0,454,454]: B.append((t[0],[round(v*480/454) for v in b]))
    print('==',f,'xml order',ids)
    M={}
    for s in S:
        m=areas.mask(s); ys,xs=np.where(m); b=next(c for c in s if c.tag.startswith('Bounding')); M[s.get('slotId')]=m; print('  ',s.get('slotId'),b.tag[8:],'ideal',[int(xs.min()),int(ys.min()),int(xs.max())+1,int(ys.max())+1])
    print('   seen',B)
    last=np.asarray(Image.open(f'{fac}/{f}-2edit1.png').convert('RGB').resize((480,480)),int)
    for i in ids:
        p=f'{fac}/{f}-4set{i}.png'
        if not os.path.exists(p): print('   finger',i,'NO PICTURE'); continue
        now=np.asarray(Image.open(p).convert('RGB').resize((480,480)),int); df=np.abs(now-last).max(2)>60; last=now; c={k:int((df&m).sum()) for k,m in M.items()}; w=max(c,key=c.get)
        print('   finger',i,'ok' if w==i and c[i]>25 else f'WRONG, changed {w}',{k:v for k,v in c.items() if v>25})

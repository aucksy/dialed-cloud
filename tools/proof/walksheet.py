# walksheet.py <folder> <out prefix>: the watch and the name of each face, 60 on a sheet
import glob,sys
from PIL import Image
f=sorted(glob.glob(sys.argv[1]+'/**/w_*.png',recursive=True))
S=196;H=230;N=12
for p in range(0,len(f),60):
    part=f[p:p+60];sh=Image.new('RGB',(N*S,((len(part)+N-1)//N)*H),(60,0,0))
    for i,x in enumerate(part):
        im=Image.open(x).convert('RGB');w,h=im.size
        a=im.crop((int(w*.06),int(h*.135),int(w*.94),int(h*.535))).resize((S-4,S-6),Image.LANCZOS)
        b=im.crop((int(w*.1),int(h*.635),int(w*.9),int(h*.715))).resize((S-4,32),Image.LANCZOS)
        sh.paste(a,(i%N*S,i//N*H));sh.paste(b,(i%N*S,i//N*H+S-4))
    sh.save(f'{sys.argv[2]}-{p//60+1}.png')

import cv2,numpy as np,sys
c=cv2.VideoCapture(sys.argv[1]);F=[]
while 1:
    ok,a=c.read()
    if not ok:break
    F.append(cv2.resize(a,(108,192),interpolation=cv2.INTER_AREA).astype(np.float32))
d=lambda i,j:round(float(np.abs(F[i]-F[j]).mean()),2)
print('step on each arrival/beat',{i:d(i-1,i) for i in (15,30,45,60,120,180,225,270,300,330,360,375,390)},'seam',d(479,0),'before',d(478,479),d(477,478))
L=np.array([((f/255)**2.2)@np.float32([.0722,.7152,.2126]) for f in F])
B=np.array([[l[y:y+96,x:x+54].mean() for y in (0,48,96) for x in (0,27,54)] for l in L]); print('light range of the whole picture',L.mean((1,2)).min().round(2),L.mean((1,2)).max().round(2))
def turns(v,th=.1):
    T=[];e=v[0];lo=hi=v[0];dr=0
    for i,x in enumerate(v):
        if dr>=0: hi=max(hi,x)
        if dr<=0: lo=min(lo,x)
        if dr>=0 and hi-x>=th and min(hi,x)<.8: T.append(i);dr=-1;lo=x
        elif dr<=0 and x-lo>=th and min(lo,x)<.8: T.append(i);dr=1;hi=x
    return T
for name,b in zip(('top l','top m','top r','mid l','mid m','mid r','low l','low m','low r'),B.T):
    T=turns(np.r_[b,b[:30]]);print(name,'most light swings in one second',max(sum(t<=u<t+30 for u in T) for t in T) if T else 0,'at',T)

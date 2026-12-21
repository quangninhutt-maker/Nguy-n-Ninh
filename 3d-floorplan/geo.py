import numpy as np, json
from scipy import ndimage as ndi
wall=np.load('wall.npy');filled=np.load('filled.npy')
S=2.33;OX,OY=180,1000;C=6
H,W=wall.shape
def rects(mask):
    h,w=mask.shape[0]//C,mask.shape[1]//C
    m=mask[:h*C,:w*C].reshape(h,C,w,C).mean(axis=(1,3))>0.5
    out=[];act={}
    for y in range(h+1):
        row=m[y] if y<h else np.zeros(w,bool)
        runs=[];x=0
        while x<w:
            if row[x]:
                x0=x
                while x<w and row[x]:x+=1
                runs.append((x0,x))
            else:x+=1
        new={}
        for run in runs:
            if run in act: new[run]=act.pop(run)
            else: new[run]=y
        for run,y0 in act.items(): out.append((run[0],y0,run[1],y))
        act=new
    return [[(a*C+OX)/S,(b*C+OY)/S,(c*C+OX)/S,(d*C+OY)/S] for a,b,c,d in out]
fl=filled&~wall
json.dump({'walls':rects(wall),'floor':rects(filled)},open('geo.json','w'))
d=json.load(open('geo.json'));print(len(d['walls']),len(d['floor']))
xs=[r[0] for r in d['walls']]+[r[2] for r in d['walls']];ys=[r[1] for r in d['walls']]+[r[3] for r in d['walls']]
print(min(xs),max(xs),min(ys),max(ys))

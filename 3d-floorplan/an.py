from PIL import Image
import numpy as np
from scipy import ndimage as ndi
im=np.array(Image.open('plan.png').convert('RGB')).astype(int)
r,g,b=im[...,0],im[...,1],im[...,2]
wall=(abs(r-g)<14)&(abs(g-b)<14)&(r<110)
floor=(g>r+14)&(g<150)&(r<130)
solid=ndi.binary_closing(wall|floor,iterations=3)
filled=ndi.binary_fill_holes(solid)
white=filled&~wall&~floor&(r>150)
white=ndi.binary_opening(white,iterations=2)
lab,n=ndi.label(white)
S=2.33
print(n, filled.sum())
for i,sl in enumerate(ndi.find_objects(lab),1):
    area=(lab[sl]==i).sum()
    if area<1500: continue
    y0,y1=sl[0].start,sl[0].stop;x0,x1=sl[1].start,sl[1].stop
    print(i,'x',round((x0+180)/S),round((x1+180)/S),'y',round((y0+1000)/S),round((y1+1000)/S),'area',area)
np.save('wall.npy',wall);np.save('filled.npy',filled);np.save('lab.npy',lab)

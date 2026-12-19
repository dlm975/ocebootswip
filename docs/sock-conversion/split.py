import numpy as np, json, sys
from PIL import Image
P1=np.array([float(sys.argv[1]),float(sys.argv[2])]); P2=np.array([float(sys.argv[3]),float(sys.argv[4])])
A=np.asarray(Image.open('a_cut.png')).astype(float)
H,W=A.shape[:2]; yy,xx=np.mgrid[0:H,0:W]
side=(P2[0]-P1[0])*(yy-P1[1])-(P2[1]-P1[1])*(xx-P1[0])
collar=(side<0)&(xx>P1[0]-40)
al=A.copy(); al[...,3]=np.where(collar,0,A[...,3]); co=A.copy(); co[...,3]=np.where(collar,A[...,3],0)
g=json.load(open('geom.json'))
for arr,name,key in [(al,'a_lower.png','a_lower'),(co,'collar.png','collar')]:
    im=Image.fromarray(arr.astype('uint8')); bb=im.getbbox(); im.crop(bb).save(name); g[key]=bb
g['P1']=P1.tolist(); g['P2']=P2.tolist()
json.dump(g,open('geom.json','w')); print(g['a_lower'],g['collar'])
prev=Image.fromarray(al.astype('uint8')).copy()
c=co.copy(); c[...,0]=255; c[...,1]*=0.5; c[...,2]*=0.5
prev.alpha_composite(Image.fromarray(c.astype('uint8')))
bg=Image.new('RGBA',prev.size,(40,90,160,255)); bg.alpha_composite(prev); bg.convert('RGB').crop((500,300,1700,1300)).resize((600,500)).save('split_prev.png')

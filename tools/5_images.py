"""Lune et panorama tirés des décors, portraits et vignettes de pouvoirs. python3 5_images.py REYN PACK CUT public/assets"""
import sys,os,glob,numpy as np,cv2
from PIL import Image
from rembg import new_session,remove
rey,pack,cut,out=sys.argv[1:5]; s=new_session('isnet-general-use')
v=Image.open(rey+'/Decors/Ville.webp').convert('RGB'); c=v.crop((735,5,1135,275)); a=np.array(c).astype(float); lum=a.max(2)/255; sat=(a.max(2)-a.min(2))/np.maximum(a.max(2),1)
m=np.array(remove(c.resize((1200,810)),session=s,only_mask=True).resize(c.size))/255.; blue=np.clip((a[...,2]-a[...,0])/60,0,1); al=np.maximum(m,np.clip((1-blue)*1.2-.3,0,1)*(lum>.0)); al[:4]=al[-4:]=0; al[:,:4]=al[:,-4:]=0
yy,xx=np.mgrid[:270,:400]; d=np.hypot((xx-190)/185,(yy-125)/125); al*=np.clip((1.08-d)*6,0,1); Image.fromarray(np.dstack([a,al*255]).astype('uint8')).resize((800,540),3).save(out+'/decor/lune.webp',quality=88)
z=np.array(Image.open(rey+'/Decors/Zone.webp').convert('RGB')); p=z[0:262,225:995].copy(); p=cv2.resize(p,(1540,524),interpolation=cv2.INTER_CUBIC); Image.fromarray(np.hstack([p,p[:,::-1]])).resize((2048,348),3).save(out+'/decor/montagnes.webp',quality=84)
os.makedirs(out+'/img',exist_ok=True)
for f in glob.glob(cut+'/*_Face.png'):
    n=os.path.basename(f)[:-9]; im=Image.open(f); r=np.array(im); r[...,3]=np.where(r[...,3]>110,255,r[...,3]); im=Image.fromarray(r); im.resize((683,1024),3).save(f'{out}/img/{n}.webp',quality=84)
    ys=np.nonzero(r[...,3]>110)[0]; y0=ys.min(); cx=512; hd=np.nonzero(r[y0+40:y0+110,:,3]>110)[1].mean(); im.crop((int(hd-190),max(0,y0-15),int(hd+190),max(0,y0-15)+380)).resize((256,256),3).save(f'{out}/img/{n}_p.webp',quality=86)
for f in glob.glob(pack+'/Cap*/*/*.png'): n=f.split('/')[-2]; Image.open(f).convert('RGB').resize((640,427),3).save(f'{out}/img/{n}_{os.path.basename(f)[:-4]}.webp',quality=78)
for n in('Ville','Zone'): Image.open(f'{rey}/Decors/{n}.webp').convert('RGB').resize((1280,720),3).save(f'{out}/img/carte_{n.lower()}.webp',quality=80)
for f in glob.glob(rey+'/Skins/*.png'):
    im=Image.open(f); im.thumbnail((420,200)); im.save(f'{out}/img/{os.path.basename(f)[:-4]}.webp',quality=82)

"""Détoure les vues des personnages. python3 1_detourage.py PACK SORTIE"""
import sys,os,cv2,numpy as np
from rembg import new_session,remove
from PIL import Image
pack,out=sys.argv[1:3]; s=new_session('isnet-general-use')
for n in 'Lumen Nacre Iris Sirocco Sonar Rivet Prisme Mue Sourdine Trame'.split():
    for v in ('Face','Dos','Vers-gauche','Vers-droite'):
        im=Image.open(f'{pack}/Skin/{n}/{v}.png').convert('RGB')
        m=np.array(remove(im,session=s,only_mask=True))
        k,l,st,_=cv2.connectedComponentsWithStats((m>110).astype('uint8'))
        keep=np.isin(l,[i for i in range(1,k) if st[i,4]>1500]); m=np.where(keep|(m<=110),m,0)
        a=np.dstack([np.array(im),m]).astype('uint8'); Image.fromarray(a).save(f'{out}/{n}_{v}.png')

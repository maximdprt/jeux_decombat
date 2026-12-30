"""Recale les 4 vues d'un héros dans un repère métrique : 10 px = 1 cm, x de -65 à 65, y de 0 à 185 cm."""
import cv2,numpy as np,sys,json
CUT='/home/claude/work/cut'; PX=10; W=1300; Hh=1850
HIP={'Lumen':50,'Nacre':50,'Iris':49.5,'Sirocco':50,'Sonar':49.5,'Rivet':49.5,'Prisme':49.5,'Mue':50,'Sourdine':50,'Trame':50.5}
MAT={}
def views(n,zc={}):
    out={}; MAT[n]={}
    for v in('Face','Dos','Vers-gauche','Vers-droite'):
        q=cv2.imread(f'{CUT}/{n}_{v}.png',-1); m=(q[...,3]>110).astype('uint8')
        k,l,st,_=cv2.connectedComponentsWithStats(m); 
        for i in range(1,k):
            if st[i,4]<400: m[l==i]=0
        ys,xs=np.nonzero(m); y0,y1=ys.min(),ys.max(); s=1800/(y1-y0)
        if v=='Face': c=HIP[n]/100*q.shape[1]
        elif v=='Dos':
            # axe : tete alignee sur la face (miroir)
            r=ys<y0+.075*(y1-y0); hx=(xs[r].min()+xs[r].max())/2; c=hx+out['hx']/s
        else:
            r=ys>y1-.035*(y1-y0); c=(xs[r].min()+xs[r].max())/2; c+= (-1 if v=='Vers-gauche' else 1)*zc.get('pied',.045)*-1000/s
        M=np.float32([[s,0,W/2-c*s],[0,s,Hh-y1*s]])
        MAT[n][v]=M.copy()
        im=cv2.warpAffine(np.dstack([q[...,:3],m*255]),M,(W,Hh),flags=cv2.INTER_CUBIC)
        im[...,3]=np.where(im[...,3]>127,255,0)
        if v=='Face': r=ys<y0+.075*(y1-y0); out['hx']=((xs[r].min()+xs[r].max())/2-c)*s
        out[v]=im
    return out
if __name__=='__main__':
    n=sys.argv[1]; o=views(n)
    for v in('Face','Dos','Vers-gauche','Vers-droite'):
        cv2.imwrite(f'ref/{n}_{v}.png',o[v])
    def grid(im,name,sgn):
        a=im[...,3:]/255.; g=(im[...,:3]*a+110*(1-a)).astype('uint8')
        for c in range(-60,61,10): x=W//2+c*PX; cv2.line(g,(x,0),(x,Hh),(0,220,0) if c else (0,0,255),1); cv2.putText(g,str(c*sgn),(x+2,Hh-4),0,.6,(0,255,255),2)
        for c in range(0,185,10): y=Hh-c*PX; cv2.line(g,(0,y),(W,y),(0,220,0),1); cv2.putText(g,str(c),(2,y-3),0,.6,(0,255,255),2)
        cv2.imwrite(name,g)
    grid(o['Face'],f'/tmp/v/g_face.png',1); grid(o['Vers-gauche'],f'/tmp/v/g_gauche.png',-1); grid(o['Dos'],'/tmp/v/g_dos.png',-1); grid(o['Vers-droite'],'/tmp/v/g_droite.png',1)

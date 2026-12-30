import onnxruntime as ort,numpy as np,cv2,sys,glob
import scipy.ndimage as nd
f=[x for x in glob.glob('/tmp/da/*.onnx')][0];s=ort.InferenceSession(f);I=s.get_inputs()[0];print(I.name,I.shape,I.type)
def sr(im,t=128,m=12):
    x=im[...,::-1].astype(np.float32)/255;H,W=x.shape[:2];o=np.zeros((H*4,W*4,3),np.float32);st=t-2*m;P=np.pad(x,((m,t),(m,t),(0,0)),'reflect')
    for y in range(0,H,st):
        for z in range(0,W,st):
            r=s.run(None,{I.name:P[y:y+t,z:z+t].transpose(2,0,1)[None]})[0][0].transpose(1,2,0)[m*4:(t-m)*4,m*4:(t-m)*4];h=min(st*4,H*4-y*4);w=min(st*4,W*4-z*4);o[y*4:y*4+h,z*4:z*4+w]=r[:h,:w]
    return (np.clip(o,0,1)*255).astype(np.uint8)[...,::-1]
se=ort.InferenceSession('/home/claude/modeles/isnet.onnx')
def masque(im):
    h,w=im.shape[:2];S=max(h,w);c=np.full((S,S,3),im[4,4],np.uint8);y0,x0=(S-h)//2,(S-w)//2;c[y0:y0+h,x0:x0+w]=im;x=cv2.resize(c,(1024,1024),interpolation=cv2.INTER_AREA)[...,::-1].astype(np.float32)/255-.5;o=se.run(None,{se.get_inputs()[0].name:x.transpose(2,0,1)[None]})[0][0,0];o=(o-o.min())/(o.max()-o.min());return cv2.resize(o,(S,S))[y0:y0+h,x0:x0+w]
for n in sys.argv[1:]:
    b=sr(cv2.imread(f'{n}_0.png'));m=masque(b);f=b.astype(int);ombre=(f[...,0]-f[...,2]>28)&(f[...,0]>140)&(np.arange(b.shape[0])[:,None]>.93*b.shape[0]);m[ombre]=0;l,k=nd.label(m>.5);g=l==(1+np.argmax(nd.sum(m>.5,l,range(1,k+1))));m=np.where(nd.binary_dilation(g,iterations=3),m,0);cv2.imwrite(f'{n}.png',b);cv2.imwrite(f'{n}_m.png',(m*255).astype(np.uint8));v=b*m[...,None]+np.array([90,200,90])*(1-m[...,None]);cv2.imwrite(f'{n}_v.jpg',v);print(n,b.shape)

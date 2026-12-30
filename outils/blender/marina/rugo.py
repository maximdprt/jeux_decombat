import cv2,numpy as np,sys
n=sys.argv[1];o=cv2.resize(cv2.imread(f'/tmp/{n}_c.png'),(1024,1024),interpolation=cv2.INTER_AREA).astype(np.float32);g=o@np.array([.114,.587,.299],np.float32);hh=np.clip((g-cv2.GaussianBlur(g,(0,0),7))/70,-1,1)*.5+.5
r=np.full_like(g,.72);cv2.imwrite(f'/tmp/{n}_r.png',(np.dstack([np.zeros_like(r),r,hh])*255).astype(np.uint8))

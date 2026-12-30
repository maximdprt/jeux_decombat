import numpy as np,cv2
a=np.load('/tmp/lm.npy');m=(a.sum(2)>0)
# débruitage léger qui respecte les bords d'ombre, puis bords étirés
b=a.copy();g=np.log1p(a*4);g=cv2.bilateralFilter(g.astype(np.float32),7,.10,2.2);b=np.expm1(g)/4
import scipy.ndimage as nd
i=nd.distance_transform_edt(~m,return_distances=False,return_indices=True);b=b[i[0],i[1]]
print('p50',np.percentile(b[m],50),'p99',np.percentile(b[m],99),'max',b.max())
c=np.clip(b/4,0,1);c=np.where(c<=.0031308,c*12.92,1.055*np.maximum(c,1e-7)**(1/2.4)-.055);cv2.imwrite('/home/claude/jeux_decombat/public/arene/lumiere.webp',(c[...,::-1]*255).round().astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,92])

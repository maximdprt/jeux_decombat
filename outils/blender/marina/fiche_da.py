import json,sys,numpy as np
B={'bassin':None,'ventre':'bassin','buste':'ventre','tete':'buste','brasD':'buste','avantbrasD':'brasD','mainD':'avantbrasD','brasG':'buste','avantbrasG':'brasG','mainG':'avantbrasG','cuisseD':'bassin','tibiaD':'cuisseD','piedD':'tibiaD','cuisseG':'bassin','tibiaG':'cuisseG','piedG':'tibiaG'}
exec(open('/tmp/fiches8.py').read())
for n in sys.argv[1:]:
    f=FI[n];t=json.load(open(f'/home/claude/jeux_decombat/outils/fiches/{n}.json'))['taille_m'];o=dict(zip(B,f['os']));H=np.load(f'/tmp/{n}_da_uv.npz')['p'][:,1].max().item()
    json.dump(dict(taille_m=t,os={k:[B[k],*o[k],0] for k in B},bout=f['bout'],da=f['da'],peint=f.get('peint',[]),rigide=f.get('rigide',[]),miroir=f.get('miroir',[]),epaule=f.get('epaule',0),**({'derriere':f['derriere']} if 'derriere' in f else {})),open(f'/home/claude/jeux_decombat/outils/fiches/{n}_da.json','w'));json.dump(dict(mx=320,ex=H/1000,cx=0,y1=1000,ey=H/1000,yb=0),open(f'/tmp/{n}_da_cal.json','w'))

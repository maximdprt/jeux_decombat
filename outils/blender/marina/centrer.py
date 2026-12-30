import numpy as np,json,sys
n=sys.argv[1];d=dict(np.load(f'/tmp/{n}_uv.npz'));c=json.load(open(f'/tmp/{n}_cal.json'));O=json.load(open(f'/home/claude/jeux_decombat/outils/fiches/{n}.json'))['os'];x=(O['bassin'][1]-c['mx'])*c['ex']+c['cx'];d['p']=d['p']-np.array([x,0,0]);c['cx']-=x;np.savez(f'/tmp/{n}_uv.npz',**d);json.dump(c,open(f'/tmp/{n}_cal.json','w'));print('décalage',x)

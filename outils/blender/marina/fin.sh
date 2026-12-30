# relief + squelette + export
echo 1000 > /proc/self/oom_score_adj; cd /tmp; for n in "$@"; do cp ${n}_da_uv.npz ${n}_da_uv_brut.npz; python3 relief.py ${n}_da | tail -2; python3 centrer.py ${n}_da; /tmp/bpy/v/bin/python squelette_da.py ${n}_da 2>&1 | grep -E "sans poids|Error"; python3 export_perso_da.py ${n}_da; python3 pose.py ${n}_da; cp v.png v_$n.png; done

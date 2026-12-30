# habille, accroche, exporte et montre un personnage
echo 1000 > /proc/self/oom_score_adj; cd /tmp; for n in "$@"; do [ -f ${n}_da_uv_brut.npz ] && cp ${n}_da_uv_brut.npz ${n}_da_uv.npz; python3 fiche_da.py $n && python3 habiller3.py ${n}_da $n | grep -E "recouv|couvert" && python3 rugo.py ${n}_da && nice /tmp/bpy/v/bin/python voirt.py ${n}_da 2>&1 | grep -i "error"; python3 -c "
from PIL import Image
o=Image.new('RGB',(1680,750))
for i in range(4):o.paste(Image.open(f'/tmp/vr/{i}.png').convert('RGB').resize((420,750)),(420*i,0))
o.save('/tmp/h_$n.jpg',quality=92)"; done

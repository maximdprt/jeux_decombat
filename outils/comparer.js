await p.evaluate(async()=>{const j=__jeu;document.querySelector("#info").style.visibility="hidden";j.pref.perso='iris';j.jouer('duel');j.etat.mode='cible';await j.changerAdv('rivet');window.vu=(x,y,z,l,r,bx,bz,bl)=>{j.capa.invis=false;j.capa.tInv=9;j.capa.cdInv=99;const U=.0254;j.moi.replacer(new j.T.Vector3(x*U,y*U+.01,z*U));j.etat.lacet=l;j.etat.regard=r;const f=()=>{j.bot.j.p.set(bx*U,0,bz*U);j.bot.j.v.set(0,0,0);j.bot.lacet=bl;j.bot.regard=0;j.bot.vie=100};for(let i=0;i<50;i++){f();j.image(1/60,false)}j.capa.invis=false;j.capa.cdInv=99;f();av(1)};for(let i=0;i<60;i++)j.image(1/60,false)});
const F=async(n,f)=>{await p.evaluate(f);await photo(n)};
await F('1_decouvert','vu(200,0,-150,.05,.03,150,-420,Math.PI+.15)');
await F('2_arcade','vu(440,0,-650,2.0,.03,150,-520,5.2)');
await F('3_capacite','(()=>{const j=__jeu;vu(150,0,-470,-.02,.06,35,-640,-2.4);j.capa.tact=0;j.tactique();for(let i=0;i<44;i++)j.image(1/60,false);av(1)})()');
await F('4_couloir','vu(-800,0,560,-.75,.03,-420,150,2.2)');
await F('5_plateforme','vu(-20,96,100,2.6,-.02,-180,420,.4)');

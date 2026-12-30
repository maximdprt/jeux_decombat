import * as T from 'three';
export const SOLEIL = new T.Vector3(-.52, .74, .42).normalize();
export function ciel() {
  const m = new T.ShaderMaterial({ side: T.BackSide, depthWrite: false, fog: false, toneMapped: true, uniforms: { sol: { value: SOLEIL } }, vertexShader: 'varying vec3 d;void main(){d=normalize(position);gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
    fragmentShader: `varying vec3 d;uniform vec3 sol;
float h(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
float fb(vec2 p){float a=.5,s=0.;for(int i=0;i<6;i++){s+=a*n(p);p=mat2(1.6,1.2,-1.2,1.6)*p;a*=.5;}return s;}
void main(){vec3 v=normalize(d);float y=max(v.y,0.);vec2 p=v.xz/(y+.16)*1.15;float w=fb(p*.6+3.);float a=fb(p+w*1.4),b=fb(p+w*1.4+sol.xz*.22);
 float relief=clamp((a-b)*2.6+.5,0.,1.);float dens=smoothstep(.22,.78,a);
 vec3 c=mix(vec3(.66,.71,.77),vec3(.22,.25,.30),dens);c=mix(c,vec3(1.02,.98,.92),relief*.42*(1.-dens*.4));
 float s=max(dot(v,sol),0.);c+=vec3(1.,.90,.74)*(pow(s,6.)*.28+pow(s,48.)*.8);
 c=mix(vec3(.74,.77,.79),c,smoothstep(.0,.20,v.y));if(v.y<0.)c=mix(vec3(.60,.62,.63),vec3(.13,.13,.13),smoothstep(0.,-.12,v.y));
 gl_FragColor=vec4(c*1.05,1.);
 #include <tonemapping_fragment>
 #include <colorspace_fragment>
}` });
  const o = new T.Mesh(new T.SphereGeometry(300, 48, 24), m); o.frustumCulled = false; return o;
}
export function ambiance(r) { const s = new T.Scene(), c = ciel(); c.scale.setScalar(.1); c.material.toneMapped = false; s.add(c); const p = new T.PMREMGenerator(r), t = p.fromScene(s, 0, .1, 100).texture; p.dispose(); return t; }

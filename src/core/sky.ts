import * as THREE from 'three'; import {U,clamp,lerp,smooth,v3} from './globals';
export const SKY_GLSL=`
uniform vec3 uZenith,uHorizon,uSunCol,uGlow,uCloudCol,uCloudShade,uMoonDir; uniform float uNight,uCloud,uTime;
float h21(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h21(i),h21(i+vec2(1,0)),f.x),mix(h21(i+vec2(0,1)),h21(i+vec2(1,1)),f.x),f.y);}
float fbm(vec2 p,int o){float a=.5,s=0.;for(int i=0;i<7;i++){if(i>=o)break;s+=a*vn(p);p=mat2(1.6,1.2,-1.2,1.6)*p;a*=.5;}return s;}
vec3 skyBase(vec3 d,vec3 sd){ float y=max(d.y,0.); float t=1.-exp(-y*4.2); vec3 c=mix(uHorizon,uZenith,t); float s=max(dot(d,sd),0.); float low=exp(-y*5.);
 c+=uGlow*(pow(s,3.)*.35*low+pow(s,16.)*.45+pow(s,90.)*.8); return c; }
vec3 skyColor(vec3 d,vec3 sd,int oct,bool disc){ vec3 c=skyBase(d,sd); float s=max(dot(d,sd),0.);
 if(disc){ c+=uSunCol*smoothstep(.99955,.99985,s)*30.*(1.-uNight); c+=uSunCol*pow(s,900.)*1.6*(1.-uNight);
  vec3 g=floor(d*220.); vec3 q=fract(d*220.)-.5; float r=fract(sin(dot(g,vec3(12.9898,78.233,37.719)))*43758.5453); float st=step(.9945,r)*smoothstep(.30,.0,length(q))*(.35+.65*fract(r*7919.))*(.75+.25*sin(uTime*2.+r*900.)); c+=vec3(.8,.88,1.)*st*uNight*1.5*smoothstep(.02,.25,d.y);
  float m=dot(d,uMoonDir); float md=smoothstep(.99965,.99975,m); vec3 mp=normalize(d-uMoonDir*m); c+=vec3(1.,.97,.9)*md*(1.5+.5*vn(d.xy*160.))*uNight*1.7; }
 { float m=max(dot(d,uMoonDir),0.); c+=vec3(.42,.52,.72)*(pow(m,220.)*.30+pow(m,24.)*.06)*uNight; }
 if(d.y>.015){ vec2 p=d.xz/(d.y+.16)*1.15+vec2(uTime*.0035,uTime*.0012); float n=fbm(p*1.1,oct); float b=fbm(p*2.7+7.3,oct-1); float cov=mix(.70,.40,uCloud); float dn=smoothstep(cov,cov+.30,n*.72+b*.32); 
  float lit=clamp((fbm(p*1.1+sd.xz*.16,oct-1)-n)*-2.6+.55,0.,1.); vec3 cc=mix(uCloudShade,uCloudCol,lit)+uGlow*pow(s,6.)*(.55+.6*lit)*(1.-dn*.5); c=mix(c,cc,dn*smoothstep(.015,.16,d.y)*.88); 
  float ci=smoothstep(.52,.9,fbm(vec2(p.x*.55+p.y*.2,p.y*2.6)+3.,oct-1)); c=mix(c,uCloudCol,ci*.28*smoothstep(.06,.35,d.y)); }
 return c; }`;
const C=(h:string)=>new THREE.Color(h);
/** hour, zenith, horizon, sun light, glow, cloud lit, cloud shade, fog, sunI, envI, exposure, fogDensity, cloud, lamp */
type K={h:number,z:THREE.Color,o:THREE.Color,s:THREE.Color,g:THREE.Color,c:THREE.Color,cs:THREE.Color,f:THREE.Color,fs:THREE.Color,si:number,ei:number,ex:number,fd:number,lamp:number,night:number};
const k=(h:number,z:string,o:string,s:string,g:string,c:string,cs:string,f:string,fs:string,si:number,ei:number,ex:number,fd:number,lamp:number,night:number):K=>({h,z:C(z),o:C(o),s:C(s),g:C(g),c:C(c),cs:C(cs),f:C(f),fs:C(fs),si,ei,ex,fd,lamp,night});
const KEYS:K[]=[
 k(0,   '#07112c','#1a2c52','#9db4e8','#000000','#2a3858','#0c1428','#101d38','#1c2a48',.75,.42,1.55,.00050,1,1),
 k(4.6, '#0a1530','#2a3557','#9db4e8','#1a1020','#46506f','#161d35','#26304e','#3c3a55',.55,.48,1.5,.00065,1,.9),
 k(5.6, '#27406f','#e59a7c','#ff9a62','#ff7a3a','#f4a98e','#5b5676','#a88a96','#f0a27a',.7,.62,1.3,.00100,.85,.28),
 k(6.4, '#3f6ea6','#ffc38a','#ffb070','#ff9a4a','#ffd9b0','#8f86a0','#d8b098','#ffca90',2.6,.72,1.08,.00100,.35,.0),
 k(7.6, '#3a7cc0','#f3d7ae','#ffd9a8','#ffc070','#fff1d8','#a8aec2','#d3cdbf','#ffe2b0',3.9,.80,.98,.00065,.05,0),
 k(10,  '#2468b8','#bcdcf0','#fff1dc','#e8d8b0','#ffffff','#b4c2d4','#bdd6e6','#efe6cf',4.6,.85,.92,.00036,0,0),
 k(14.5,'#2a6cb8','#cfe0e6','#ffeccc','#f0d8a0','#fffaf0','#b8c2ce','#c6d6dc','#f6e4c0',4.5,.85,.92,.00038,0,0),
 k(16.8,'#3a78ba','#f6d9a4','#ffd090','#ffc065','#fff0cf','#b0a8b0','#dfcda8','#ffdc98',4.4,.80,.96,.00058,.04,0),
 k(17.9,'#40659c','#ffb468','#ffa050','#ff8f3a','#ffcf98','#8a7590','#e0a878','#ffb868',3.5,.70,1.04,.00090,.40,0),
 k(18.6,'#33507f','#f39a63','#ff9a5c','#f06a30','#f5a883','#5a5674','#a5808a','#f39a68',1.15,.66,1.16,.00090,.85,.12),
 k(19.3,'#16284f','#80607a','#a8b4e0','#5a2838','#6a5878','#222848','#484468','#7a5068',.45,.52,1.45,.00075,1,.65),
 k(20.4,'#0a1636','#213862','#9db4e8','#080818','#34436a','#0e1730','#17264a','#22335a',.72,.44,1.55,.00055,1,1),
 k(24,  '#07112c','#1a2c52','#9db4e8','#000000','#2a3858','#0c1428','#101d38','#1c2a48',.75,.42,1.55,.00050,1,1)];
export class Sky{
  mesh:THREE.Mesh; sun=new THREE.DirectionalLight(0xffffff,3); hemi=new THREE.HemisphereLight(0xffffff,0x887755,0); hour=16.5; exposure=1; envI=1; lightDir=v3(); shadowR=150; focus=v3();
  private pm:THREE.PMREMGenerator; private envScene=new THREE.Scene(); private rt?:THREE.WebGLRenderTarget; private lastEnv=-99; private envMesh:THREE.Mesh;
  constructor(public scene:THREE.Scene, public r:THREE.WebGLRenderer, shadow:number){
    const vs=`varying vec3 vD; void main(){ vD=position; vec4 p=projectionMatrix*mat4(mat3(modelViewMatrix))*vec4(position,1.); gl_Position=p.xyww; }`;
    const mk=(oct:number,disc:boolean)=>new THREE.ShaderMaterial({uniforms:U as any,vertexShader:vs,fragmentShader:`uniform vec3 uSunDir; varying vec3 vD; ${SKY_GLSL}\nvoid main(){ vec3 d=normalize(vD); vec3 c=skyColor(vec3(d.x,abs(d.y),d.z),uSunDir,${oct},${disc}); ${disc?'':'if(d.y<0.) c=mix(c,uHorizon*vec3(.62,.56,.48),smoothstep(0.,-.12,d.y));'} gl_FragColor=vec4(c,1.); }`,side:THREE.BackSide,depthWrite:false,depthTest:true,fog:false,toneMapped:false});
    this.mesh=new THREE.Mesh(new THREE.SphereGeometry(1,48,24),mk(6,true)); this.mesh.frustumCulled=false; this.mesh.renderOrder=-1; scene.add(this.mesh);
    this.envMesh=new THREE.Mesh(new THREE.SphereGeometry(10,32,16),new THREE.ShaderMaterial({uniforms:U as any,vertexShader:`varying vec3 vD; void main(){vD=position; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,fragmentShader:(this.mesh.material as THREE.ShaderMaterial).fragmentShader.replace(',6,true)',',4,false)').replace(/gl_FragColor=.*$/m,'if(d.y<0.) c=mix(c,uHorizon*vec3(.62,.56,.48),smoothstep(0.,-.12,d.y)); gl_FragColor=vec4(c,1.); }'),side:THREE.BackSide})); this.envScene.add(this.envMesh);
    this.pm=new THREE.PMREMGenerator(r); const s=this.sun; s.castShadow=true; s.shadow.mapSize.set(shadow,shadow); s.shadow.bias=-.0002; s.shadow.normalBias=.05; s.shadow.radius=2.2; scene.add(s,s.target,this.hemi); scene.fog=new THREE.FogExp2(0xffffff,.001);
  }
  setHour(h:number){ this.hour=((h%24)+24)%24; }
  update(cam:THREE.Camera,force=false){
    const h=this.hour; let i=0; while(i<KEYS.length-2&&KEYS[i+1].h<=h) i++; const a=KEYS[i],b=KEYS[i+1],t=smooth(0,1,(h-a.h)/(b.h-a.h)); const L=(x:keyof K)=>lerp(a[x] as number,b[x] as number,t), M=(u:{value:THREE.Color},x:keyof K)=>u.value.lerpColors(a[x] as THREE.Color,b[x] as THREE.Color,t);
    M(U.uZenith,'z');M(U.uHorizon,'o');M(U.uSunCol,'s');M(U.uGlow,'g');M(U.uCloudCol,'c');M(U.uCloudShade,'cs');M(U.uFogCol,'f');M(U.uFogSun,'fs'); U.uFogDen.value=L('fd'); U.uNight.value=L('night'); U.uLamp.value=L('lamp');
    const ang=(h-6)/12.4*Math.PI; const sd=U.uSunDir.value.set(Math.cos(ang),Math.sin(ang)*.86+.02,.50).normalize(); const night=h<5.35||h>18.95; const ma=((h+24-18.5)%24)/11.5*Math.PI*.8+.5; U.uMoonDir.value.set(Math.cos(ma)*.7,Math.sin(ma)*.62+.12,.55).normalize();
    this.lightDir.copy(night?U.uMoonDir.value:sd); if(!night&&this.lightDir.y<.05) this.lightDir.setY(.05).normalize();
    const s=this.sun; s.color.lerpColors(a.s,b.s,t); let si=L('si'); if(h>5.1&&h<5.6) si*=Math.abs(h-5.35)/.25; if(h>18.7&&h<19.2) si*=Math.abs(h-18.95)/.25; s.intensity=si; this.exposure=L('ex'); { const nt=L('night'); this.hemi.intensity=.62*(1-nt)*Math.min(1,.55+L('si')*.12)+.10*nt; this.hemi.color.set('#ffeeda'); this.hemi.groundColor.set('#e6b27e'); } this.envI=L('ei');
    // shadow frustum follows the focus, snapped to texels
    const R=this.shadowR,c=s.shadow.camera; if(c.right!==R){c.left=-R;c.right=R;c.top=R;c.bottom=-R;c.near=1;c.far=1400;c.updateProjectionMatrix();} const tx=2*R/s.shadow.mapSize.x*4; const f=this.focus; const fx=Math.round(f.x/tx)*tx,fz=Math.round(f.z/tx)*tx; s.target.position.set(fx,8,fz); s.position.copy(s.target.position).addScaledVector(this.lightDir,600); s.shadow.normalBias=R>300?.25:.06;
    this.scene.environmentIntensity=this.envI;
    if(force||Math.abs(this.lastEnv-h)>.04){ this.lastEnv=h; const o=this.rt; this.rt=this.pm.fromScene(this.envScene,.01,.1,100); this.scene.environment=this.rt.texture; o?.dispose(); }
  }
}

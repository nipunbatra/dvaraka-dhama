import * as THREE from 'three'; import {U,FOG_FN} from './globals';
const base=import.meta.env.BASE_URL; const loader=new THREE.ImageLoader(); const cache=new Map<string,THREE.Texture>(); export const pending:Promise<any>[]=[]; export const texStats={asked:0,done:0};
let maxAniso=8; export const setAniso=(n:number)=>{maxAniso=n};
export function tex(name:string,srgb=false,wrap:THREE.Wrapping=THREE.RepeatWrapping,flip=true){ const k=name; if(cache.has(k)) return cache.get(k)!; let ok:any; texStats.asked++; pending.push(new Promise(r=>ok=r)); const done=()=>{ texStats.done++; ok(); }; const t=new THREE.Texture<HTMLImageElement>(); const go=(n:number)=>{ loader.load(`${base}textures/${name}.webp`,im=>{ t.image=im; t.needsUpdate=true; done(); },undefined,()=>{ if(n<5) setTimeout(()=>go(n+1),400*2**n+Math.random()*300); else{ console.warn('texture missing',name); done(); } }); }; go(0); t.wrapS=t.wrapT=wrap; t.anisotropy=maxAniso; if(srgb) t.colorSpace=THREE.SRGBColorSpace; t.flipY=flip; cache.set(k,t); return t; }
/** adds baked AO, lamp-glow bounce, height fog, construction reveal and per-instance tint to a standard material */
export function enhance(m:THREE.MeshStandardMaterial,o:{ao?:boolean,tint?:number,wind?:boolean,emit?:number,limb?:boolean,flame?:boolean,trans?:number,extraV?:string,extraF?:string,uniforms?:any,key?:string}={}){
  m.onBeforeCompile=(s)=>{ Object.assign(s.uniforms,{uFogCol:U.uFogCol,uFogSun:U.uFogSun,uSunDir:U.uSunDir,uFogDen:U.uFogDen,uFogH:U.uFogH,uLamp:U.uLamp,uTime:U.uTime,uWind:U.uWind,uBuild:U.uBuild,uSunCol:U.uSunCol,uNight:U.uNight,uSink:U.uSink,uGolden:U.uGolden},o.uniforms||{});
    s.vertexShader=s.vertexShader.replace('#include <common>',`#include <common>
      ${o.ao!==false?'attribute vec4 aoBake; varying float vBAO;':''} varying vec3 vWP; varying float vTn; uniform float uTime,uWind,uSink; ${o.extraV||''}`)
     .replace('#include <begin_vertex>',`#include <begin_vertex>
      ${o.ao!==false?'vBAO=aoBake.r;':''}
      #ifdef USE_INSTANCING
       vec3 ip=instanceMatrix[3].xyz; vTn=fract(sin(dot(ip.xz,vec2(12.9898,78.233)))*43758.5453);
      #else
       vec3 ip=modelMatrix[3].xyz; vTn=.5;
      #endif
      ${o.wind?`{ float w=aoBake.g; float ph=aoBake.b*6.283+ip.x*.11+ip.z*.13; float g=.5+.5*sin(uTime*.55+ip.x*.021+ip.z*.017); transformed+=vec3(sin(uTime*1.15+ph)*.10+g*.16,sin(uTime*1.9+ph*1.7)*.045,cos(uTime*.95+ph*1.3)*.09)*w*uWind*(.5+g); transformed+=normal*sin(uTime*4.2+ph*5.+position.x*3.)*.012*w*uWind; }`:''}
      ${o.flame?`{ float k=fract(sin(dot(ip.xz+position.xz*3.,vec2(41.3,17.7)))*4375.5); transformed.xz+=vec2(sin(uTime*7.+k*40.),cos(uTime*6.1+k*31.))*.018*smoothstep(0.,.3,uv.y); }`:''}`)
     .replace('#include <project_vertex>',`#include <project_vertex>
      vec4 wp_=vec4(transformed,1.);
      #ifdef USE_INSTANCING
       wp_=instanceMatrix*wp_;
      #endif
      vWP=(modelMatrix*wp_).xyz;
      if(uSink>0.){ // the city goes under the sea; the Lord's residence is spared (SB 11.31.23)
       #ifdef USE_INSTANCING
        vec2 o_=ip.xz;
       #else
        vec2 o_=vWP.xz;
       #endif
        vec2 q_=max(abs(o_-vec2(0.,-588.))-vec2(56.,38.),0.); vWP.y-=uSink*smoothstep(4.,34.,length(q_)); mvPosition=viewMatrix*vec4(vWP,1.); gl_Position=projectionMatrix*mvPosition; }`);
    s.fragmentShader=s.fragmentShader.replace('#include <common>',`#include <common>
      ${o.ao!==false?'varying float vBAO;':''} varying vec3 vWP; varying float vTn; uniform float uLamp,uTime,uBuild,uNight,uGolden; uniform vec3 uSunCol; ${m.fog?'':'uniform vec3 uSunDir;'} ${o.extraF||''}
      float bh_(vec3 p){ return uBuild*1.0-14.-length(p.xz-vec2(0.,-300.))*.10; }`)
     .replace('#include <clipping_planes_fragment>',`#include <clipping_planes_fragment>
      if(uBuild>=0.){ float n=sin(vWP.x*.9)*sin(vWP.z*.9)*.6+sin(vWP.y*2.+vWP.x*.3)*.3; if(vWP.y>bh_(vWP)+8.+n) discard; }`)
     .replace('#include <color_fragment>',`#include <color_fragment>
      ${o.tint?`{ float a=vTn; vec3 tt=a<.34?vec3(1.,.985,.95):(a<.6?vec3(1.03,.95,.86):(a<.8?vec3(.96,.97,1.):vec3(1.02,.92,.90))); diffuseColor.rgb*=mix(vec3(1.),tt*(.93+.14*fract(a*7.3)),${o.tint.toFixed(2)}); }`:''}`)
     .replace('#include <aomap_fragment>',`#include <aomap_fragment>
      ${o.ao!==false&&!o.wind&&!o.limb?`{ float a=vBAO; reflectedLight.indirectDiffuse*=a*(.35+.65*a)*1.12; reflectedLight.indirectSpecular*=mix(.22,1.,smoothstep(.05,.85,a)); reflectedLight.directDiffuse*=mix(.55,1.,smoothstep(0.,.55,a));
        vec3 warm=vec3(1.,.62,.27); reflectedLight.indirectDiffuse+=diffuseColor.rgb*warm*(uLamp*.30+.10)*(1.-a)*(1.-a)*1.5; }`:''}
      ${o.wind?`{ float a=vBAO; reflectedLight.indirectDiffuse*=mix(.35,1.,a); reflectedLight.directDiffuse*=mix(.5,1.,a); reflectedLight.indirectSpecular*=a; vec3 V_=normalize(cameraPosition-vWP); float tr=pow(max(dot(-V_,uSunDir),0.),3.); reflectedLight.directDiffuse+=diffuseColor.rgb*vec3(1.,.95,.45)*uSunCol*tr*a*.55*(1.-uNight); }`:''}`)
     .replace('#include <emissivemap_fragment>',`#include <emissivemap_fragment>
      ${o.emit?`totalEmissiveRadiance*=${o.emit.toFixed(2)}*(uLamp*(.22+1.05*fract(vTn*13.7+floor(vWP.x*.31+vWP.z*.27)*.37+floor(vWP.y*.25)*.61))+.0);`:''}
      ${o.flame?`totalEmissiveRadiance*=.55+uLamp*1.0+.18*sin(uTime*11.+vTn*60.+vWP.x);`:''}
      if(uGolden>0.){ float g=smoothstep(95.,30.,length(vWP.xz-vec2(0.,-588.))); totalEmissiveRadiance+=diffuseColor.rgb*vec3(1.,.74,.38)*uGolden*g*(.55+.3*smoothstep(8.,60.,vWP.y)); }
      if(uBuild>=0.){ float e=bh_(vWP)+8.-vWP.y; totalEmissiveRadiance+=vec3(1.,.66,.25)*5.*exp(-max(e,0.)*1.1)+vec3(1.,.7,.3)*.25*exp(-max(e,0.)*.12); }`);
  };
  m.customProgramCacheKey=()=>JSON.stringify([o.ao,o.tint,o.wind,o.emit,o.limb,o.flame,o.key,!!m.fog]); return m;
}
const S=THREE.MeshStandardMaterial;
type P=ConstructorParameters<typeof S>[0];
function trio(n:string,p:P,nrm=true,s=1){ return {map:tex(n+'_color',true),...(nrm?{normalMap:tex(n+'_normal'),normalScale:new THREE.Vector2(s,s)}:{}),roughnessMap:tex(n+'_orm'),metalnessMap:tex(n+'_orm'),roughness:1,metalness:0,...p} as P; }
const defs:Record<string,()=>THREE.Material>={};
const def=(n:string,f:()=>THREE.Material)=>{defs[n]=f};
const stoneCols:Record<string,[string,number,number]>={stone:['#f0cf9c',.92,1],marble:['#fff6ea',.62,.5],rose:['#eeb29a',.9,1],green:['#8fb39a',.62,.9],silver:['#dfe3e8',.42,1],coral:['#d85a45',.5,1],sapphire:['#3658a8',.4,1]};
for(const [n,[c,r,t]] of Object.entries(stoneCols)){ const me=n==='silver'?.95:0;
  if(!['coral','sapphire','marble'].includes(n)) def(n,()=>enhance(new S(trio('ashlar',{color:c,roughness:r*1.15,metalness:me,metalnessMap:null})),{tint:n==='silver'?0:t}));
  def(n+'_trim',()=>enhance(new S({map:tex('trim_color',true),normalMap:tex('trim_normal'),normalScale:new THREE.Vector2(1.5,1.5),roughnessMap:tex('trim_orm'),color:c,roughness:r*1.1,metalness:me}),{tint:n==='silver'?0:t})); }
def('marble',()=>enhance(new S({map:tex('marble_color',true),roughnessMap:tex('marble_orm'),color:'#fff4e4',roughness:1.5,metalness:0}),{tint:.5}));
const GOLD='#f3b752';
def('gold',()=>enhance(new S(trio('gold',{color:GOLD,metalness:1,roughness:.92},true,1.1))));
def('gold_plain',()=>enhance(new S({color:'#efb04a',metalness:1,roughness:.27,roughnessMap:null})));
def('gold_trim',()=>enhance(new S({map:tex('trim_color',true),normalMap:tex('trim_normal'),normalScale:new THREE.Vector2(1.6,1.6),roughnessMap:tex('trim_orm'),color:'#f6bd5c',roughness:.55,metalness:1})));
def('silver_plain',()=>enhance(new S({color:'#e6e9ee',metalness:1,roughness:.25})));
def('coral',()=>enhance(new S(trio('coral',{color:'#ffffff',metalness:1,roughness:1.1}))));
def('sapphire',()=>enhance(new S(trio('sapphire',{color:'#ffffff',metalness:1,roughness:1.3}))));
def('emerald',()=>enhance(new S(trio('emerald',{color:'#ffffff',metalness:1,roughness:1.0,envMapIntensity:1.15},false))));
def('paving',()=>enhance(new S(trio('paving',{color:'#ecd9b8',roughness:1.1,metalness:0,metalnessMap:null}))));
def('ceiling',()=>enhance(new S(trio('ceiling',{metalness:1,roughness:1,emissive:'#ffb060',emissiveMap:tex('ceiling_color',true),emissiveIntensity:.10}))));
def('jewelroof',()=>enhance(new S(trio('jewelroof',{metalness:1,roughness:1})),{tint:.4}));
def('jali',()=>{const m=enhance(new S({map:tex('jali_color',true),normalMap:tex('jali_normal'),color:'#fff3df',roughness:.6,alphaTest:.5,side:THREE.DoubleSide})); return m;});
def('crystal',()=>enhance(new THREE.MeshPhysicalMaterial({color:'#a9cfe6',metalness:.15,roughness:.06,envMapIntensity:1.9,clearcoat:1,clearcoatRoughness:.03,iridescence:.55,iridescenceIOR:1.35,emissive:'#ff9c3c',emissiveIntensity:1.0}),{emit:.62}));
def('glow_crystal',()=>enhance(new S({color:'#cfe6f2',roughness:.1,metalness:.1,emissive:'#ffdfae',emissiveIntensity:.42,side:THREE.DoubleSide})));
def('glow_jali',()=>enhance(new S({color:'#3a2a18',roughness:.8,emissive:'#ffdca8',emissiveIntensity:1.6})));
def('door',()=>enhance(new S(trio('door',{metalness:1,roughness:1}))));
const cl:Record<string,string>={crimson:'#a81c2c',saffron:'#f08a1c',green:'#17714f',blue:'#23479c',white:'#fbf4e6',gold:'#e2a93c'};
for(const [n,c] of Object.entries(cl)) def('cloth_'+n,()=>enhance(new S({map:tex('brocade_color',true),color:c,roughness:.72,side:THREE.DoubleSide,metalness:.0})));
const pl:Record<string,[string,number,number]>={ivory:['#f7ecd4',.35,0],pearl:['#fff6ee',.18,.1],hair_white:['#fffdf6',.8,0],ash:['#5b514a',1,0],clay:['#b5643a',.8,0],wood_dark:['#5a3219',.55,0],wood_gourd:['#9a5a26',.4,0],petal_pink:['#f28fb0',.55,0],petal_garland:['#fff0e0',.6,0],leaf_plain:['#4b8a35',.6,0],coconut:['#8a6a3a',.9,0],spice_yellow:['#e8a81a',.95,0],spice_red:['#b8321c',.95,0],spice_green:['#6f8a2c',.95,0]};
for(const [n,[c,r,me]] of Object.entries(pl)) def(n,()=>enhance(new S({color:c,roughness:r,metalness:me,side:/petal|leaf/.test(n)?THREE.DoubleSide:THREE.FrontSide})));
def('flame',()=>enhance(new S({color:'#201005',emissive:'#ff9a33',emissiveIntensity:7,roughness:1}),{flame:true}));
def('water_still',()=>enhance(new S({color:'#2a6f78',roughness:.04,metalness:.2,normalMap:tex('water_normal'),normalScale:new THREE.Vector2(.25,.25),envMapIntensity:1.5})));
def('foliage',()=>{ const m=enhance(new S({map:tex('foliage_color',true,THREE.ClampToEdgeWrapping,false),normalMap:tex('foliage_normal',false,THREE.ClampToEdgeWrapping,false),normalScale:new THREE.Vector2(.5,-.5),alphaTest:.42,side:THREE.DoubleSide,roughness:.7,envMapIntensity:.85}),{wind:true}); const ob=m.onBeforeCompile;
  // crown normals are bent outward on purpose: never flip them for back faces, and fade sky glints on the far side of a crown
  m.onBeforeCompile=(s,r)=>{ ob.call(m,s,r); s.fragmentShader=s.fragmentShader.replace('#include <normal_fragment_begin>',THREE.ShaderChunk.normal_fragment_begin.replace(/float faceDirection = [^;]*;/,'float faceDirection = 1.0;')).replace('#include <lights_physical_fragment>',`#include <lights_physical_fragment>
    { float k=.35*smoothstep(0.,.35,dot(normal,normalize(vViewPosition))); material.specularColor*=k; material.specularF90*=k; }`); }; return m; });
def('bark',()=>enhance(new S({map:tex('bark_color',true,THREE.RepeatWrapping,false),normalMap:tex('bark_normal',false,THREE.RepeatWrapping,false),roughness:.95,normalScale:new THREE.Vector2(1.2,-1.2)}),{key:'bark'}));
const inst=new Map<string,THREE.Material>();
export function material(n:string){ n=n.replace(/\.\d+$/,''); if(!inst.has(n)){ if(!defs[n]) if(!/^creature/.test(n)) console.warn('no material',n); const m=(defs[n]||(()=>enhance(new S({color:'#d8c8a8',roughness:.8}))))(); m.name=n; inst.set(n,m);} return inst.get(n)!; }

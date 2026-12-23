import * as THREE from 'three';
/** uniforms shared by every material in the scene */
export const U = {
  uTime:{value:0}, uSunDir:{value:new THREE.Vector3(0,1,0)}, uMoonDir:{value:new THREE.Vector3(0,1,0)},
  uFogCol:{value:new THREE.Color()}, uFogSun:{value:new THREE.Color()}, uFogDen:{value:0.0006}, uFogH:{value:0.012},
  uZenith:{value:new THREE.Color()}, uHorizon:{value:new THREE.Color()}, uSunCol:{value:new THREE.Color()}, uGlow:{value:new THREE.Color()}, uNight:{value:0}, uCloud:{value:.5}, uCloudCol:{value:new THREE.Color()}, uCloudShade:{value:new THREE.Color()},
  uLamp:{value:0}, uWind:{value:1}, uBuild:{value:-1}, uSea:{value:0}, uSink:{value:0}, uGolden:{value:0}, uBoat:{value:new THREE.Vector4(0,0,0,1)}, uBoatOn:{value:0},
};
export const V3=THREE.Vector3; export const v3=(x=0,y=0,z=0)=>new THREE.Vector3(x,y,z);
export const clamp=(x:number,a=0,b=1)=>Math.min(b,Math.max(a,x)); export const lerp=(a:number,b:number,t:number)=>a+(b-a)*t;
export const smooth=(a:number,b:number,x:number)=>{const t=clamp((x-a)/(b-a));return t*t*(3-2*t)};
export function rng(seed:number){return ()=>{seed|=0;seed=seed+0x6D2B79F5|0;let t=Math.imul(seed^seed>>>15,1|seed);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}}
export type Quality='low'|'medium'|'high'|'ultra';
export const Q={level:'high' as Quality, lod:1, shadow:4096, reflect:.5, grass:1, people:1, ao:true, pr:1, far:1};
export function setQuality(l:Quality){ Q.level=l; const t:any={low:[.45,1024,0,.3,.35,false,.8],medium:[.7,2048,.35,.6,.6,true,1],high:[1,4096,.5,1,1,true,1.5],ultra:[1.7,8192,1,1,1,true,2]}[l]; [Q.lod,Q.shadow,Q.reflect,Q.grass,Q.people,Q.ao,Q.pr]=t; }
// ------------------------------------------------------------------ fog: exponential height fog with sun in-scatter
THREE.ShaderChunk.fog_pars_vertex=`#ifdef USE_FOG\nvarying vec3 vFW;\n#endif`;
THREE.ShaderChunk.fog_vertex=`#ifdef USE_FOG\nvFW=transpose(mat3(viewMatrix))*(mvPosition.xyz-viewMatrix[3].xyz);\n#endif`;
export const FOG_FN=`
uniform vec3 uFogCol,uFogSun,uSunDir; uniform float uFogDen,uFogH;
vec3 applyFog(vec3 c,vec3 w){ vec3 r=w-cameraPosition; float d=length(r); vec3 v=r/max(d,.001); float k=uFogH*r.y; float h=exp(-uFogH*max(cameraPosition.y,0.))*(abs(k)<1e-3?1.:(1.-exp(-k))/k);
 float f=1.-exp(-pow(uFogDen*d*h,1.25)); float s=pow(max(dot(v,uSunDir),0.),6.); return mix(c,mix(uFogCol,uFogSun,s),clamp(f,0.,1.)); }`;
THREE.ShaderChunk.fog_pars_fragment=`#ifdef USE_FOG\nvarying vec3 vFW;${FOG_FN}\n#endif`;
THREE.ShaderChunk.fog_fragment=`#ifdef USE_FOG\ngl_FragColor.rgb=applyFog(gl_FragColor.rgb,vFW);\n#endif`;

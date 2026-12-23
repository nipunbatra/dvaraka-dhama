import * as THREE from 'three'; import {U,Q,FOG_FN,v3} from './globals'; import {SKY_GLSL} from './sky'; import {tex} from './materials';
/** Planar-reflecting water. One mirror target is shared: it follows whichever surface (lake or sea) the viewer is closest to. */
export class Water{
  sea:THREE.Mesh; lake:THREE.Mesh; rt:THREE.WebGLRenderTarget; cam=new THREE.PerspectiveCamera(); hidden:THREE.Object3D[]=[]; seaLevel=0; private mat=new THREE.Matrix4();
  u={tMir:{value:null as any},uMir:{value:new THREE.Matrix4()},uHas:{value:0},tN:{value:null as any},uActive:{value:0}};
  constructor(scene:THREE.Scene,public r:THREE.WebGLRenderer,lk:{x:number,z:number,rx:number,rz:number,y:number}){
    this.rt=new THREE.WebGLRenderTarget(4,4,{type:THREE.HalfFloatType,samples:2}); this.u.tMir.value=this.rt.texture; this.u.tN.value=tex('water_normal');
    const mk=(sea:boolean)=>new THREE.ShaderMaterial({uniforms:{...U,...this.u,uIsSea:{value:sea?1:0}} as any,transparent:false,fog:false,
      vertexShader:`uniform float uTime,uSea; varying vec3 vW; varying vec3 vN; varying float vCrest; ${sea?`
        vec3 gw(vec2 p,vec2 d,float st,float L,inout vec3 n,inout float cr){ float k=6.2831/L,c=sqrt(9.8/k),f=k*(dot(d,p)-c*uTime*.8),a=st/k; n-=vec3(d.x*st*cos(f),0.,d.y*st*cos(f)); cr+=st*sin(f)*3.; return vec3(d.x*a*cos(f),a*sin(f),d.y*a*cos(f)); }`:''}
        void main(){ vec4 w=modelMatrix*vec4(position,1.); vN=vec3(0,1,0); vCrest=0.; ${sea?`w.y+=uSea; float dc=length(w.xz-cameraPosition.xz); float at=exp(-dc*.0022); vec2 q=abs(w.xz-vec2(0.,-505.))-vec2(312.,355.); float sd=length(max(q,0.))+min(max(q.x,q.y),0.)-150.; at*=max(smoothstep(-6.,70.,sd)*.9+.1,smoothstep(1.,8.,uSea)*smoothstep(50.,150.,length(w.xz-vec2(0.,-588.)))); vec3 n=vec3(0,1,0); vec3 o=gw(w.xz,normalize(vec2(-.35,-1.)),.085,46.,n,vCrest)+gw(w.xz,normalize(vec2(.55,-1.)),.075,27.,n,vCrest)+gw(w.xz,normalize(vec2(-.9,-.5)),.06,15.,n,vCrest)+gw(w.xz,normalize(vec2(.2,-1.)),.055,8.5,n,vCrest); w.xyz+=o*at; vN=normalize(mix(vec3(0,1,0),n,at)); vCrest*=at;`:''} vW=w.xyz; gl_Position=projectionMatrix*viewMatrix*w; }`,
      fragmentShader:`uniform vec3 uSunDir; ${FOG_FN.replace('uniform vec3 uFogCol,uFogSun,uSunDir;','uniform vec3 uFogCol,uFogSun;')} ${SKY_GLSL} uniform sampler2D tMir,tN; uniform mat4 uMir; uniform float uHas,uIsSea,uActive,uSea,uLamp,uBoatOn; uniform vec4 uBoat; varying vec3 vW,vN; varying float vCrest;
        void main(){ if(uBoatOn>.5&&uIsSea>.5){ vec2 r=vW.xz-uBoat.xy; float lz=dot(r,uBoat.zw)/8.5,lx=abs(r.x*uBoat.w-r.y*uBoat.z); if(abs(lz)<.985&&lx<1.98*pow(1.-pow(abs(lz),2.6),.62)-.02) discard; } vec3 V=normalize(cameraPosition-vW); float dist=length(cameraPosition-vW); bool sea=uIsSea>.5; float t=uTime;
          vec2 p=vW.xz; vec3 a=texture2D(tN,p*(sea?.045:.10)+t*vec2(.012,.02)).xyz*2.-1.; vec3 b=texture2D(tN,p*(sea?.021:.047)-t*vec2(.014,.006)).xyz*2.-1.; vec3 c=texture2D(tN,p*(sea?.23:.31)+t*vec2(-.03,.035)).xyz*2.-1.;
          float str=sea?mix(.62,.20,smoothstep(80.,1600.,dist)):.10; vec2 nn=(a.xy+b.xy+c.xy*.55)*str; vec3 N=normalize(vec3(vN.x+nn.x,1.,vN.z+nn.y));
          float F=.02+.98*pow(1.-max(dot(N,V),0.),5.); F=min(F,.92); vec3 R=reflect(-V,N); R.y=abs(R.y);
          vec3 refl=skyColor(R,uSunDir,4,false); bool act=(uActive>.5)==sea;
          if(uHas>.5&&act){ vec4 s=uMir*vec4(vW.x+N.x*(sea?4.:1.4),${'vW.y'},vW.z+N.z*(sea?4.:1.4),1.); vec2 uv=s.xy/s.w; vec4 m=texture2D(tMir,uv); float e=smoothstep(0.,.03,uv.x)*smoothstep(1.,.97,uv.x)*smoothstep(0.,.03,uv.y)*smoothstep(1.,.97,uv.y); refl=mix(refl,m.rgb/max(m.a,.001),clamp(m.a,0.,1.)*e); }
          vec2 q=abs(p-vec2(0.,-505.))-vec2(312.,355.); float sd=length(max(q,0.))+min(max(q.x,q.y),0.)-150.; float up=smoothstep(.5,5.,uSea); float shallow=sea?exp(-max(sd-22.,0.)*.030)*(1.-up):0.;
          float day=1.-uNight; vec3 lightAmb=(uHorizon*.55+uZenith*.7)+uSunCol*max(uSunDir.y,0.)*.75*day; vec3 deep=sea?vec3(.010,.060,.085):vec3(.022,.060,.045); vec3 shal=vec3(.09,.36,.34); vec3 body=mix(deep,shal,shallow)*lightAmb*1.5; 
          body+=vec3(.03,.16,.15)*lightAmb*clamp(vCrest*.5+.25,0.,1.)*(sea?1.:0.);
          vec3 col=mix(body,refl,F);
          vec3 H=normalize(uSunDir+V); vec3 Ng=normalize(vec3(N.x*1.25+c.x*.10,1.,N.z*1.25+c.y*.10)); float sp=pow(max(dot(Ng,H),0.),sea?420.:900.); col+=uSunCol*sp*(sea?7.:5.)*day; vec3 Hm=normalize(uMoonDir+V); col+=vec3(.6,.72,1.)*pow(max(dot(Ng,Hm),0.),220.)*1.6*uNight;
          if(sea){ float fn=texture2D(tN,p*.09+t*.01).z*.6+texture2D(tN,p*.31-t*.02).x*.6; float wv=sin(sd*.21+t*.75+fn*4.)*.5+.5; float sh=smoothstep(64.,18.,sd+uSea*-9.)*smoothstep(.62,.96,wv*.62+fn*.52); float lip=smoothstep(9.,0.,abs(sd-(24.-uSea*6.)+sin(t*.6+p.x*.03+p.y*.04)*4.))*smoothstep(.45,.8,fn); float cap=smoothstep(.72,1.25,vCrest*.8+fn*.62)*smoothstep(1100.,120.,dist); float foam=clamp((sh*.55+lip*.8)*(1.-up)+cap*.42,0.,1.); col=mix(col,(lightAmb*.95+.02),foam*.85); }
          gl_FragColor=vec4(applyFog(col,vW),1.); }`});
    // polar grid: dense near the city, reaching the horizon
    const g=new THREE.BufferGeometry(); const seg=320,rings=190,pos:number[]=[],ix:number[]=[]; for(let i=0;i<=rings;i++){ const r=i<9?.02+i*.72:5.8+Math.pow((i-8)/(rings-8),2.6)*14000; for(let j=0;j<=seg;j++){const a=j/seg*Math.PI*2; pos.push(Math.cos(a)*r,0,Math.sin(a)*r);} } for(let i=0;i<rings;i++)for(let j=0;j<seg;j++){const k=i*(seg+1)+j; ix.push(k,k+1,k+seg+1,k+1,k+seg+2,k+seg+1);} g.setAttribute('position',new THREE.Float32BufferAttribute(pos,3)); g.setIndex(ix);
    this.sea=new THREE.Mesh(g,mk(true)); this.sea.frustumCulled=false; scene.add(this.sea);
    const lg=new THREE.CircleGeometry(1,96); lg.rotateX(-Math.PI/2); this.lake=new THREE.Mesh(lg,mk(false)); this.lake.scale.set(lk.rx+.8,1,lk.rz+.8); this.lake.position.set(lk.x,lk.y,lk.z); scene.add(this.lake);
  }
  update(scene:THREE.Scene,cam:THREE.PerspectiveCamera,w:number,h:number){
    // follow the camera with the dense part of the sea grid
    this.sea.position.set(Math.round(cam.position.x/8)*8,0,Math.round(cam.position.z/8)*8);
    const L=this.lake.position,dl=Math.hypot(cam.position.x-L.x,cam.position.z-L.z); const sea=!(dl<270&&cam.position.y>L.y); this.u.uActive.value=sea?1:0; const lev=sea?U.uSea.value:L.y;
    const inCity=Math.abs(cam.position.x)<440&&cam.position.z<-30&&cam.position.z>-990&&cam.position.y<24; if(!Q.reflect||cam.position.y<=lev+.05||(sea&&inCity)||(!sea&&dl>170&&cam.position.y<14)||cam.position.y>900){ this.u.uHas.value=0; return; }
    const W=Math.max(4,Math.floor(w*Q.reflect)),H=Math.max(4,Math.floor(h*Q.reflect)); if(this.rt.width!==W||this.rt.height!==H) this.rt.setSize(W,H);
    const c=this.cam; cam.updateMatrixWorld(); const pos=cam.position,dir=v3(); cam.getWorldDirection(dir); const up=v3(0,1,0).applyQuaternion(cam.quaternion); c.position.set(pos.x,2*lev-pos.y,pos.z); c.up.set(-up.x,up.y,-up.z); c.up.set(up.x,-up.y,up.z).multiplyScalar(-1); c.lookAt(c.position.x+dir.x,c.position.y-dir.y,c.position.z+dir.z); c.projectionMatrix.copy(cam.projectionMatrix); c.updateMatrixWorld(); 
    this.u.uMir.value.set(.5,0,0,.5,0,.5,0,.5,0,0,.5,.5,0,0,0,1).multiply(c.projectionMatrix).multiply(c.matrixWorldInverse);
    // oblique near plane
    const pl=new THREE.Plane(v3(0,1,0),-lev+.03).applyMatrix4(c.matrixWorldInverse),cp=new THREE.Vector4(pl.normal.x,pl.normal.y,pl.normal.z,pl.constant),P=c.projectionMatrix.elements,q=new THREE.Vector4((Math.sign(cp.x)+P[8])/P[0],(Math.sign(cp.y)+P[9])/P[5],-1,(1+P[10])/P[14]); cp.multiplyScalar(2/cp.dot(q)); P[2]=cp.x;P[6]=cp.y;P[10]=cp.z+1;P[14]=cp.w; c.projectionMatrixInverse.copy(c.projectionMatrix).invert();
    const r=this.r,vis=this.hidden.map(o=>o.visible); this.hidden.forEach(o=>o.visible=false); const s1=this.sea.visible,l1=this.lake.visible; this.sea.visible=this.lake.visible=false; const au=r.shadowMap.autoUpdate,nu=r.shadowMap.needsUpdate; r.shadowMap.autoUpdate=false; r.shadowMap.needsUpdate=false; const xr=r.xr.enabled; r.xr.enabled=false; const old=r.getRenderTarget(); const cc=new THREE.Color(); r.getClearColor(cc); const ca=r.getClearAlpha(); r.setClearColor(0,0); r.setRenderTarget(this.rt); r.clear(); r.render(scene,c); r.setRenderTarget(old); r.setClearColor(cc,ca); r.xr.enabled=xr; r.shadowMap.autoUpdate=au; r.shadowMap.needsUpdate=nu; this.sea.visible=s1; this.lake.visible=l1; this.hidden.forEach((o,i)=>o.visible=vis[i]); this.u.uHas.value=1;
  }
}

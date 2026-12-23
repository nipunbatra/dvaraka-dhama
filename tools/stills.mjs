// high-resolution stills and wallpapers -> gallery/. node tools/stills.mjs [names]   env J=pages
import {chromium} from 'playwright'; import fs from 'fs'; const only=process.argv[2]?.split(','); const D='gallery'; fs.mkdirSync(D,{recursive:true}); const J=+(process.env.J||3); const D4=[3840,2160],PH=[1440,3120];
const S={
 '01-palace-at-dusk':[D4,[0,11.6,-405,0,18,-560],18.7,46],
 '02-sea-gate':[D4,[-9,11.5,66,0,25,0],7.2,46],
 '03-royal-avenue':[D4,[4.2,11.0,-70,-1.5,13,-140],8.3,50],
 '04-lotus-lake':[D4,[-22,8.1,-430,-8,9.5,-470],7.1,42],
 '05-hall-of-coral-and-sapphire':[D4,[0,13.6,-574,0,14.6,-603],16.2,56],
 '06-sudharma':[D4,[88,24,-250,160,19,-200],9.6,44],
 '07-parijata-court':[D4,[205,13.0,-540,196,17,-558],8.1,48],
 '08-harbour-sunrise':[D4,[-120,34,150,40,14,10],6.4,46],
 '09-city-from-the-air':[D4,[0,150,-60,0,10,-420],16.6,50],
 '10-palaces-of-the-queens':[D4,[-60,70,-640,10,12,-800],17.1,46],
 '11-avenue-of-lamps':[D4,[0,12.4,-56,0,16,-200],19.8,50],
 '12-moonlit-lake':[D4,[-34,20,-402,0,16,-540],21.8,48],
 'phone-1-palace-at-dusk':[PH,[0,11.2,-408,0,30,-580],18.7,58],
 'phone-2-hall':[PH,[0,13.5,-580,0,16,-603],16.2,66],
 'phone-3-avenue-of-lamps':[PH,[0,11.8,-60,0,24,-200],19.8,62]};
const q=Object.entries(S).filter(([k])=>!only||only.some(o=>k.includes(o))); const b=await chromium.launch({channel:'chromium',headless:true,args:['--use-angle=metal','--enable-gpu','--ignore-gpu-blocklist']});
await Promise.all([...Array(Math.min(J,q.length))].map(async()=>{ const p=await b.newPage({viewport:{width:1280,height:720}}); p.on('pageerror',e=>console.log('ERR',e.message)); await p.goto('http://127.0.0.1:5188/?manual=1&clean=1&q=ultra'); await p.waitForFunction(()=>window.__app&&window.__life.ready,null,{timeout:60000});
 while(q.length){ const [k,[[w,h],c,hour,fov]]=q.shift(); const s=await p.evaluate(async([w,h,c,hour,fov])=>{ const A=window.__app; A.size(w,h,1); const f=()=>window.__dir.apply({cam:[c,c],hour:[hour,hour],fov,fx:{}},0,false); f(); await A.settle(40); for(let i=0;i<150;i++) window.__life.update(1/30,A.time+=1/30,A.cam); f(); for(let i=0;i<4;i++) A.tick(1/30); return A.r.domElement.toDataURL('image/jpeg',.93); },[w,h,c,hour,fov]); fs.writeFileSync(`${D}/${k}.jpg`,Buffer.from(s.split(',')[1],'base64')); console.log(k); } })); await b.close();

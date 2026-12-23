// Compress raw GLBs: weld + quantize + meshopt. usage: node tools/compress.mjs [name ...]
import {NodeIO} from '@gltf-transform/core'; import {ALL_EXTENSIONS} from '@gltf-transform/extensions';
import {weld,quantize,reorder,dedup,prune,meshopt} from '@gltf-transform/functions'; import {MeshoptEncoder,MeshoptDecoder} from 'meshoptimizer';
import fs from 'fs'; await MeshoptEncoder.ready;
const io=new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({'meshopt.encoder':MeshoptEncoder,'meshopt.decoder':MeshoptDecoder});
const names=process.argv.slice(2).length?process.argv.slice(2):fs.readdirSync('assets_raw').filter(f=>f.endsWith('.glb')).map(f=>f.slice(0,-4));
// architecture is split one file per LOD so detail streams on demand; families (nature, creatures) are split by LOD too
for(const n of names){ const src=await io.read(`assets_raw/${n}.glb`); const lods=[...new Set(src.getRoot().listNodes().map(x=>(x.getName().match(/_LOD(\d)$/)||[0,'0'])[1]))];
  for(const l of lods){ const d=await io.read(`assets_raw/${n}.glb`); for(const x of d.getRoot().listNodes()) if(((x.getName().match(/_LOD(\d)$/)||[0,'0'])[1])!==l) x.dispose();
    await d.transform(prune({keepAttributes:true}),dedup({propertyTypes:['Accessor']}),weld(),meshopt({encoder:MeshoptEncoder,level:'high',quantizePosition:14,quantizeNormal:8,quantizeTexcoord:12,quantizeColor:8,quantizeGeneric:12}));
    const f=`public/assets/${n}.${l}.glb`; await io.write(f,d); console.log(n,l,(fs.statSync(f).size/1e6).toFixed(2)); } }

// Run with Node.js. Data is parsed as JSON. Only the local, versioned modules are evaluated.
import {readFileSync} from 'node:fs';
import {join} from 'node:path';
import {fileURLToPath} from 'node:url';
import {runInNewContext} from 'node:vm';
import assert from 'node:assert/strict';
const work=process.argv[2]||'build/guia';
const base=fileURLToPath(new URL('.',import.meta.url));
const json=file=>JSON.parse(readFileSync(join(work,file+'.json'),'utf8'));
const source=name=>readFileSync(join(base,name+'.js'),'utf8');
const places=json('nav').places.map(([name,x,y])=>({name,location:[x,y]}));
const values={PLACES:places,SEARCH:json('search')};
const api=runInNewContext(['camera','places','map'].map(source).join('\n')+
  '\n;({axes,groups,captions,matches,normalized,makeFrame,nearestIds})',values);
assert.equal(api.captions.length,40);
assert.equal(new Set(api.groups.flatMap(group=>group[1])).size,40);
for(const [name,ids] of api.groups){
  assert(new Set(ids).size===ids.length&&ids.every(i=>i>=0&&i<places.length),name);
}
for(const [name] of values.SEARCH)assert.equal(api.matches(name)[0]?.row[0],name);
for(const [q,answer] of Object.entries({
  sector3:'Sector 3','Sector III':'Sector 3','el bercial':'El Bercial','getafe norte':'Getafe Norte',
  'perales rio':'Perales del Río','cerro angeles':'Cerro de los Ángeles',
  'calle madrid':'Calle Madrid','Base aerea':'Base Aérea'
}))assert.equal(api.matches(q)[0]?.row[0],answer);
assert.equal(api.matches('xyz sin resultados k13').length,0);
for(const [i,p] of places.entries()){
  assert.equal(api.nearestIds(p.location)[0],i);
  assert.equal(api.matches(p.name)[0].id,i);
}
for(const [i,stop] of json('nav').missions[0].stops.entries()){
  const p=places[api.groups[1][1][i]];
  assert(Math.hypot(stop[0]-p.location[0],stop[1]-p.location[1])<20,p.name);
}
let n=0;
for(const [w,h] of [[420,380],[1366,768],[320,568]]){
  for(const z of [.02,.38,.9,2,5.8]){
    const f=api.makeFrame(w,h,638,-162,z);
    for(const {location:p} of places){
      const xy=f.position(...f.project(...p));
      assert(Math.hypot(xy[0]-p[0],xy[1]-p[1])<1e-8);
      n++;
    }
  }
}
for(const [yaw,pitch,centre] of [[0,0,[0,0,1]],[90,0,[1,0,0]],[180,0,[0,0,-1]],
    [-90,0,[-1,0,0]],[0,90,[0,1,0]],[0,-90,[0,-1,0]]]){
  const m=api.axes(yaw,pitch,90,1);
  assert(centre.every((t,i)=>Math.abs(t-m[6+i])<1e-7));
}
for(const angle of [0,45,77,122,-35]){
  const m=api.axes(angle,36,51,16/9);
  for(const [a,b] of [[0,3],[3,6],[0,6]]){
    assert(Math.abs(m[a]*m[b]+m[a+1]*m[b+1]+m[a+2]*m[b+2])<1e-7);
  }
}
console.log('GUIDE OK',values.SEARCH.length,'searches,',places.length,'places,',n,'map round trips, 6 camera directions');

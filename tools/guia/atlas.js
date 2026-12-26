const el=id=>document.getElementById(id);
const small=()=>window.matchMedia('(max-width:830px)').matches;
const symbols={
  map:'M3 5L9 2L15 5L21 2V19L15 22L9 19L3 22ZM9 2V19M15 5V22',
  help:'M22 12A10 10 0 1 1 2 12A10 10 0 1 1 22 12M9 9A3 3 0 1 1 13 12Q12 12 12 14M12 17H12.1',
  download:'M4 16V21H20V16M12 3V16M6 10L12 16L18 10',back:'M20 12H4M11 5L4 12L11 19',
  next:'M4 12H20M13 5L20 12L13 19', less:'M4 12H20',more:'M4 12H20M12 4V20',
  target:'M20 12A8 8 0 1 1 4 12A8 8 0 1 1 20 12M12 1V6M12 18V23M1 12H6M18 12H23M12 11V13',
  full:'M3 9V3H9M15 3H21V9M21 15V21H15M9 21H3V15',
  layers:'M2 7L12 2L22 7L12 12ZM2 12L12 17L22 12M2 17L12 22L22 17',
  close:'M5 5L19 19M19 5L5 19',find:'M17 10A7 7 0 1 1 3 10A7 7 0 1 1 17 10M15 15L21 21',
  pin:'M12 22S4 14 4 9A8 8 0 1 1 20 9C20 14 12 22 12 22ZM15 9A3 3 0 1 1 9 9A3 3 0 1 1 15 9'
};
function icon(parent,name){
  const ns='http://www.w3.org/2000/svg',svg=document.createElementNS(ns,'svg'),p=document.createElementNS(ns,'path');
  svg.setAttribute('viewBox','0 0 24 24');svg.setAttribute('aria-hidden','true');
  p.setAttribute('d',symbols[name]);p.setAttribute('fill','none');p.setAttribute('stroke','currentColor');
  p.setAttribute('stroke-width','1.9');p.setAttribute('stroke-linecap','round');p.setAttribute('stroke-linejoin','round');
  svg.append(p);parent.append(svg);
}
for(const i of document.querySelectorAll('i[data-icon]'))icon(i,i.dataset.icon);
const view={id:5,route:0,tour:groups[0][1],mark:null,yaw:0,pitch:0,fov:57};
let pending=false,loadingId=0,totalRows=32;
let camera,plan;
function requestDraw(){
  if(pending)return;
  pending=true;
  requestAnimationFrame(()=>{
    pending=false;
    camera.render(view);plan.draw(view);
    el('pointer').style.transform='rotate('+view.yaw+'deg)';
  });
}
camera=configureCamera();
plan=buildMap(el('map'));
function pad(n){return String(n).padStart(2,'0');}
function framePlace(){
  const {yaw,pitch,fov}=PLACES[view.id];
  view.yaw=yaw;view.pitch=pitch;view.fov=fov;
  requestDraw();
}
function toPhoto(){
  const [a,y,b]=PLACES[view.id].camera;
  plan.focus([a,b],view.route===1 ? .36 : y>90 ? .26 : .87);
}
function zoomPhoto(factor){
  view.fov=clamp(view.fov/factor,23,93);
  requestDraw();
}
function rotate(dx,dy){
  const k=view.fov/Math.max(240,el('viewer').clientHeight);
  view.yaw=(view.yaw-dx*k+720)%360;
  view.pitch=clamp(view.pitch+dy*k,-89.7,89.7);
  requestDraw();
}
function drawer(open){
  if(!open)big(false);
  document.body.classList.toggle('no-panel',!open);
  el('panel').setAttribute('aria-expanded',String(open));
  requestDraw();
}
function big(on){
  document.body.classList.toggle('map-open',on);
  el('bigMap').setAttribute('aria-pressed',String(on));
  const text=on?'Volver a la vista en 360°':'Ampliar el plano';
  el('bigMap').title=text;
  el('bigMap').setAttribute('aria-label',text);
  requestDraw();
}
function setGroup(i){
  el('walk').selectedIndex=i;
  view.route=i;view.tour=groups[i][1];plan.change();
}
function setMark(row){
  view.mark=row;
  el('focusMark').hidden=!row;
  el('markTitle').textContent=row?row[0]:'';
  plan.change();
}
function textNode(tag,str){
  const t=document.createElement(tag);t.textContent=str;return t;
}
function makeRow(id,row,note){
  const but=document.createElement('button');
  const label=document.createElement('span');
  if(id!==undefined){
    const p=PLACES[id];
    const thumb=document.createElement('span');
    thumb.className='thumb';
    thumb.style.backgroundPosition=((id%5)*25)+'% '+(Math.floor(id/5)*100/7)+'%';
    thumb.append(textNode('b',pad(id+1)));
    but.append(thumb);
    but.dataset.place=id;
    but.setAttribute('aria-current',String(id===view.id));
    label.textContent=p.name;
    const desc=view.route===1?'Parada '+(view.tour.indexOf(id)+1)+' de 9':p.district;
    label.append(textNode('small',note||desc));
    but.onclick=()=>openPlace(id,true);
  }else{
    const img=document.createElement('span');
    img.className='pin';icon(img,'pin');but.append(img);
    label.textContent=row[0];
    const type=['Zona','Lugar','Punto de interés','Calle','Parque'][row[3]];
    label.append(textNode('small',type+' · Ver en el plano'));
    but.onclick=()=>markResult(row);
  }
  but.append(label);
  return but;
}
function renderList(follow=false,keep=false){
  const q=el('q').value.trim(),list=el('results'),frag=document.createDocumentFragment(),old=list.scrollTop;
  el('clear').hidden=!q;el('hint').hidden=!!q;
  let amount='';
  if(q){
    const matchesNow=matches(q);
    for(const entry of matchesNow.slice(0,totalRows))frag.append(makeRow(entry.id,entry.row,entry.id===undefined?'':PLACES[entry.id].district+' · Vista 360°'));
    amount=matchesNow.length+(matchesNow.length===1?' resultado':' resultados');
    if(!matchesNow.length)frag.append(textNode('p','Sin resultados. Prueba «Calle Madrid», «Sector 3» o «Perales».'));
    if(matchesNow.length>totalRows){
      const more=textNode('button','Ver más resultados');more.className='moreRows';
      more.onclick=()=>{totalRows+=32;renderList(false,true);};
      frag.append(more);
    }
  }else if(view.mark){
    const pt=view.mark.slice(1,3);
    const nearest=nearestIds(pt).slice(0,8);
    for(const id of nearest)frag.append(makeRow(id,null,metres(distance(PLACES[id].location,pt))+' en línea recta'));
    amount='Vistas próximas';
  }else{
    view.tour.forEach(i=>frag.append(makeRow(i)));
    amount=view.route===1?'9 paradas · 2,3 km':view.tour.length+' vistas';
  }
  el('amount').textContent=amount;
  list.replaceChildren(frag);
  list.scrollTop=keep?old:0;
  if(follow){
    const active=list.querySelector('[aria-current=true]');
    if(active)list.scrollTop=Math.max(0,active.offsetTop-list.offsetTop-list.clientHeight*.35);
  }
}
function markResult(row){
  setGroup(0);setMark(row);el('q').value='';el('q').blur();
  plan.focus(row.slice(1,3),row[3]===0 ? .34 : .95);
  renderList();
}
function goSearch(){
  drawer(true);big(false);el('q').focus();el('q').select();
}
function clearSearch(){
  el('q').value='';totalRows=32;setMark(null);renderList(true);
}
async function openPlace(id,fromList=false){
  if(!Number.isInteger(id)||id<0||id>=PLACES.length)return;
  if(!view.tour.includes(id))setGroup(0);
  const p=PLACES[id],token=++loadingId;
  const badge=el('loading');
  badge.hidden=false;badge.textContent='Abriendo '+p.name+'…';
  // Keep the previous frame until all six new faces are decoded.
  try{
    const images=await Promise.all(CUBES[id].map(src=>{
      const im=new Image();
      im.src=src;return im.decode().then(()=>im);
    }));
    if(token!==loadingId)return;
    view.id=id;camera.show(images);framePlace();toPhoto();
    const hour=Math.round(p.time*60);
    el('counter').textContent=pad(id+1)+' / 40';
    el('place').textContent=p.name;
    el('district').textContent=p.district;
    el('clock').textContent=pad(Math.floor(hour/60))+':'+pad(hour%60);
    el('spotHint').textContent=captions[id];
    badge.hidden=true;el('q').blur();clearSearch();
    if(fromList){
      big(false);
      if(small())drawer(false);
      el('panorama').focus({preventScroll:true});
    }
    requestDraw();
  }catch(err){
    if(token===loadingId)badge.textContent='No se ha podido abrir la postal. Prueba con otra o vuelve a descargar el visor.';
    console.error(err);
  }
}
function step(n){
  const spot=view.tour.indexOf(view.id),len=view.tour.length;
  openPlace(view.tour[(spot+n+len)%len]);
}
function wheel(node,fn){
  node.addEventListener('wheel',e=>{
    if(e.ctrlKey||e.metaKey)return;
    e.preventDefault();
    const r=node.getBoundingClientRect();
    fn(Math.exp(-clamp(e.deltaY*(e.deltaMode?20:1),-200,200)*.0022),e.clientX-r.left,e.clientY-r.top);
  },{passive:false});
}
// Pointer events cover drag, touch pinch and tap, including a finger leaving the canvas.
function gestures(node,pan,zoom,tap){
  const active=new Map();
  let dragged=false,span=0,dist=0;
  const points=()=>Array.from(active.values());
  node.addEventListener('pointerdown',e=>{
    if(e.button!==0)return;
    node.focus({preventScroll:true});
    node.setPointerCapture(e.pointerId);
    active.set(e.pointerId,[e.clientX,e.clientY]);
    dragged=active.size>1;dist=0;
    if(active.size===2)span=distance(...points());
  });
  node.addEventListener('pointermove',e=>{
    const prev=active.get(e.pointerId);
    if(!prev)return;
    const dx=e.clientX-prev[0],dy=e.clientY-prev[1];
    active.set(e.pointerId,[e.clientX,e.clientY]);
    dist+=Math.hypot(dx,dy);
    if(dist>4)dragged=true;
    if(active.size===1&&dragged)pan(dx,dy);
    if(active.size===2){
      const [a,b]=points(),d=distance(a,b),r=node.getBoundingClientRect();
      if(span>1&&d>1)zoom(d/span,(a[0]+b[0])/2-r.left,(a[1]+b[1])/2-r.top);
      span=d;
    }
  });
  node.addEventListener('pointerup',e=>{
    if(!active.has(e.pointerId))return;
    if(!dragged&&tap){
      const r=node.getBoundingClientRect();
      tap(e.clientX-r.left,e.clientY-r.top);
    }
    active.delete(e.pointerId);
  });
  for(const name of ['pointercancel','lostpointercapture'])node.addEventListener(name,e=>active.delete(e.pointerId));
  wheel(node,zoom);
}
gestures(el('panorama'),rotate,zoomPhoto,null);
gestures(el('map'),plan.pan,plan.zoom,(u,v)=>{
  const hit=plan.pick(u,v);
  if(!hit)return;
  if('id' in hit)openPlace(hit.id,true);
  else{
    const [x,y]=hit.pt,[l,t,r,b]=GIS.bounds;
    if(x>=l&&x<=r&&y>=t&&y<=b){
      if(small())big(false);
      markResult(['Punto del mapa',x,y,2]);
    }
  }
});
function enterFull(){
  if(document.fullscreenElement){document.exitFullscreen();return;}
  if(document.documentElement.requestFullscreen)document.documentElement.requestFullscreen().catch(()=>drawer(false));
  else drawer(false);
}
function displayPanel(){
  if(document.body.classList.contains('map-open'))big(false);
  else drawer(document.body.classList.contains('no-panel'));
}
const actions={
  panel:displayPanel,
  info:()=>el('help').showModal(),
  close:()=>el('help').close(),
  prev:()=>step(-1),next:()=>step(1),less:()=>zoomPhoto(1/1.26),more:()=>zoomPhoto(1.26),
  reset:framePlace,full:enterFull,
  streets:()=>plan.setAerial(false),ortho:()=>plan.setAerial(true),
  mapIn:()=>plan.zoom(1.7),mapOut:()=>plan.zoom(1/1.7),
  bigMap:()=>big(!document.body.classList.contains('map-open')),
  center:()=>{clearSearch();toPhoto();},extent:plan.all,
  drop:()=>{clearSearch();toPhoto();},clear:()=>{clearSearch();goSearch();}
};
for(const [id,fn] of Object.entries(actions))el(id).onclick=fn;
groups.forEach(([name],i)=>el('walk').append(new Option(name,String(i))));
el('walk').onchange=()=>{
  setGroup(el('walk').selectedIndex);
  clearSearch();openPlace(view.tour[0],true);
};
el('q').oninput=()=>{
  totalRows=32;setMark(null);
  if(el('q').value)setGroup(0);
  renderList();
};
el('q').onkeydown=e=>{
  if(e.key==='Enter'||e.key==='ArrowDown'){
    e.preventDefault();
    const item=el('results').querySelector('button');
    if(item)e.key==='Enter'?item.click():item.focus();
  }else if(e.key==='Escape'){
    e.preventDefault();clearSearch();el('q').blur();
  }
};
el('results').onkeydown=e=>{
  if(e.key==='ArrowDown'||e.key==='ArrowUp'){
    e.preventDefault();e.stopPropagation();
    const node=e.key==='ArrowDown'?e.target.nextElementSibling:e.target.previousElementSibling;
    if(node)node.focus();
    else if(e.key==='ArrowUp')el('q').focus();
  }
};
window.addEventListener('keydown',e=>{
  if(el('help').open||e.defaultPrevented||e.metaKey||e.ctrlKey||e.altKey||['INPUT','SELECT','TEXTAREA'].includes(e.target.tagName))return;
  const key=e.key.toLowerCase(),onMap=e.target===el('map')||document.body.classList.contains('map-open');
  const arrows={arrowup:[0,1],arrowdown:[0,-1],arrowleft:[1,0],arrowright:[-1,0]};
  if(Object.hasOwn(arrows,key)){
    const [x,y]=arrows[key];
    if(onMap)plan.pan(x*34,y*34);
    else rotate(x*39,y*39);
  }else if(['+','=','-'].includes(key)){
    (onMap?plan.zoom:zoomPhoto)(key==='-'?1/1.2:1.2);
  }else if(e.repeat)return;
  else if(key==='a'||key==='d')step(key==='a'?-1:1);
  else if(key==='m')displayPanel();
  else if(key==='b'||key==='/')goSearch();
  else if(key==='o'){drawer(true);plan.switch();}
  else if(key==='f')enterFull();
  else if(key==='home'){framePlace();clearSearch();toPhoto();}
  else if(key==='end'){drawer(true);plan.all();}
  else if(key==='escape'){
    if(document.body.classList.contains('map-open'))big(false);
    else if(view.mark||el('q').value)clearSearch();
    else if(small())drawer(false);
    else drawer(true);
  }else return;
  e.preventDefault();
});
const observer=new ResizeObserver(()=>requestDraw());
observer.observe(el('viewer'));observer.observe(el('mapHolder'));
document.fonts.ready.then(()=>{plan.change();renderList(true);});
window.addEventListener('resize',()=>{plan.change();});
drawer(!small());
renderList(true);
const startToken=Number(location.hash.replace(/^#(postal-)?/,''));
openPlace(Number.isInteger(startToken)&&startToken>=1&&startToken<=PLACES.length?startToken-1:5);

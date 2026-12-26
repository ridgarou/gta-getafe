// Coordinates are in the same east/south metre grid as the Godot world.
function makeFrame(width,height,cx,cy,scale){
  return {
    w:width,h:height,x:cx,y:cy,z:scale,
    project(x,y){return [(x-cx)*scale+width/2,(y-cy)*scale+height/2];},
    position(u,v){return [(u-width/2)/scale+cx,(v-height/2)/scale+cy];},
    contains(x,y,pad=0){return Math.abs(x-cx)*scale<=width/2+pad&&Math.abs(y-cy)*scale<=height/2+pad;}
  };
}
function buildMap(canvas){
  const ctx=canvas.getContext('2d',{alpha:false});
  const base=document.createElement('canvas'),g=base.getContext('2d',{alpha:false});
  const bg='#102b37',casing='#1a3347',blue='#257999',mint='#53efd0',gold='#ffd050',ink='#071828';
  const [left,top,right,bottom]=GIS.bounds;
  const mid=(left+right)/2;
  const panels=[[left,top,mid,bottom],[mid,top,right,bottom],[-576,-944,704,336]];
  const photos=[];
  let x=-48,y=-111,scale=.65,aerial=false,full=false,dirty=true;
  let points=[],occupied=[],w=0,h=0,frame=null,dpr=1;
  // Bounding boxes are computed once. Cache the static street layer when rotating the camera.
  function geo(data,buildings=false){
    return data.map(item=>{
      const xy=item[buildings?0:1];
      let l=Infinity,r=-Infinity,t=Infinity,b=-Infinity;
      for(let j=0;j<xy.length;j+=2){
        l=Math.min(l,xy[j]);r=Math.max(r,xy[j]);
        t=Math.min(t,xy[j+1]);b=Math.max(b,xy[j+1]);
      }
      return [item,l,t,r,b];
    });
  }
  const footprints=geo(GIS.buildings,true),features=geo(GIS.features);
  const roads=GIS.edges.map(([a,b,r,n,k])=>{
    const [u,v]=GIS.nodes[a],[p,q]=GIS.nodes[b];
    return {u,v,p,q,r,n,k,length:Math.hypot(u-p,v-q)};
  }).sort((a,b)=>a.r-b.r);
  function minScale(){return Math.min(w/(right-left),h/(bottom-top))*.97;}
  function change(){dirty=true;requestDraw();}
  function constrain(){
    scale=clamp(scale,minScale(),5.8);
    x=clamp(x,left,right);y=clamp(y,top,bottom);
    if(full){x=mid;y=(top+bottom)/2;scale=minScale();}
    frame=makeFrame(w,h,x,y,scale);
  }
  function focus(p,level){
    full=false;[x,y]=p;scale=level||scale;constrain();change();
  }
  function zoom(factor,u=w/2,v=h/2){
    if(!frame)return;
    const [px,py]=frame.position(u,v);
    const n=clamp(scale*factor,minScale(),5.8);
    if(n===scale)return;
    full=n<=minScale();
    scale=n;x=px-(u-w/2)/scale;y=py-(v-h/2)/scale;
    constrain();change();
  }
  function within(l,t,r,b){
    return l<=x+(w/2+20)/scale&&r>=x-(w/2+20)/scale&&t<=y+(h/2+20)/scale&&b>=y-(h/2+20)/scale;
  }
  function path(data,flat=false){
    g.beginPath();
    if(flat){
      for(let j=0;j<data.length;j+=2)g.lineTo(data[j],data[j+1]);
    }else for(const pt of data)g.lineTo(pt[0],pt[1]);
  }
  function fill(color){g.fillStyle=color;g.fill();}
  function stroke(col,meters){g.strokeStyle=col;g.lineWidth=meters;g.stroke();}
  function airport(){
    const [a,b,z,t]=GIS.airfield;
    if(!within(a,b,z,t))return;
    g.fillStyle='#324a4e';g.fillRect(a,b,z-a,t-b);
    g.fillStyle='#567383';g.fillRect(478,1135,251,560);
    g.fillStyle='#698393';g.fillRect(758,690,57,1660);
    g.fillStyle='#d9dfd9';g.fillRect(784,705,4,1622);
  }
  function photoLayer(){
    for(let i=0;i<3;i++){
      const [a,b,z,t]=panels[i];
      if(!within(a,b,z,t)||i===2&&scale<.38)continue;
      if(!photos[i]){
        const im=new Image();
        im.onload=change;
        im.onerror=()=>{photos[i]=false;setAerial(false);};
        photos[i]=im;im.src=ORTHO[i];
      }
      const pic=photos[i];
      if(pic.complete&&pic.naturalWidth)g.drawImage(pic,a,b,z-a,t-b);
    }
    g.fillStyle='rgba(8,24,36,.12)';g.fillRect(left,top,right-left,bottom-top);
    airport();
  }
  function land(){
    path(GIS.perimeter);fill('#213e42');stroke('#4b706d',1/scale);
    for(const shape of GIS.districts){path(shape);fill('#243e50');stroke('#365568',.8/scale);}
    const tones={park:'#2d6253',garden:'#2a594f',pitch:'#40796a'};
    for(const [[type,pts],l,t,r,b] of features){
      if(!within(l,t,r,b))continue;
      if(tones[type]){
        if((r-l)*(b-t)*scale*scale<4)continue;
        path(pts,true);fill(tones[type]);
        if(type==='pitch'&&scale>.35)stroke('#7bad92',.8/scale);
      }else if(type==='rail'){
        path(pts,true);stroke('#112839',Math.max(3,2/scale));stroke('#87969e',Math.max(1.3,1/scale));
      }else if(scale>.48){
        path(pts,true);stroke(type==='walk'?'#79928b':'#54bca7',Math.max(.7,1/scale));
      }
    }
    path(GIS.river);stroke(blue,Math.max(33,2/scale));
    for(const lake of GIS.lakes){path(lake);fill(blue);}
    airport();
    if(scale>.12){
      for(const [[poly,height],l,t,r,b] of footprints){
        if(!within(l,t,r,b)||(r-l)*(b-t)*scale*scale<6)continue;
        path(poly,true);g.closePath();fill(height>14?'#536f82':height>8?'#455f73':'#3e5a6d');
        if(scale>.62)stroke('#233b48',.76/scale);
      }
    }
  }
  function streets(){
    const colors=['#8ba4b3','#678193','#edc187','#b29476','#586d65'];
    const segments=[];
    for(const e of roads){
      if(scale<.06&&(e.k===1||e.k===3||e.k===4))continue;
      if(within(Math.min(e.u,e.p),Math.min(e.v,e.q),Math.max(e.u,e.p),Math.max(e.v,e.q)))segments.push(e);
    }
    if(!aerial){
      for(const outline of scale>.25?[true,false]:[false]){
        for(const e of segments){
          const width=Math.max(e.r*2,(e.k===2?1.95:scale<.17?.55:1.55)/scale);
          g.beginPath();g.moveTo(e.u,e.v);g.lineTo(e.p,e.q);
          stroke(outline?casing:colors[e.k],width+(outline?1.7/scale:0));
        }
      }
      if(scale>2.2){
        for(const [a,b,dx,dy] of GIS.stripes){
          if(!frame.contains(a,b,24))continue;
          const len=Math.hypot(dx,dy),n=Math.max(4,Math.round(len*1.65));
          if(len<.1)continue;
          g.beginPath();
          for(let j=0;j<n;j++){
            const t=(2*j+1)/n-1;
            const px=a+dy*t,py=b-dx*t;
            g.moveTo(px-dx*1.45/len,py-dy*1.45/len);
            g.lineTo(px+dx*1.45/len,py+dy*1.45/len);
          }
          stroke('#fcf6d9',.6);
        }
      }
    }
    return segments;
  }
  function allow(u,v,bx,by){
    if(u<bx+2||v<by+2||u+bx>w-2||v+by>h-3||u>w-bx-46&&v<154)return false;
    for(const [a,b,r,t] of occupied){
      if(Math.abs(a-u)<r+bx+4&&Math.abs(b-v)<t+by+4)return false;
    }
    occupied.push([u,v,bx,by]);
    return true;
  }
  function textBadge(label,u,v,rotation=0,fg='#edf4ef',strong=false){
    g.font=(strong?'680 12.5px':'525 11.5px')+' Outfit, sans-serif';
    const width=g.measureText(label).width/2+3;
    if(!allow(u,v,width*Math.abs(Math.cos(rotation))+8*Math.abs(Math.sin(rotation)),
         width*Math.abs(Math.sin(rotation))+8*Math.abs(Math.cos(rotation))))return false;
    g.save();g.translate(u,v);g.rotate(rotation);g.textAlign='center';g.textBaseline='middle';
    g.lineWidth=3.4;g.strokeStyle='#071725d9';g.strokeText(label,0,0);
    g.fillStyle=fg;g.fillText(label,0,0);
    g.restore();return true;
  }
  function mapLabels(segments,view){
    occupied=[];points=[];
    occupied.push([w-78,h-10,92,16],[39,h-23,42,18]);
    if(view.mark)occupied.push([w*.36,21,w*.36,23]);
    const [camX,,camY]=PLACES[view.id].camera;
    const [su,sv]=frame.project(camX,camY);
    occupied.push([su,sv,14,14]);
    const order=[view.id,...view.tour.filter(i=>i!==view.id)];
    const byPlace=view.tour.length<PLACES.length;
    if(byPlace)order.push(...PLACES.map((_,i)=>i).filter(i=>!order.includes(i)));
    for(const i of order){
      const inGroup=view.tour.includes(i);
      if(!inGroup&&scale<.25)continue;
      const [u,v]=frame.project(...PLACES[i].location);
      if(u<5||v<5||u>w-5||v>h-6||u>w-44&&v<144)continue;
      if(points.some(p=>Math.hypot(u-p.u,v-p.v)<26))continue;
      const here=i===view.id;
      const nearCam=Math.hypot(u-su,v-sv)<15;
      if(!here&&nearCam)continue;
      points.push({u,v,i});
      occupied.push([u,v,13,13]);
      if(here&&nearCam)continue;
      g.beginPath();g.arc(u,v,here?12:10.7,0,Math.PI*2);fill(here?mint:inGroup?gold:'#b4ced8');stroke(ink,1.9);
      g.textAlign='center';g.textBaseline='middle';g.font='730 11px Outfit,sans-serif';g.fillStyle=ink;
      g.fillText(String(i+1),u,v+.25);
    }
    if(scale<.59){
      for(const [name,px,py] of GIS.areas){
        const [u,v]=frame.project(px,py);
        textBadge(name,u,v+22,0,'#fff5ce',true);
      }
    }
    if(scale>.30){
      const seen=new Set();
      for(const e of segments.sort((a,b)=>b.length-a.length)){
        if(e.n<0||seen.has(e.n)||scale*e.length<45)continue;
        const [u,v]=frame.project((e.u+e.p)/2,(e.v+e.q)/2);
        let ang=Math.atan2(e.q-e.v,e.p-e.u);
        if(ang>Math.PI/2)ang-=Math.PI;
        if(ang<-Math.PI/2)ang+=Math.PI;
        const name=GIS.names[e.n].replace(/^Calle /,'C/ ').replace(/^Avenida /,'Av. ');
        if(name.length*5>e.length*scale*1.28)continue;
        if(textBadge(name,u,v,ang))seen.add(e.n);
      }
    }
  }
  function paint(view){
    g.setTransform(dpr,0,0,dpr,0,0);
    g.fillStyle=bg;g.fillRect(0,0,w,h);g.lineJoin=g.lineCap='round';
    g.save();g.translate(w/2-x*scale,h/2-y*scale);g.scale(scale,scale);
    if(aerial)photoLayer();else land();
    const segments=streets();
    if(view.route===1){
      for(const leg of GIS.walk){
        path(leg);stroke('#081e2f',5.5/scale);stroke(mint,3/scale);
      }
    }
    g.restore();
    mapLabels(segments,view);
    // Scale bar in local game metres.
    const step=[5000,2000,1000,500,200,100,50,25,10,5].find(n=>n*scale<76)||5;
    g.fillStyle='#041623d6';g.fillRect(7,h-45,Math.max(46,step*scale+16),32);
    g.fillStyle='#f9f9e9';g.fillRect(14,h-22,step*scale,2);g.font='570 11px Outfit,sans-serif';
    g.textAlign='left';g.textBaseline='alphabetic';g.fillText(step>=1000?step/1000+' km':step+' m',14,h-28);
    if(view.mark){
      const [u,v]=frame.project(view.mark[1],view.mark[2]);
      g.fillStyle=gold;g.strokeStyle=ink;g.lineWidth=2;
      g.beginPath();g.moveTo(u,v);g.lineTo(u-8,v-16);g.arc(u,v-18,8,Math.PI,2*Math.PI);g.closePath();g.fill();g.stroke();
      g.fillStyle=ink;g.beginPath();g.arc(u,v-18,3,0,2*Math.PI);g.fill();
    }
  }
  function draw(view){
    const W=canvas.clientWidth,H=canvas.clientHeight,ratio=Math.min(2,window.devicePixelRatio||1);
    if(W<1||H<1)return;
    if(w!==W||h!==H||dpr!==ratio){
      w=W;h=H;dpr=ratio;
      canvas.width=base.width=Math.round(w*dpr);canvas.height=base.height=Math.round(h*dpr);
      constrain();dirty=true;
    }
    if(dirty){paint(view);dirty=false;}
    ctx.setTransform(1,0,0,1,0,0);ctx.drawImage(base,0,0);
    const [a,,b]=PLACES[view.id].camera,[u,v]=frame.project(a,b);
    ctx.save();ctx.setTransform(dpr,0,0,dpr,0,0);ctx.translate(u,v);ctx.rotate(view.yaw*rad);
    const aspect=el('viewer').clientWidth/Math.max(1,el('viewer').clientHeight)||1;
    const f=Math.atan(Math.tan(view.fov*rad/2)*aspect);
    ctx.fillStyle='#23dfc66a';ctx.strokeStyle='#54edce';ctx.lineWidth=1.5;
    ctx.beginPath();ctx.moveTo(0,0);ctx.arc(0,0,43,-Math.PI/2-f,-Math.PI/2+f);ctx.closePath();ctx.fill();ctx.stroke();
    ctx.fillStyle=mint;ctx.strokeStyle=ink;ctx.lineWidth=2.2;
    ctx.beginPath();ctx.moveTo(0,-12);ctx.lineTo(9,9);ctx.lineTo(0,5);ctx.lineTo(-9,9);ctx.closePath();ctx.fill();ctx.stroke();
    ctx.restore();
  }
  function setAerial(value){
    aerial=value;
    el('streets').setAttribute('aria-pressed',String(!value));
    el('ortho').setAttribute('aria-pressed',String(value));
    el('source').hidden=!value;
    change();
  }
  return {
    draw,focus,zoom,change,setAerial,
    switch:()=>setAerial(!aerial),
    all(){full=true;constrain();change();},
    pan(dx,dy){if(frame&&scale>minScale())focus([x-dx/scale,y-dy/scale]);},
    pick(u,v){
      if(!frame)return null;
      const found=points.find(p=>Math.hypot(p.u-u,p.v-v)<15);
      return found?{id:found.i}:{pt:frame.position(u,v)};
    }
  };
}

// The camera basis uses +X east, +Y up, +Z north. Godot's local Z runs south.
// Passing its projection as a 3x3 matrix also makes the maths testable off-screen.
const clamp=(v,lo,hi)=>Math.min(hi,Math.max(lo,v));
const rad=Math.PI/180;
function axes(yaw,pitch,vfov,aspect){
  const u=yaw*rad,v=pitch*rad,h=Math.tan(vfov*rad/2),w=h*aspect;
  const s=Math.sin(u),c=Math.cos(u),k=Math.cos(v),t=Math.sin(v);
  return [c*w,0,-s*w, -s*t*h,k*h,-c*t*h, s*k,t,c*k];
}
const vertexSource=`
attribute vec2 vertex;
varying vec2 plane;
void main(){
  plane=vertex;
  gl_Position=vec4(vertex,0.0,1.0);
}`;
const fragmentSource=`
precision highp float;
varying vec2 plane;
uniform mat3 rays;
uniform sampler2D face0;
uniform sampler2D face1;
uniform sampler2D face2;
uniform sampler2D face3;
uniform sampler2D face4;
uniform sampler2D face5;
void main(){
  vec3 d=rays*vec3(plane,1.0);
  vec3 a=abs(d);
  vec2 p;
  if(a.z>=max(a.x,a.y)){
    p=vec2(d.x,-d.y)*(.5/a.z);
    if(d.z>=0.0) gl_FragColor=texture2D(face0,.5+p);
    else gl_FragColor=texture2D(face2,.5+vec2(-p.x,p.y));
  } else if(a.x>=a.y){
    p=vec2(-d.z,-d.y)*(.5/a.x);
    if(d.x>=0.0) gl_FragColor=texture2D(face1,.5+p);
    else gl_FragColor=texture2D(face3,.5+vec2(-p.x,p.y));
  } else {
    p=vec2(d.x,d.z)*(.5/a.y);
    if(d.y>=0.0) gl_FragColor=texture2D(face4,.5+p);
    else gl_FragColor=texture2D(face5,.5+vec2(p.x,-p.y));
  }
}`;
function gpuCamera(surface){
  const gl=surface.getContext('webgl',{alpha:false,depth:false,stencil:false,antialias:false});
  if(!gl) return null;
  const program=gl.createProgram();
  for(const [type,src] of [[gl.VERTEX_SHADER,vertexSource],[gl.FRAGMENT_SHADER,fragmentSource]]){
    const sh=gl.createShader(type);
    gl.shaderSource(sh,src);
    gl.compileShader(sh);
    if(!gl.getShaderParameter(sh,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(sh));
    gl.attachShader(program,sh);
    gl.deleteShader(sh);
  }
  gl.linkProgram(program);
  if(!gl.getProgramParameter(program,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(program));
  gl.useProgram(program);
  gl.bindBuffer(gl.ARRAY_BUFFER,gl.createBuffer());
  gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),gl.STATIC_DRAW);
  const a=gl.getAttribLocation(program,'vertex');
  gl.vertexAttribPointer(a,2,gl.FLOAT,false,0,0);
  gl.enableVertexAttribArray(a);
  const mat=gl.getUniformLocation(program,'rays');
  for(let i=0;i<6;i++){
    gl.activeTexture(gl.TEXTURE0+i);
    gl.bindTexture(gl.TEXTURE_2D,gl.createTexture());
    for(const p of [gl.TEXTURE_WRAP_S,gl.TEXTURE_WRAP_T])gl.texParameteri(gl.TEXTURE_2D,p,gl.CLAMP_TO_EDGE);
    for(const p of [gl.TEXTURE_MIN_FILTER,gl.TEXTURE_MAG_FILTER])gl.texParameteri(gl.TEXTURE_2D,p,gl.LINEAR);
    gl.uniform1i(gl.getUniformLocation(program,'face'+i),i);
  }
  return {
    load(images){
      images.forEach((im,i)=>{
        gl.activeTexture(gl.TEXTURE0+i);
        gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,im);
      });
    },
    draw(view,w,h){
      const dpr=Math.min(window.devicePixelRatio||1,2,2880/w,2100/h);
      const width=Math.round(dpr*w),height=Math.round(dpr*h);
      if(surface.width!==width||surface.height!==height){
        surface.width=width;
        surface.height=height;
      }
      gl.viewport(0,0,width,height);
      gl.uniformMatrix3fv(mat,false,new Float32Array(axes(view.yaw,view.pitch,view.fov,w/h)));
      gl.drawArrays(gl.TRIANGLES,0,3);
    }
  };
}
// Fallback for laptops with WebGL disabled. Keep faces in the same N/E/S/W/up/down order.
function cssCamera(surface){
  surface.hidden=true;
  const box=el('fallback'),sides=el('sides');
  box.hidden=false;
  return {
    load(images){
      const turns=['Y(0deg)','Y(-90deg)','Y(180deg)','Y(90deg)','X(-90deg)','X(90deg)'];
      images.forEach((im,i)=>{
        im.alt='';
        im.style.transform='rotate'+turns[i]+' translateZ(-480px) scale(1.002)';
      });
      sides.replaceChildren(...images);
    },
    draw(view,w,h){
      const f=h/2/Math.tan(view.fov*rad/2);
      box.style.perspective=f+'px';
      sides.style.transform='translateZ('+f+'px) rotateX('+view.pitch+'deg) rotateY('+view.yaw+'deg)';
    }
  };
}
function configureCamera(){
  const surface=el('sphere');
  let renderer=null,photos=null;
  try {renderer=gpuCamera(surface);}catch(err){console.warn('Vista 3D mediante CSS',err.message);}
  function fallback(){
    renderer=cssCamera(surface);
    if(photos)renderer.load(photos);
    requestDraw();
  }
  if(!renderer)fallback();
  else surface.addEventListener('webglcontextlost',fallback,{once:true});
  return {
    show(images){
      photos=images;
      try{renderer.load(images);}catch{fallback();}
    },
    render(view){
      const {clientWidth:w,clientHeight:h}=el('viewer');
      if(photos&&w&&h)renderer.draw(view,w,h);
    }
  };
}

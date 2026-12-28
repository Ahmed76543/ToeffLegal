import * as T from './lib/three.module.min.js'
import {paintBike} from './finish.js'
import {GLTFLoader} from './lib/GLTFLoader.js'
// Radiance RGBE, equirectangular 1K scanlines from Studio Small 09 (Poly Haven, CC0).
// Decode the one supported local format directly into a half-float texture.
async function studioMap(){
  const response=await fetch(new URL('./studio_small_09_1k.hdr',import.meta.url))
  if(!response.ok)throw Error('HDR')
  const data=new Uint8Array(await response.arrayBuffer())
  const header=new TextDecoder().decode(data.subarray(0,200))
  const match=/^#\?RADIANCE\nFORMAT=32-bit_rle_rgbe\n\n-Y 512 \+X 1024\n/.exec(header)
  if(!match)throw Error('RGBE')
  const w=1024,h=512,line=new Uint8Array(w*4),pixels=new Uint16Array(w*h*4)
  const half=T.DataUtils.toHalfFloat
  let offset=match[0].length,out=0
  for(let y=0;y<h;y++){
    if(data[offset]!==2||data[offset+1]!==2||data[offset+2]!==4||data[offset+3]!==0)throw Error('HDR row')
    offset+=4
    for(let i=0;i<w*4;){
      const code=data[offset++],count=code>128?code-128:code
      if(!count||i+count>w*4||offset>=data.length)throw Error('HDR data')
      if(code>128)line.fill(data[offset++],i,i+count)
      else{line.set(data.subarray(offset,offset+count),i);offset+=count}
      i+=count
    }
    for(let x=0;x<w;x++){
      const scale=2**(line[3*w+x]-136)
      for(let c=0;c<3;c++)pixels[out++]=half(Math.min(72,line[c*w+x]*scale*(.85+c*.118)))
      pixels[out++]=15360
    }
  }
  const hdr=new T.DataTexture(pixels,w,h,T.RGBAFormat,T.HalfFloatType)
  hdr.mapping=T.EquirectangularReflectionMapping
  hdr.minFilter=hdr.magFilter=T.LinearFilter
  hdr.flipY=true
  hdr.needsUpdate=true
  return hdr
}

// Small-scale surface variation stays anchored to the mesh when the camera orbits.
const surfaces={
  saddle:[.092,.048,840],rubber:[.20,.082,730],tread:[.13,.05,690],vinyl:[.18,.068,850],
  casting:[.125,.043,860],iron:[.113,.045,1000],cover:[.11,.038,940],trim:[.1,.054,1080],
  brushed:[.08,.032,1270],alloy:[.095,.038,1220],titanium:[.08,.04,890],bronze:[.09,.048,830],
  graphite:[.065,.014,1500],fairing:[.065,.014,1500],rim:[.03,.009,1480]
}
function detail(node){
  const m=node.material
  if(m.name==='lcd'||m.name==='lens')m.roughness=.16
  node.castShadow=true;node.receiveShadow=true
  if(!node.geometry.hasAttribute('color'))return
  const grain=surfaces[m.name]||[0,0,950]
  m.onBeforeCompile=shader=>{
    shader.uniforms.surfaceProfile={value:new T.Vector3(...grain)}
    shader.vertexShader='varying vec3 grainPoint;\n'+shader.vertexShader.replace(
      '#include <begin_vertex>','#include <begin_vertex>\ngrainPoint=position*1.4;')
    shader.fragmentShader=`
      varying vec3 grainPoint;
      uniform vec3 surfaceProfile;
      vec3 granule(vec3 p) {
        p=fract(p*vec3(.1031,.1030,.0973));
        p+=dot(p,p.yxz+33.33);
        return fract((p.xxy+p.yxx)*p.zyx)-.5;
      }
    `+shader.fragmentShader
      .replace('#include <color_fragment>', 'diffuseColor.rgb *= mix(vec3(1.),vColor.rgb,.24);')
      .replace('#include <roughnessmap_fragment>', `
        #include <roughnessmap_fragment>
        vec3 coord=grainPoint*surfaceProfile.z;
        vec3 g=granule(floor(coord))*.76+granule(floor(coord*.46))*.44;
        float grainFade=1./(1.+.18*length(fwidth(coord)));
        roughnessFactor=clamp(roughnessFactor+surfaceProfile.x*g.x*grainFade,.055,1.);
        diffuseColor.rgb*=1.+surfaceProfile.x*g.y*grainFade;
      `)
      .replace('#include <normal_fragment_maps>', `
        #include <normal_fragment_maps>
        normal=normalize(normal+mat3(viewMatrix)*g*grainFade*surfaceProfile.y);
      `)
      .replace('#include <opaque_fragment>', `
        outgoingLight*=mix(vec3(1.),vColor.rgb,.86);
        #include <opaque_fragment>
      `)
  }
}

function lightbox(){
  const room=new T.Scene()
  room.background=new T.Color(.095,.11,.15)
  function panel(x,y,z,w,h,strength,r=1,g=1,b=1) {
    const m=new T.MeshBasicMaterial({color:new T.Color(strength*r,strength*g,strength*b),side:T.DoubleSide})
    const plane=new T.Mesh(new T.PlaneGeometry(w,h),m)
    plane.position.set(x,y,z)
    plane.lookAt(0,0,0)
    room.add(plane)
  }
  panel(0,3,-.4,4.7,2,6.6,.96,.97,1)
  panel(-3,2,2,1.3,4,5.6,1,.96,.94)
  panel(3.4,1,2.2,1,3.6,4,.84,.89,1)
  panel(-2,1,-3.5,4,1.6,7.5,.42,.60,1)
  panel(2,.7,-2.9,1.4,4.2,4.7,.82,.86,1)
  panel(.4,-2,1,4.6,1.2,1.2)
  panel(.5,-.2,3.8,4.2,.27,1.38,.8,.87,1)
  return room
}

import {equip} from './accessories.js'

// Target, orbit angle, elevation and magnification for the three chapters.
const frames = [
  [0,.633,0,2.53,.205,.982],
  [.32,.972,.09,1.05,.26,2.08],
  [-.24,.373,.10,-.51,.148,1.61]
]
const positions = {
  exhaust:[-.23,.294,.18,-.36,.12,1.83], mirror:[.27,1.10,.11,.94,.19,2.12],
  plate:[-.8,.763,.046,-1.05,.11,2.23], rear:[-.586,.864,0,-.72,.33,1.98],
  luggage:[-.35,.92,.04,-.45,.38,1.54], face:[.496,.826,.065,1.21,.11,2.14],
  engine:[.008,.424,.099,.32,.13,2.16], front:[.641,.381,.053,.53,.085,2.03],
  back:[-.62,.321,.086,-.28,.18,2.18], left:[-.55,.352,-.1,-2.84,.187,1.93],
  bar:[.24,1.023,.20,.06,.38,2.68], tank:[.086,.98,0,-.53,.5,2.07],
  seat:[-.395,.843,.03,-.46,.42,2.04], peg:[-.343,.458,.164,-.51,.19,2.05]
}
const labels=[
 ['auspuff','Auspuff',-.16,.21,.16],['spiegel','Spiegel',.27,1.22,.36],
 ['gepaeck','Gepäck',-.66,.92,.06],['bremse','Bremsen',.755,.26,.105],
 ['sturz','Sturzschutz',.07,.55,.19],['windschild','Windschild',.55,.86,.118]
]
function focus(item) {
  if(!item)return
  if(/Left|left/.test(item.variant))return [-.51,.788,-.1,-2.51,.26,1.77]
  const groups={
    rear:'rearSignal tailLight passengerPegs',luggage:'rearRack sideRack sideBag',
    face:'screen frontSignal dayLight frontWing sideWing radiatorGuard',back:'rearDisc rearSlider rearFender lowering stand',
    bar:'levers grip handGuard riser reservoir handlebar dashFilm',front:'frontFender forkSeal frontSlider brakePads bearing',
    left:'standFoot chain',tank:'tankRing tankBag airFilter',peg:'riderPegs',seat:'seatCover',engine:'frameSlider crashBar bellyPan engineGuard clutch drainPlug'
  }
  return positions[item.slot]||positions[Object.keys(groups).find(k=>groups[k].split(' ').includes(item.slot))]||positions.engine
}
const clamp=(x,a,b)=>Math.min(b,Math.max(a,x))
const mix=(a,b,k)=>a.map((v,i)=>v+(b[i]-v)*k)
function contact(scene) {
  const canvas=document.createElement('canvas')
  canvas.width=512;canvas.height=256
  const c=canvas.getContext('2d')
  function shade(x,y,w,h,opacity){
    c.save(); c.translate(x,y); c.scale(w,h)
    const g=c.createRadialGradient(0,0,0,0,0,1)
    g.addColorStop(0,'rgba(0,0,0,'+opacity+')');g.addColorStop(.39,'rgba(0,0,0,'+opacity*.66+')');g.addColorStop(1,'rgba(0,0,0,0)')
    c.fillStyle=g;c.fillRect(-1,-1,2,2);c.restore()
  }
  shade(251,120,244,98,.19);shade(250,128,202,58,.27)
  for(const x of [142,370]){
    shade(x,128,54,25,.49);shade(x,128,29,17,1);shade(x,128,18,9,1)
  }
  const m=new T.MeshBasicMaterial({transparent:true,map:new T.CanvasTexture(canvas),depthWrite:false})
  const plane=new T.Mesh(new T.PlaneGeometry(3.2,1.6),m)
  plane.rotation.x=-Math.PI/2;plane.position.y=-.002;scene.add(plane)
}
export async function createViewer(view,choose,turn){
  const reduced=matchMedia('(prefers-reduced-motion: reduce)')
  const canvas=document.createElement('canvas')
  const context=canvas.getContext('webgl2',{alpha:true,antialias:true,powerPreference:'high-performance'})
  if(!context)throw Error('WebGL 2')
  const files={mobile:'mt09-mobile.glb',high:'mt09.glb',ultra:'mt09-ultra.glb'}
  const compact=navigator.connection?.saveData||matchMedia('(max-width: 760px)').matches
  let level=compact?'mobile':'high',pending=false,paint='Midnight Cyan',fitted=[]
  async function loadBike(key){
    const asset=await new GLTFLoader().loadAsync(new URL(files[key],import.meta.url).href)
    const root=asset.scene
    root.traverse(node=>{if(node.isMesh)detail(node)})
    return root
  }
  const gltf=loadBike(level)
  const environment=studioMap().catch(()=>null)
  const renderer=new T.WebGLRenderer({canvas,context,antialias:true,alpha:true})
  renderer.toneMapping=T.NeutralToneMapping
  renderer.toneMappingExposure=1.21
  renderer.shadowMap.enabled=true
  renderer.shadowMap.type=T.PCFShadowMap
  renderer.shadowMap.autoUpdate=false
  renderer.shadowMap.needsUpdate=true
  const scene=new T.Scene(),camera=new T.PerspectiveCamera(20,1,.04,22)
  const pmrem=new T.PMREMGenerator(renderer)
  const [hdr,initialBike]=await Promise.all([environment,gltf])
  if(hdr){
    scene.environment=pmrem.fromEquirectangular(hdr).texture
    scene.environmentRotation.y=.58
    scene.environmentIntensity=1.15
    hdr.dispose()
  }else{
    const room=lightbox()
    scene.environment=pmrem.fromScene(room,.025).texture
    scene.environmentIntensity=1.1
    room.children.forEach(p=>{p.material.dispose();p.geometry.dispose()})
  }
  pmrem.dispose()
  function light(c,x,y,z,intensity){
    const lamp=new T.DirectionalLight(c,intensity)
    lamp.position.set(x,y,z)
    lamp.target.position.set(0,.58,0)
    scene.add(lamp,lamp.target)
    return lamp
  }
  const key=light(0xfff9ef,2.5,4,1.6,1.16)
  key.castShadow=true
  key.shadow.mapSize.set(1024,1024)
  Object.assign(key.shadow.camera,{left:-1.24,right:1.24,top:1.24,bottom:-1.24,near:.4,far:8})
  key.shadow.camera.updateProjectionMatrix()
  key.shadow.bias=-.00017
  key.shadow.normalBias=.003
  key.shadow.radius=3
  light(0xe2ebff,-2,2.1,-3,1.04)
  light(0xf4f7ff,2,1.9,-2,.45)
  scene.add(new T.HemisphereLight(0xf2f6ff,0xe9dfd6,.31))
  light(0xf4fbff,1.25,1.3,-3.8,.78)
  contact(scene)
  let bike=initialBike
  paintBike(bike,paint)
  function release(root){
    equip(root,[])
    const textures=new Set(),materials=new Set()
    root.traverse(node=>{
      if(!node.isMesh)return
      node.geometry.dispose()
      materials.add(node.material)
    })
    for(const material of materials){
      for(const x of Object.values(material))if(x?.isTexture)textures.add(x)
      material.dispose()
    }
    for(const texture of textures){
      texture.dispose()
      texture.image?.close?.()
    }
  }
  scene.add(bike)
  view.prepend(canvas)
  const markers=view.querySelector('#markers')
  const pins=labels.map(([id,name,x,y,z])=>{
    const btn=document.createElement('button')
    btn.textContent=name;btn.type='button'
    btn.addEventListener('click',()=>choose(id))
    markers.append(btn)
    return [btn,new T.Vector3(x,y,z)]
  })
  let motion=0,endMotion=0,on=true,raf=0,progress=0,angle=0,tilt=0,zoom=1,selected=null,showPins=false
  let exhaustSide=false
  let prevTime=0,fullRatio=1,slow=false,continuing=false,drag=null,state=[0,.65,0,2.18,.20,.916],first=true
  function destination(){
    const i=progress<1?0:1
    const u=clamp((progress-i-.06)/.86,0,1)
    const base=exhaustSide&&i===0?[0,.61,0,.28,.16,1]:frames[i]
    const a=focus(selected)||mix(base,frames[i+1],u*u*(3-2*u))
    const sweep=selected||reduced.matches?0:Math.sin(u*Math.PI)**2
    return [...a.slice(0,3),a[3]+angle+sweep*(i ? .27 : -.34),clamp(a[4]+tilt+sweep*.225,.055,1.25),a[5]*zoom]
  }
  function draw(t){
    raf=0
    if(!on||document.hidden||!view.clientWidth)return
    const goal=destination()
    const elapsed=continuing?clamp(t-prevTime,4,850):16
    if(continuing&&elapsed>42)slow=true
    prevTime=t
    const speed=reduced.matches||elapsed>115?1:1-Math.exp(-elapsed/(drag?39:108))
    state=mix(state,goal,speed)
    const settled=state.every((v,i)=>Math.abs(v-goal[i])<.00035)
    continuing=!settled
    // Input takes priority. Refine the still after the last gesture, once.
    const ratio=motion||!settled?Math.min(fullRatio,slow ? .63 : 1.08):fullRatio
    if(renderer.getPixelRatio()!==ratio)renderer.setPixelRatio(ratio)
    if(settled)state=goal
    const [x,y,z,yaw,pitch,magnification]=state
    const fade=clamp((magnification-1.03)*3,.18,1)
    canvas.style.maskImage=fade>0?'linear-gradient(90deg,transparent 0%,black '+(fade*16)+'%,black '+(100-fade*14)+'%,transparent),linear-gradient(0deg,transparent 0%,black '+(fade*18)+'%,black '+(100-fade*16)+'%,transparent)':'none'
    canvas.style.maskComposite='intersect'
    const target=new T.Vector3(x,y,z)
    const d=Math.max(1.574,2.19/camera.aspect)/(2*Math.tan(camera.fov*Math.PI/360))
    camera.position.setFromSphericalCoords(d,Math.PI/2-pitch,yaw).add(target)
    camera.lookAt(target)
    camera.zoom=magnification
    camera.updateProjectionMatrix()
    renderer.render(scene,camera)
    if(showPins)for(const [btn,point] of pins){
      const p=point.clone().project(camera)
      btn.hidden=Math.abs(p.x)>.93||Math.abs(p.y)>.93
      btn.style.left=(p.x+1)*50+'%';btn.style.top=(1-p.y)*50+'%'
    }
    if(first){first=false;view.closest('.garage').classList.add('ready')}
    if(!settled)invalidate()
  }
  function interactive(){
    motion=1
    clearTimeout(endMotion)
    endMotion=setTimeout(()=>{motion=0;invalidate()},185)
    invalidate()
  }
  function invalidate(){if(!raf&&on&&!document.hidden)raf=requestAnimationFrame(draw)}
  const resize=new ResizeObserver(()=>{
    const w=view.clientWidth,h=view.clientHeight
    if(w<1||h<1)return
    camera.aspect=w/h
    fullRatio=Math.min(Math.max(devicePixelRatio,1.36),2,Math.sqrt(1690000/(w*h)))
    renderer.setSize(w,h,false);invalidate()
  })
  resize.observe(view)
  new IntersectionObserver(([entry])=>{on=entry.isIntersecting;invalidate()},{rootMargin:'50px'}).observe(view)
  document.addEventListener('visibilitychange',invalidate)
  canvas.addEventListener('webglcontextlost',()=>{view.closest('.garage').classList.remove('ready');first=true})
  canvas.addEventListener('webglcontextrestored',invalidate)
  view.addEventListener('pointerdown',e=>{
    if(e.target.closest('button')||e.button!==0)return
    drag={x:e.clientX,y:e.clientY,angle,tilt,id:e.pointerId}
    view.setPointerCapture(e.pointerId)
  })
  view.addEventListener('pointermove',e=>{
    if(!drag||e.pointerId!==drag.id)return
    const dx=e.clientX-drag.x
    if(Math.abs(dx)>18&&!drag.moved){drag.moved=true;turn()}
    angle=drag.angle-dx/view.clientWidth*5.5
    tilt=clamp(drag.tilt+(e.clientY-drag.y)/view.clientHeight*1.35,-.35,1)
    interactive()
  })
  view.addEventListener('lostpointercapture',()=>{drag=null})
  view.addEventListener('keydown',e=>{
    if(e.key==='ArrowRight'||e.key==='ArrowLeft'){angle+=(e.key==='ArrowRight'?-1:1)*.42;turn();invalidate();e.preventDefault()}
  })
  return {
    get level(){return level},
    setPaint(name){
      if(!name||name===paint)return
      paintBike(bike,name)
      paint=name
      invalidate()
    },
    async quality(key){
      if(pending||key===level||!Object.hasOwn(files,key))return
      pending=true
      try{
        const next=await loadBike(key)
        paintBike(next,paint)
        equip(next,fitted)
        scene.remove(bike)
        const old=bike
        bike=next
        scene.add(bike)
        level=key
        renderer.shadowMap.needsUpdate=true
        invalidate()
        release(old)
      }finally{pending=false}
    },
    update(items){
      fitted=items
      exhaustSide=items.some(item=>item.slot==='exhaust')
      equip(bike,items)
      renderer.shadowMap.needsUpdate=true
      invalidate()
    },
    show(p,item,reset=false){
      if(!reset&&item===selected&&progress===p)return
      if(reset||item!==selected){angle=tilt=0;zoom=1}
      progress=p;selected=item;interactive()
    },
    zoom(amount){zoom=clamp(zoom*amount,.7,2.7);invalidate()},
    pins(value){markers.hidden=!value;showPins=value;invalidate()},
    reset(){angle=tilt=0;zoom=1;invalidate()}
  }
}

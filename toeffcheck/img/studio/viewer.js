import * as T from './lib/three.module.min.js'
import {GLTFLoader} from './lib/GLTFLoader.js'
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
  [0,.633,0,2.51,.178,1],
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
  shade(251,120,244,102,.26);shade(250,128,202,58,.39)
  for(const x of [142,370]){
    shade(x,128,64,33,.57);shade(x,128,29,17,1);shade(x,128,18,9,1)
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
  const gltf=new GLTFLoader().loadAsync(new URL('./mt09.glb',import.meta.url).href)
  const renderer=new T.WebGLRenderer({canvas,context,antialias:true,alpha:true})
  renderer.toneMapping=T.AgXToneMapping
  renderer.toneMappingExposure=1.15
  const scene=new T.Scene(),camera=new T.PerspectiveCamera(17,1,.04,22)
  const room=lightbox(),pmrem=new T.PMREMGenerator(renderer)
  scene.environment=pmrem.fromScene(room,.025).texture
  scene.environmentIntensity=.83
  room.children.forEach(p=>{p.material.dispose();p.geometry.dispose()});pmrem.dispose()
  function light(c,x,y,z,intensity){
    const lamp=new T.DirectionalLight(c,intensity)
    lamp.position.set(x,y,z)
    scene.add(lamp)
  }
  light(0xf0f5ff,1,3,3,.54)
  light(0x8caeff,-2,2,-2,1.65)
  light(0xfff5e9,3,1,-1,.7)
  scene.add(new T.HemisphereLight(0xe1e9ff,0x747d9a,.32))
  contact(scene)
  const bike=(await gltf).scene
  bike.traverse(node=>{
    if(!node.isMesh)return
    const mat=node.material
    if(node.geometry.hasAttribute('color')){
      mat.onBeforeCompile=shader=>{
        shader.fragmentShader=shader.fragmentShader.replace('#include <opaque_fragment>',
          'outgoingLight *= mix(vec3(1.), vColor.rgb, .57);\n#include <opaque_fragment>')
      }
    }
  })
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
  let on=true,raf=0,progress=0,angle=0,tilt=0,zoom=1,selected=null,showPins=false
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
    if(continuing&&elapsed>43)slow=true
    prevTime=t
    const speed=reduced.matches||elapsed>115?1:1-Math.exp(-elapsed/(drag?39:108))
    state=mix(state,goal,speed)
    const settled=state.every((v,i)=>Math.abs(v-goal[i])<.00035)
    continuing=!settled
    const ratio=slow&&!settled?Math.min(fullRatio,.73):fullRatio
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
  function invalidate(){if(!raf&&on&&!document.hidden)raf=requestAnimationFrame(draw)}
  const resize=new ResizeObserver(()=>{
    const w=view.clientWidth,h=view.clientHeight
    if(w<1||h<1)return
    camera.aspect=w/h
    fullRatio=Math.min(Math.max(devicePixelRatio,1.14),2,Math.sqrt(1510000/(w*h)))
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
    invalidate()
  })
  view.addEventListener('lostpointercapture',()=>{drag=null})
  view.addEventListener('keydown',e=>{
    if(e.key==='ArrowRight'||e.key==='ArrowLeft'){angle+=(e.key==='ArrowRight'?-1:1)*.42;turn();invalidate();e.preventDefault()}
  })
  return {
    update(items){
      exhaustSide=items.some(item=>item.slot==='exhaust')
      equip(bike,items)
      invalidate()
    },
    show(p,item,reset=false){
      if(!reset&&item===selected&&progress===p)return
      if(reset||item!==selected){angle=tilt=0;zoom=1}
      progress=p;selected=item;invalidate()
    },
    zoom(amount){zoom=clamp(zoom*amount,.7,2.7);invalidate()},
    pins(value){markers.hidden=!value;showPins=value;invalidate()},
    reset(){angle=tilt=0;zoom=1;invalidate()}
  }
}

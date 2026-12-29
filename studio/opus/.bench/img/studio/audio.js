// Passform uses local field recordings. No synthesis, pitch shifts or loops.
// Source recordings, cuts and CC0 notices are in studio/TON.md.
const files={
  ignition:'key-in.wav',release:'key-turn.wav',shift:'shift.wav',
  ratchet:'ratchet.wav',tick:'lever-on.wav',back:'lever-off.wav',engine:'mt09-pass.mp3'
}
const actions={
  on:['ignition',.34],add:['shift',.47],remove:['release',.29],
  filter:['ratchet',.32],bike:['shift',.31],save:['release',.28],
  move:['back',.21],open:['tick',.19],turn:['back',.18]
}
let session,engine,animation
const buffers=new Map()
async function read(ctx,name){
  if(!buffers.has(name)){
    const url=new URL('./sound/'+files[name],import.meta.url)
    const loading=fetch(url).then(response=>{
      if(!response.ok)throw Error('Tondatei fehlt')
      return response.arrayBuffer()
    }).then(bytes=>ctx.decodeAudioData(bytes))
    buffers.set(name,loading)
    loading.catch(()=>buffers.delete(name))
  }
  return buffers.get(name)
}
function stopCurrent(){
  const entry=engine
  if(!entry)return
  engine=null
  cancelAnimationFrame(animation)
  entry.source.onended=null
  entry.source.stop()
  entry.source.disconnect()
  entry.report(false,0)
}
function play(ctx,buffer,volume,delay=0){
  const source=ctx.createBufferSource(),level=ctx.createGain()
  level.gain.value=volume
  source.buffer=buffer
  source.connect(level).connect(ctx.destination)
  source.onended=()=>source.disconnect()
  source.start(ctx.currentTime+delay)
  return source
}
export function stopEngine(){
  stopCurrent()
}
export function flyby(report,delay=0){
  if(engine){stopCurrent();return}
  const current=session
  if(!current||document.hidden)return
  const buffer=current.bank.get('engine')
  if(!buffer)return
  const ctx=current.ctx,start=ctx.currentTime+delay
  const source=play(ctx,buffer,.95,delay)
  engine={source,report}
  source.onended=()=>{
    if(source!==engine?.source)return
    cancelAnimationFrame(animation)
    source.disconnect()
    engine=null
    report(false,0)
  }
  const frame=()=>{
    if(source!==engine?.source)return
    report(true,Math.max(0,Math.min(1,(ctx.currentTime-start)/buffer.duration)))
    animation=requestAnimationFrame(frame)
  }
  frame()
}
export async function setSound(on){
  stopCurrent()
  const previous=session
  session=null
  previous?.ctx.close().catch(()=>{})
  const Audio=window.AudioContext||window.webkitAudioContext
  if(!on||!Audio)return false
  let entry
  try{
    const ctx=new Audio({latencyHint:'interactive'})
    session=entry={ctx,bank:new Map(),last:-1}
    await ctx.resume()
    await Promise.all(Object.keys(files).map(async name=>entry.bank.set(name,await read(ctx,name))))
    if(entry!==session||ctx.state!=='running')throw Error('Audio interrupted')
    return true
  }catch{
    if(session===entry){
      entry?.ctx.close().catch(()=>{})
      session=null
    }
    return false
  }
}
export function cue(action){
  const s=session
  if(!s||s.ctx.state!=='running'||document.hidden||!actions[action])return
  if(s.ctx.currentTime-s.last<.11)return
  const [name,volume]=actions[action]
  if(!s.bank.has(name))return
  s.last=s.ctx.currentTime
  play(s.ctx,s.bank.get(name),volume*(engine?.source ? .52 : 1))
}
document.addEventListener('visibilitychange',()=>{if(document.hidden)stopCurrent()})
window.addEventListener('pagehide',stopCurrent)

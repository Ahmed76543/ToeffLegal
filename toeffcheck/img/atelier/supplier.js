// The store uses article-specific supplier images only. Failed links remain identifiable.
export const photoUrl=p=>{
  try{
    const url=new URL(p.img)
    const path=decodeURIComponent(url.href).replace(/[+_. -]/g,'')
    return url.protocol==='https:'&&!/remix|imagegeneration|chatgpt|midjourney|dalle[23]|aigenerated|placeholder|noimage/i.test(path)?url.href:''
  }catch{return ''}
}
// Limit requests to the Swiss Motea server even when filters change quickly.
const pendingPhotos=new Set(),usedPhotos=new Set()
let nextFetch=0,photoTimer,activePhotos=0
function takePhoto(){
  clearTimeout(photoTimer)
  if(activePhotos>=3)return
  for(const img of pendingPhotos){
    if(!img.isConnected){pendingPhotos.delete(img);continue}
    const delay=nextFetch-Date.now()
    if(delay>0){photoTimer=setTimeout(takePhoto,delay);return}
    pendingPhotos.delete(img)
    activePhotos++;nextFetch=Date.now()+1550
    const done=()=>{activePhotos--;takePhoto()}
    img.addEventListener('load',done,{once:true})
    img.addEventListener('error',done,{once:true})
    img.src=img.dataset.src
    if(pendingPhotos.size)photoTimer=setTimeout(takePhoto,1550)
    return
  }
}
const photos=new IntersectionObserver(entries=>{
  for(const {isIntersecting,target:img} of entries){
    if(!isIntersecting){pendingPhotos.delete(img);continue}
    if(!img.isConnected||img.hasAttribute('src'))continue
    const src=img.dataset.src
    if(new URL(src).hostname==='www.motea-shop.ch'&&!usedPhotos.has(src)){
      pendingPhotos.add(img);takePhoto()
    }else img.src=src
  }
},{rootMargin:'140px'})
function watchPhotos(){
  photos.disconnect()
  pendingPhotos.clear()
  for(const img of document.querySelectorAll('.asset img[data-src]:not([src])'))photos.observe(img)
}
new MutationObserver(changes=>{
  if(changes.some(c=>[...c.addedNodes,...c.removedNodes].some(n=>n.nodeType===1&&(n.matches('.asset')||n.querySelector('.asset')))))watchPhotos()
}).observe(document.body,{childList:true,subtree:true})
function togglePhoto(img){
  const expanded=img.parentElement.classList.toggle('expandedPhoto')
  img.setAttribute('aria-expanded',expanded)
  img.title=expanded?'Foto verkleinern':'Foto vergrössern'
}
document.addEventListener('click',e=>{
  if(e.target.matches?.('#drawer .visual .asset.loaded img'))togglePhoto(e.target)
})
document.addEventListener('keydown',e=>{
  if(e.target.matches?.('#drawer .visual .asset.loaded img')&&[' ','Enter'].includes(e.key)){
    e.preventDefault();togglePhoto(e.target)
  }
})
document.addEventListener('load',e=>{
  const img=e.target
  if(!img.matches?.('.asset img'))return
  photos.unobserve(img)
  if(img.naturalWidth<48||img.naturalHeight<48){img.parentElement.classList.add('unavailable');img.hidden=true;return}
  usedPhotos.add(img.dataset.src)
  if(img.closest('#drawer .visual')){
    img.tabIndex=0;img.setAttribute('role','button');img.setAttribute('aria-expanded','false')
    img.title='Foto vergrössern'
  }
  img.parentElement.classList.add('loaded')
},true)
document.addEventListener('error',e=>{
  const img=e.target
  if(!img.matches?.('.asset img'))return
  photos.unobserve(img)
  img.hidden=true
  img.parentElement.classList.add('unavailable')
},true)

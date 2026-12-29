// The store uses article-specific supplier images only. Failed links remain identifiable.
export const photoUrl=p=>{
  try{
    const url=new URL(p.img)
    const path=decodeURIComponent(url.href).replace(/[+_. -]/g,'')
    return url.protocol==='https:'&&!/remix|imagegeneration|chatgpt|midjourney|dalle[23]|aigenerated|placeholder|noimage/i.test(path)?url.href:''
  }catch{return ''}
}

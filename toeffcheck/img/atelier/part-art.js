import {photoUrl} from './supplier.js'

// Existing category documents call partArt() with the category slug.
// Populate cards only when a product can be identified unambiguously.
export function partArt(category){
  const cover=document.querySelector('[data-part]')
  if(!cover)return ''
  fillCategory(category,cover).catch(()=>{cover.hidden=true})
  return ''
}
const canonical=url=>url?.replace('://www.', '://').replace(/\/$/,'')
const norm=s=>s.toLowerCase().normalize('NFKD').replace(/[^a-z0-9]/g,'')
async function fillCategory(category,cover){
  const read=async path=>{
    const response=await fetch(path)
    if(!response.ok)throw Error('Keine Modelldaten')
    return response.json()
  }
  const {models,byNumber}=await read('../img/atelier/model-ids.json')
  const slug=location.pathname.split('/').at(-2)
  const id=models[slug]
  if(!id||!Object.hasOwn(models,slug)){cover.hidden=true;return}
  const rows=(await read('../data/'+id+'.json')).filter(p=>p.c===category)
  let shown=false
  cover.hidden=true
  for(const card of document.querySelectorAll('li.product')){
    const title=card.querySelector('h3').textContent
    const brand=card.querySelector('.maker').textContent
    const url=card.querySelector('.offer a')?.getAttribute('href')
    const byBrand=rows.filter(p=>norm(p.br)===norm(brand))
    const linked=byBrand.filter(p=>canonical(p.url)===canonical(url))
    const named=(linked.length?linked:byBrand).filter(p=>
      norm(p.n)===norm(title)||norm(p.n+p.t.replace(/^Art\. /,''))===norm(title)||
      (title.startsWith(p.n+' (')&&p.t.includes(title.slice(p.n.length+2,-1)))
    )
    const coded=byBrand.filter(p=>{
      const code=p.t?.match(/(?:Art\. |^)([A-Z0-9][-A-Z0-9.]{4,})\b/)?.[1]
      return code&&title.includes('('+code+')')
    })
    const matches=linked.length===1?linked:coded.length===1?coded:named
    const supplier=new URL(url,location.href)
    const sku=supplier.searchParams.get('filter_article_number')
    let item=matches.length===1?matches[0]:null
    if(sku&&/^(www\.)?louis-moto\.ch$/.test(supplier.hostname)){
      item={img:byNumber[brand.toLowerCase()+'/'+sku]}
    }
    if(!item&&id==='duke390'&&brand==='Akrapovič'&&title.includes('(96005979100)')){
      item={img:'https://www.ktm-racing.sk/data/300x250/dealernet/products/96005979100.jpg'}
    }
    if(!item&&id==='duke390'&&title.includes('(PRN017155)')){
      item=byBrand.find(p=>p.img?.endsWith('-PRN017155.jpg'))
    }
    if(!item&&id==='t700'&&title==='Lenkerverlegung variabel (Ø 28,6 mm)'&&brand==='SW-Motech'){
      const info=document.createElement('small')
      info.textContent='Im Katalog ist die 28-mm-Ausführung abgebildet. Die Zuordnung zu 28,6 mm ist offen.'
      card.querySelector('h3').after(info)
    }
    const src=item&&photoUrl(item)
    if(!src)continue
    const box=document.createElement('div')
    box.className='asset'
    const img=new Image()
    img.alt=brand+' '+title
    img.referrerPolicy='no-referrer'
    img.decoding='async'
    img.dataset.src=src
    img.addEventListener('load',()=>{
      if(shown||img.naturalWidth<48||img.naturalHeight<48)return
      shown=true
      const hero=img.cloneNode()
      hero.removeAttribute('data-src')
      cover.firstElementChild.replaceChildren(hero)
      cover.querySelector('figcaption').textContent=brand+' · '+title
      cover.hidden=false
    },{once:true})
    box.append(img)
    card.prepend(box)
  }
}

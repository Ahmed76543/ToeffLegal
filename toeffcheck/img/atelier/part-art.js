// Hand-drawn technical illustrations for category navigation and missing photos.
// The silhouettes illustrate component families, never a specific manufacturer's SKU.
const metals = {
  steel: ['#737c88','#e4eaf0','#fff','#a9b2be','#565e6c','#c1cad3','#f2f5f8','#555d6a'],
  graphite: ['#222832','#69727d','#373f4c','#1f2530','#151922','#0c0f15','#343b47'],
  alloy: ['#a5aeba','#f7fbff','#bbc4ce','#7b8492','#e6ebf3'],
  titanium: ['#756958','#d2c4ac','#f2ecdf','#aca599','#756e65','#c2b8ae','#726c64'],
  blue: ['#163c89','#6c9bff','#3566e5','#1745a8','#10285e'],
  glass: ['#66798c','#b9cedd','#f7fbff','#e5eff7','#91a6b7'],
  smoked: ['#171d29','#56616f','#272e3b','#10131b'],
  edge: ['#c2c9d2','#353c47','#a4acb5','#252b35','#11151d'],
  rim: ['#fafcff','#909cac','#2f3743','#10141c'],
  copper: ['#5b3718','#b28350','#f9d198','#946339','#563414'],
  signal: ['#985218','#ffc463','#fff2ce','#ffa126','#7f3e0b'],
  red: ['#611b18','#fc7c6c','#a71e18','#410b09']
}
let sequence = 0
const ink='#10141c', voids='#0c0f15', rubber='#222832', shade='#414955', nickel='#a4afbc', paper='#f5f8fb'
const repeat=(n,fn)=>Array.from({length:n},(_,i)=>fn(i)).join('')
const angled=(n,fn,start=0)=>repeat(n,i=>group('rotate('+(start+i*360/n)+')',fn(i)))
const group=(transform,content)=>'<g transform="'+transform+'">'+content+'</g>'
const at=(x,y,t,content)=>group('translate('+x+' '+y+') rotate('+t+')',content)
const xy=(x,y,content)=>group('translate('+x+' '+y+')',content)
const ring=(radius,width,fill,stroke=ink)=>'<circle r="'+radius+'" stroke="'+stroke+'" stroke-width="'+width+'" fill="'+fill+'"/>'
const screw=(x,y,r=3.2)=>at(x,y,0,group('scale('+(r/4)+')',ring(4.5,.8,voids)+ring(3.8,.5,paper)+ring(3.2,.4,nickel,shade)+'<path d="M-1.1-2H1.1L2.2 0 1.1 2H-1.1L-2.2 0Z" fill="#242b33" stroke-width=".45"/>'))
const fillStops=a=>a.map((c,i)=>'<stop offset="'+(i/(a.length-1)).toFixed(3)+'" stop-color="'+c+'"/>').join('')
const pick=(name,list)=>list.findIndex(r=>r.test(name))
const num=(v,max)=>Math.abs(v)%max
function tools(id) {
  let defs=''
  const refs = new Map()
  function paint(m){
    if(!metals[m])return m
    if(!refs.has(m)){
      const direction=['edge','rim','smoked','glass','alloy'].includes(m)?'x2="77%" y2="100%"':'x2="0" y2="100%"'
      defs+='<linearGradient id="'+id+m+'" '+direction+'>'+fillStops(metals[m])+'</linearGradient>'
      refs.set(m,'url(#'+id+m+')')
    }
    return refs.get(m)
  }
  const attrs=(m,w,s)=>' fill="'+paint(m)+'" stroke="'+paint(s)+'" stroke-width="'+w+'"'
  const path=(d,m,w=1,s=ink,extra='')=>'<path d="'+d+'"'+attrs(m,w,s)+extra+'/>'
  const line=(d,s=ink,w=1,extra='')=>path(d,'none',w,s,extra)
  const rect=(x,y,width,height,r,m,w=1,s=ink)=>'<rect x="'+x+'" y="'+y+'" width="'+width+'" height="'+height+'" rx="'+r+'"'+attrs(m,w,s)+'/>'
  const ellipse=(x,y,rx,ry,m,w=1,s=ink)=>'<ellipse cx="'+x+'" cy="'+y+'" rx="'+rx+'" ry="'+ry+'"'+attrs(m,w,s)+'/>'
  const disk=(x,y,r,m,w=1,s=ink)=>ellipse(x,y,r,r,m,w,s)
  const hole=(x,y,r)=>disk(x,y,r,'rim',.7)+disk(x,y,r*.7,voids,.5,shade)
  const tube=(d,r=7,metal=false)=>line(d,ink,r+2)+line(d,metal?nickel:'#363e49',r)+xy(0,-r*.2,line(d,metal?paper:'#808a99',r*.28))+xy(0,r*.35,line(d,metal?shade:'#141921',r*.23))
  const wrap=(art,depth=140,width=87)=>{
    const blob='<radialGradient id="'+id+'shadow"><stop stop-color="#1b2030" stop-opacity=".19"/><stop offset="1" stop-color="#283140" stop-opacity="0"/></radialGradient>'
    return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 240 160" width="240" height="160" class="part-art" aria-hidden="true" focusable="false" stroke="#10141c" stroke-linecap="round" stroke-linejoin="round"><defs>'+blob+defs+'</defs>'+ellipse(120,depth,width,8,'url(#'+id+'shadow)',0)+art+'</svg>'
  }
  return {path,line,rect,ellipse,disk,hole,tube,wrap}
}

export function partArt(category, variant=0) {
  const {path:P,line:L,rect:R,ellipse:E,disk:C,hole:H,tube:T,wrap:draw}=tools('pfart'+(++sequence)+'-')
  const name=typeof variant==='string'?variant.toLowerCase():''
  const n=name?[...name].reduce((acc,c)=>(acc*31+c.charCodeAt(0))>>>0,0):Math.floor(Number(variant)||0)
  const choose=(tests,count)=>{
    const choice=pick(name,tests)
    return choice>=0?choice:num(n,count)
  }
  const collar=(x,y,w,h,m='steel')=>R(x,y,w,h,1,m,.7)+L('M'+(x+1)+' '+(y+1)+'v'+(h-2),'#fff',.6,' opacity=".58"')
  const rivetRow=(x,y,count,dx=0,dy=0,r=2)=>repeat(count,i=>screw(x+i*dx,y+i*dy,r))
  const fasteners=(radius,size,count,offset=0)=>angled(count,()=>screw(0,-radius,size),offset)
  const spokes=(outer,inner,width,count)=>angled(count,()=>P('M-'+width+'-'+inner+'L-'+(width*.56)+'-'+(outer-6)+'l-4-7h'+(width*1.12+8)+'l-4 7L'+width+'-'+inner+'Z','smoked',.75)+L('M-'+(width-1)+'-'+inner+'L-'+(width*.56-1)+'-'+(outer-6),'#7b8795',.75))
  switch(category){
    case 'auspuff': {
      const type=choose([/dsx/,/src/,/akra|racing/,/gp|short/,/cr-t|crt/,/irace|evo|arrow|titan/],6)
      const dark=/schwarz|carbon|black/.test(name)||(!/titan|edelstahl|inox/.test(name)&&type<2)
      const skin=dark?'graphite':/titan|bronze/.test(name)?'titanium':'steel'
      const wide=type===0||type===2||type===5, h=wide?29:24
      const body=type===0?'M-65-19L-52-28H46L60-21V20L44 27H-54L-65 19Z':type===2?'M-70-24L-58-32H52L65-22V18L51 26H-57L-70 21Z':'M-56-24H46Q60-22 63 0Q60 23 46 24H-56Z'
      const marks=wide?'M-58-16H53M-56 16H54':'M-46-17H52M-52 19H52'
      const band=x=>at(x,0,0,R(-3,-h,6,h*2,1.5,'steel',.8)+rivetRow(0,-h+6,3,0,h-6,2.15))
      const nose=type===0?'M-88-15L-82-24L-58-27V27L-80 21L-88 13Z':type===2?'M-96-18L-80-31H-62V27L-78 22L-89 17Z':'M-76-23H-51V23H-76Z'
      const x=type===2?-88:type===0?-83:-75
      const pipe=P('M38-15H66Q72-16 82-12L101-5V16L77 10L48 13Z','titanium')+
        L('M65-7Q73-8 80-6L100 0',paper,2)+at(89,3,18,collar(-1,-12,7,23,'titanium'))+
        E(101,6,4,11,'edge')+E(102,6,2.8,8,ink,.5)
      const hanger=P('M-5-21L8-39Q11-45 16-44H26Q31-44 30-37L25-24Z','alloy')+H(20,-37,4.2)
      const tip=P(nose,'smoked')+L('M'+(x+2)+'-17L-62-21','#bec6d0',1)+E(x,0,11,wide?21:23,'edge')+E(x-1,0,9,wide?17:19,'steel')+E(x-2,0,7.3,wide?14:16,voids,.7)+E(x-4,0,4.8,wide?12:14,'graphite',.7)+E(x-4,0,3.7,wide?10:12,voids,.5)
      const panel=P(type===5?'M-58-25L13-29L54-24L60 18L44 27H-58Z':body,skin,1.3)+L(marks,dark?'#868e99':paper,.9)+L('M-50-13H53',dark?'#adb6c2':paper,1.8,' opacity=".6"')+
        (type===0?P('M-54 15H47L42 25H-50Z','smoked',.6):'')+
        (type===2?L('M-54-25H45',paper,1.6):'')+
        (/carbon/.test(name)?repeat(26,i=>L('M'+(-48+i*3.5)+'-14l-7 26',nickel,.45,' opacity=".2"')):'')
      const cap=P('M43-23L49-27L66-15Q73 0 64 15L47 24L43 21Z','graphite')+L('M53-20L64-12',paper,.9)
      const clip=type===1?at(4,0,0,R(-4,-25,8,50,1,'blue')+screw(0,-19,2)):type===5?P('M-53-25L-42-26L-51 27L-61 24Z','edge')+screw(-50,-17,2.3)+screw(-54,18,2.3):band(-49)
      const tag=P('M-34-2H-11L-14 3H-37Z',dark?'blue':rubber,.6)+L('M-32-1H-17',paper,.6)
      const can=pipe+hanger+panel+cap+tip+clip+band(44)+tag
      if(type===4||type===3||type===2){
        const swept=type===2
        const bundle=repeat(3,i=>{
          const x=69-i*14, y=-40-i*7
          return T('M-3 28C'+(x-7)+' '+(28+i*5)+' '+(x+17)+' 18 '+x+' '+y,8.5,true)+
            at(x,y,-12,collar(-6,-4,12,11,'titanium')+R(-10,-4,20,4,.8,'edge',.7)+E(0,-5,5,2,ink))
        })
        const connector=T('M-10 26Q16 36 32 29',17,true)+at(11,30,1,collar(-4,-10,7,20,'titanium'))
        const shape=swept?'scale(.62 .73)':type===4?'scale(.54 .9)':'scale(.64 .87)'
        return draw(xy(129,80,bundle+connector+at(-45,1,swept?20:26,group(shape,can))),136,101)
      }
      return draw(at(114,79,type===5?17:type===1?27:22,group(type===1?'scale(.86 1)':'scale(1)',can)),136,99)
    }
    case 'spiegel': {
      const type=choose([/lenkerende|bar end|sport/,/rsx2|rund|round/,/rsx3|eckig/],3)
      const round=type===1
      const rim=round?'M-37 0A37 37 0 1 0 37 0A37 37 0 1 0-37 0Z':type===0?'M-48-15Q-49-24-38-25L24-26Q44-27 49-10L45 9Q42 18 26 21L-33 27Q-43 27-45 16Z':'M-53-19L-45-30L25-27L48-16L52 8L38 22L-33 25L-46 19Z'
      const glass=group('scale(.89 .84)',P(rim,'glass',1.6,'#2e3542'))+L('M-14-17L-26 10M-9-17L-21 10',paper,1.5,' opacity=".76"')
      const rod=type===0?T('M63-4L84 14Q90 21 87 33L82 47',9)+at(81,46,18,E(0,0,18,12,'edge')+E(0,0,12,8,ink)+screw(-15,1,2.8)+screw(14,0,2.8)):T('M47 7L104 44Q110 47 110 55V69',8)+L('M58 10L104 41','#9ba6b5',1)+collar(103,56,14,15,'graphite')+collar(102,68,16,6)+collar(106,74,8,10)+repeat(4,i=>L('M106 '+(76+2*i)+'l8-1',shade,.8))
      const join=at(48,4,26,collar(-8,-10,18,21,'graphite')+screw(-2,0,4.5))
      const front=xy(-4,-3,P(rim,'edge')+glass)
      return draw(at(type===0?97:91,type===0?73:61,-8,rod+(type===0?T('M40 2L67-3',9):'')+join+P(rim,'smoked',2)+front),138,81)
    }
    case 'blinker': {
      const round=/bullet|atto/.test(name)||!name&&num(n,2)===0
      const unit=()=>collar(-78,-6,37,12)+repeat(12,i=>L('M'+(-77+2*i)+'-6l-1 12',shade,.7))+
        P('M-56-10L-46-13L-38-9V10L-47 13L-56 10Z','edge')+collar(-41,-8,44,16,'graphite')+
        repeat(6,i=>collar(-36+i*4,-9,2.3,18,'graphite'))+
        (round?P('M-6-7Q7-23 22-24H42V24H22Q7 23-6 7Z','graphite')+E(42,0,17,24,'edge')+E(43,0,14.2,21,'graphite')+E(44,0,11.8,18,'signal')+E(45,0,7,12,'signal',.6,'#f7d89d')+repeat(3,i=>E(45,i*8-8,3,3.2,'#fff6d7',.8,'#cb8e3e')):P('M-11-7L4-16H60L76-5L66 8L10 15L-11 7Z','smoked')+P('M3-9L58-12L70-5L62 5L5 10Z','signal')+repeat(9,i=>R(8+i*6,-5,4,8,.7,'#fff2cd',.6,'#d39039'))+L('M8-9H57',paper,.9))
      return draw(at(122,80,-17,xy(19,-27,unit())+xy(-15,29,unit())),135)
    }
    case 'lenker': {
      if(/griff/.test(name)) {
        const grip=()=>R(-66,-15,127,30,4,'graphite')+collar(-68,-22,7,44,'graphite')+collar(51,-16,9,32,'steel')+E(60,0,8,16,'edge')+E(61,0,6.5,12,ink)+repeat(20,i=>L('M'+(-54+i*5)+'-12l3 12-3 12',voids,2))+repeat(3,i=>collar(-53+46*i,-15,4,30,'graphite'))
        return draw(at(120,79,-21,xy(20,-22,grip())+xy(-17,24,grip())))
      }
      const risers=/erhöhung|riser/.test(name)
      const clamp=()=>P('M-19 42V-16Q-19-22-12-22L12-24Q21-23 21-14V38L10 46Z','smoked')+P('M10-20L21-15V38L10 46Z','graphite')+R(-22,-15,32,55,5,'graphite')+C(-6,0,16,'edge')+H(-6,0,13)+L('M-22 0H10L21-6',ink,1.6)+screw(-17,-13,3)+screw(4,-14,3)+collar(-11,39,11,20)+repeat(6,i=>L('M-10 '+(42+i*3)+'l10-2',shade,.8))
      if(risers)return draw(at(120,63,-15,xy(40,-3,clamp())+xy(-35,-3,clamp())),135,66)
      return draw(at(120,77,-11,T('M-96-12L-61-7Q-55-6-51 0L-40 15Q-36 21-29 21H28Q36 21 39 15L51-4Q54-8 61-9L98-20',13)+R(-32,13,62,16,3,'graphite')+
        repeat(11,i=>L('M'+(-14+i*2.7)+' 15v'+(i%5?4:10),nickel,.8))+
        [-1,1].map(s=>group('scale('+s+' 1)',xy(0,s<0?1:0,at(79,s<0?-10:-14,s<0?-8:-16,collar(-16,-7,34,14,'graphite')+E(19,0,3.5,7,'edge')+E(19,0,2.3,5,ink)+L('M-13-4H14',nickel,.6))+collar(20,13,3,16,'blue')))).join('')),126,105)
    }

    case 'kennzeichen': {
      const x=/x-shape|tail tidy/.test(name)||num(n,3)===1
      const base=x?'M-76-35H-58L-13-12H13L58-35H76V-20L26 1L72 21V35H55L13 13H-13L-54 36H-72V21L-26 1L-76-20Z':'M-70-35H70L76-22L60-12H33L9 28V38H-9V28L-33-12H-60L-76-22Z'
      const holder=P(base,'smoked',1.6)+L('M-65-34H65',nickel,.6)+R(-26,-18,52,25,4,'graphite')+R(-16,-16,32,10,2,'steel')+screw(-20,-4,2.6)+screw(20,-4,2.6)
      const bracket=P('M-23-14L-48-47L-44-55H44L48-47L23-14Z','edge')+P('M-31-47H31L19-27H-19Z',voids)+rivetRow(-39,-48,2,78,0,3.7)
      const mount=()=>P('M62-26L80-36L94-28L92-19L68-16Z','graphite')+H(86,-26,3.8)
      const holes=R(43,-28,20,6,3,ink,.8,nickel)+R(-63,-28,20,6,3,ink,.8,nickel)+(x?R(-64,24,17,6,3,ink,.8,nickel)+R(47,24,17,6,3,ink,.8,nickel):R(-3,12,6,18,3,ink,.8,nickel))
      return draw(at(120,86,-12,group('skewX(-8)',bracket+mount()+group('scale(-1 1)',mount())+xy(1,4,P(base,voids))+holder+holes)),137)
    }
    case 'licht': {
      const red=/rück|brems|tail|atto/.test(name)
      if(red)return draw(at(120,77,-14,
        P('M-90-25L-21-30H49L81-17L86 10L48 30H-17L-78 5Z','graphite',1.8)+
        P('M-96-18L-28-23H42L76-11L81 16L43 36H-22L-83 11Z','edge')+
        P('M-89-15L-27-18H41L72-8L75 14L40 31H-21L-78 9Z','red')+
        repeat(14,i=>at(-72+10*i,i<6?-6+i*4:13-Math.max(0,i-11)*3,0,C(0,0,3.6,'red',.5,'#eaa')+C(0,0,1.6,'#ffdfce',0)))+
        L('M-69-9H37L64-3','#ffe8d4',1.8)+L('M-70-8L-23 10H33L64 2','#ffb499',2)),133)
      const beams=angled(6,()=>xy(0,-23,C(0,0,10,'steel')+C(0,0,7.5,'glass')+C(0,0,4,'#fcfdff',.7,nickel)))
      return draw(at(119,76,-16,P('M-25-41H28Q58-41 72-9V13Q58 41 28 41H-25Z','graphite')+collar(59,-21,17,42,'graphite')+
        repeat(6,i=>E(7*i,0,27,44-1.1*i,'graphite'))+P('M-14 38V59H45V38L33 41V49H-2V38Z','alloy')+H(17,54,3.3)+
        xy(-28,0,C(0,0,52,'smoked')+C(0,0,47,'edge')+C(0,0,42,'smoked')+C(0,0,36,'glass')+beams+C(0,0,11,'graphite')+C(0,0,8,'glass')+C(0,0,6,paper)+fasteners(46,2,8,22.5)+L('M-31-16Q-23-37 4-33','#fff',2.3,' opacity=".84"'))),141,79)
    }
    case 'hebel': {
      const long=/lang|brems|brake/.test(name)||num(n,3)
      const tail=long?80:59
      const lever=()=>P('M-95-7L-80-20L-58-17L-44-7H-31L-26 11L-52 16L-59 8H-85V3H-94Z','smoked')+
        P('M-90-7L-80-16L-62-14Q-52-13-53-4L-58 4L-73 2H-90Z','alloy')+H(-74,-7,6.3)+screw(-62,-5)+screw(-83,6,2.3)+
        P('M-49 0L-34-10L-14-9L10-1Q35 7 '+tail+'-7L'+(tail+5)+' 1Q33 20-6 12L-35 10L-48 13Z','graphite',1.2)+
        L('M-29-6L-14-5L8 2Q27 9 '+tail+'-4',nickel,1.2)+C(tail+2,-3,7.4,'smoked')+L('M'+(tail-1)+'-7l4-1',paper,.9)+
        C(-39,1,11,'edge')+C(-39,1,8,'blue')+screw(-39,1,4.8)+screw(-26,1,3.2)+H(-17,1,2.2)+H(-9,3,2.1)+H(-1,5,1.8)+
        (/klapp|fold/.test(name)?at(19,8,-10,R(-8,-5,16,11,1,'edge')+screw(0,0,3.8)):'')
      return draw(at(120,79,-15,xy(16,-24,lever())+xy(-7,22,lever())),138)
    }
    case 'fussrasten': {
      const peg=()=>collar(-65,-11,28,22,'alloy')+H(-57,0,5)+collar(-42,-16,10,32,'edge')+R(-34,-15,90,30,7,'graphite')+repeat(13,i=>R(-30+i*6,-16,3.8,32,1.5,'graphite',.7))+
        R(-30,-5,78,10,2,'smoked')+repeat(7,i=>R(-26+i*10,-2.5,7,5,2,voids,.7,'#858f9d'))+collar(47,-16,7,32,'blue')+collar(55,-14,7,28,'edge')+E(61,0,6,14,'graphite')+E(61,0,4,9,'alloy')+screw(61,0,3.9)
      if(/anlage|rearset/.test(name))return draw(at(119,77,-15,
        P('M-67-8L-25-53L29-39L44-13L10 29L-39 36L-63 20Z','smoked')+
        P('M-55-10L-22-46L19-33L27-17L-20-17L-37 10Z','edge')+
        P('M-42-16L-21-36L11-28Z',voids)+H(-54,1,6.2)+H(-23,-44,5.2)+H(32,-16,4.9)+
        rivetRow(-28,-7,5,11,0,3.2)+rivetRow(-28,3,5,11,0,3.2)+
        at(35,36,18,group('scale(.78)',peg()))+T('M-19 10L-42 42H-65',7)+collar(-71,35,17,14,'graphite')),141,79)
      return draw(at(120,81,-17,xy(23,-25,peg())+xy(-21,25,peg())),134)
    }
    case 'sturz': {
      if(/bügel|crash/.test(name)){
        const bar=()=>T('M-20-45L42-19Q82-5 76 32L72 45L-20 30Q-61 22-45-24L-36-40Z',12)+T('M-41 13L21-23',9)+T('M-24-42L-63-17M70 41L46 20',9)+screw(-62,-17,6)+screw(46,20,6)+screw(3,-33,3)
        return draw(at(117,77,-12,xy(27,-8,group('scale(.91)',bar()))+xy(-25,8,bar())),139,95)
      }
      const protector=()=>collar(-47,-5,45,10)+repeat(9,i=>L('M'+(-47+2*i)+'-5l1 9',shade,.75))+
        P('M-13-14L4-25H43V25H4L-13 14Z','graphite')+collar(-17,-14,10,28,'edge')+
        E(6,0,10,25,'graphite')+R(6,-25,34,50,3,'graphite')+E(39,0,14,25,'edge')+E(40,0,11,21,'graphite')+E(41,0,7,12,voids)+screw(42,0,4)+L('M7-19H35',nickel,.8)+L('M11 16H35','#4a5668',1)
      return draw(at(119,77,-14,xy(-35,-23,protector())+xy(31,29,protector())),135)
    }
    case 'windschild': {
      const clear=/klar|clear|farblos/.test(name)
      const top=/tour|hoch|high/.test(name)?'M-48-58Q0-72 48-58L57-18':num(n,2)?'M-55-32Q0-64 55-32L63-21':'M-47-39L-27-51H27L47-39L61-17'
      const d=top+'L51 12L39 24L33 54L18 59H-18L-33 54L-39 24L-51 12L-61-17Z'
      const arms=()=>P('M-33-1L-55 28L-50 47L-19 28Z','edge')+screw(-48,34,3)
      const glint=()=>L('M-51-18L-44 5L-26 23L-22 43',paper,1.8,' opacity=".47"')+L('M-54-17L-47 7L-30 24',nickel,1.3)
      return draw(at(122,78,-10,group('skewX(-8)',arms()+group('scale(-1 1)',arms())+xy(2,3,P(d,rubber,1.4))+P(d,clear?'glass':'smoked',1.4,ink,' fill-opacity=".91"')+
        P('M-36-25L-24-35H30L47-21L14 8H-16Z',paper,0,ink,' fill-opacity=".12"')+
        L('M-42-32Q0-50 42-32',paper,1.2,' opacity=".6"')+glint()+group('scale(-1 1)',glint())+[-1,1].map(s=>screw(40*s,4,3.5)+screw(28*s,31,3.3)).join(''))),143,71)
    }
    case 'sitzbank': {
      const cover=/abdeck|cover|cowl/.test(name)
      const side=cover?'M-75 4Q-59-35 13-40L65-13L78 26L0 39L-61 24Z':'M-97-16Q-37-40-20-26Q-14-8 0-3Q33 8 84-9L99 9L84 25Q30 41-15 26L-78 13Z'
      if(cover)return draw(at(120,78,-10,P(side,'smoked',1.9)+P('M-63-2Q-38-35 13-36L55-16L63-7L-8 7Z','edge')+
        P('M-63-2L-9 9L67-4L74 23L0 35L-59 21Z','graphite')+L('M-49 19L0 30L69 20','#89a0bf',1.7)+P('M-17 10L13 12L-3 30Z','blue',.7)),132)
      const seam='M-90-14Q-44-8-35-7Q-24-6-19 4Q-10 25 31 24L91 12'
      return draw(at(120,76,-12,xy(-2,8,P(side,'edge'))+P(side,'smoked',1.5)+
        P('M-97-16Q-75-34-39-38Q-12-38-12-28Q-15-20-34-12Q-73-9-97-16Z','graphite')+
        P('M-14-24Q-3-4 33-6L78-14Q89-14 97 3Q61 16 12 14Q-13 12-23-7L-29-13Z','graphite')+
        L(seam,'#adb9ca',1,' stroke-dasharray="2 2"')+xy(0,2,L(seam,ink,.85))+
        P('M-55-36L-46-37L-52-12L-50 14L-60 13L-62-11Z','edge')+L('M-56-11L-53 13',nickel,.7)+
        P('M17 25H31L28 29H14Z','blue',.6)+L('M36 13L72 6',nickel,.55)),131,97)
    }

    case 'fahrwerk': {
      if(/tieferlegung|heck|umlenk/.test(name)){
        const link=()=>P('M-67-14Q-77 0-67 14Q-60 19-51 13Q-46 7-39 7H39Q46 7 51 13Q61 20 68 13Q78 0 68-13Q61-20 51-13Q46-7 39-7H-39Q-46-7-51-13Q-60-19-67-14Z','edge')+
          R(-42,-4,84,8,3.9,'graphite')+H(-59,0,9)+H(59,0,9)+L('M-34-1H34',nickel,.8)
        const pair=()=>xy(0,4,link())+link()
        return draw(at(120,76,-27,xy(13,-22,pair())+xy(-15,21,pair())),139)
      }
      if(/lager|dichtung|kappen/.test(name)){
        const seal=/kappen|dichtung/.test(name)
        const bearing=()=>E(0,9,42,25,'graphite')+R(-42,-10,84,19,3,seal?'graphite':'steel')+E(0,-9,42,25,'edge')+E(0,-9,36,21,'smoked')+
          (!seal?group('scale(1 .59)',xy(0,-15,angled(18,()=>C(0,-30,4.9,'steel',.65)))):E(0,-10,33,19,'rim'))+E(0,-9,25,14,'edge')+E(0,-8,20,11,voids)
        return draw(at(120,80,-8,xy(34,-17,bearing())+xy(-36,17,bearing())),138)
      }
      const eye=x=>at(x,0,0,C(0,0,12,'graphite')+C(0,0,9.8,'alloy')+H(0,0,6.5))
      const shock=collar(-83,-6,163,12)+collar(-57,-13,71,26,'graphite')+collar(-63,-24,8,48,'steel')+
        repeat(7,i=>R(-55+i*2,-17,1,34,.3,'edge',.7))+collar(-47,-22,5,44,'blue')+collar(-40,-20,4,40,'graphite')+
        repeat(9,i=>at(-38+10.3*i,0,-9,collar(-3,-19,6,38,'blue')))+collar(49,-20,6,40,'edge')+
        collar(56,-13,16,26,'graphite')+eye(-83)+eye(83)+P('M-61-18L-60-30L-70-32L-56-36L-40-34V-13Z','edge')+collar(-55,-45,49,21,'graphite')+collar(-9,-46,4,23,'blue')
      return draw(at(121,85,-25,shock),141,85)
    }
    case 'staender': {
      if(/fuss|fuß|platte|auflage|verbreit/.test(name)){
        const base='M-62-9Q-69-15-58-27L-16-37L44-28L62-10V16L37 32L-33 33L-56 22Z'
        return draw(at(121,77,-16,xy(-1,9,P(base,'graphite'))+P(base,'edge')+
          P('M-42-11L-22-25L30-19L42-4V11L18 22L-26 21L-38 14Z',ink)+
          P('M-36-8L-20-19L27-15L38-4L35 7L17 18H-22L-33 12Z','smoked')+
          screw(-50,-14,5)+screw(-33,24,5)+screw(39,-17,5)+screw(42,15,5)+repeat(5,i=>L('M'+(-8+i*6)+' 25l3 5',shade,1.3))),132,66)
      }
      const wheel=(x,y)=>at(x,y,0,E(4,1,9,10,'graphite')+E(-1,2,8,10,ink)+E(-2,2,5,7,'alloy')+screw(-3,2,2.9)+P('M-8-11L-4-1L3-5L5-14Z','edge'))
      const frame=(d)=>L(d,ink,12)+L(d,'#353c45',9)+xy(0,-3,L(d,'#737c8d',2))
      return draw(at(120,75,0,wheel(8,30)+wheel(-79,53)+wheel(86,49)+
        frame('M-80 43L11 18L85 39')+frame('M-14 20L-21-44')+frame('M9 20L1-27')+
        frame('M-2 34L-22 53L-30 52')+wheel(-31,61)+T('M-17-17L47-53L80-48',6,true)+
        at(61,-51,8,collar(-6,-4,28,9,'graphite'))+T('M-33-18L-47-49L-67-46',6)+
        P('M-42-28L-33-47L-9-39L-4-8L-23-5L-39-14Z','smoked')+screw(-30,-39,5)+screw(-18,-18,5)+
        at(-46,-27,-8,collar(-19,-8,44,16,'steel')+E(-18,0,6,8,'edge')+screw(-19,0,3))+
        at(-7,22,-9,R(-16,-14,30,29,3,'graphite')+rivetRow(-7,-9,2,12,0,2.5)+rivetRow(-7,10,2,12,0,2.5)+R(-5,-3,11,5,1,'blue',.7))),144,103)
    }
    case 'luftfilter': {
      const tone=/p08|rot|sport|k&n|bmc/.test(name)||num(n,2)===1?'#9f4f3b':'#926b46'
      const frame='M-72-42H68Q76-42 76-33V21L62 36H-69Q-78 36-78 28V-35Q-78-42-72-42Z'
      const edge=P(frame,'graphite',1.7)+R(-69,-35,133,62,4,voids)
      let ribs=repeat(28,i=>xy(-65+4.56*i,0,P('M0-31H3V25H0Z',tone,.6)+L('M.5-30V23','#eebf9c',.65)))
      const filter=P(frame,'edge')+P('M-67-33H66V16L57 26H-67Z',voids)+ribs+R(-66,-6,128,5,.7,'graphite',.55)+
        rivetRow(-73,-31,2,143,0,2.1)+screw(-72,29,2)+screw(62,30,2)+L('M-67-37H64',paper,.7)+L('M-62 32H53',nickel,.7)
      return draw(at(120,76,-15,group('skewX(11)',xy(-9,14,edge)+xy(-5,8,edge)+filter)),140,85)
    }
    case 'kette': {
      const gold=/gold|zvmx/.test(name)||!name&&num(n,2)
      const teeth=count=>angled(count,()=>P('M-6-45L-3-53Q0-55 3-53L6-45Z','alloy',.8))
      const sprocket=()=>teeth(23)+C(0,0,47,'alloy')+C(0,0,42,'graphite')+C(0,0,38,ink)+
        spokes(42,20,7,6)+C(0,0,23,'edge')+C(0,0,20,'alloy')+H(0,0,11)+fasteners(16,2.7,6)+
        angled(12,()=>H(0,-40,1.5),15)
      const link=(i)=>P('M0-5Q8-3 14-5Q22-2 18 3Q16 6 12 5Q7 4 0 5A5 5 0 0 1 0-5Z',i%2?'graphite':gold?'copper':'alloy',.9)+
        C(0,0,3.6,'steel',.8)+C(0,0,1.7,shade,.65)
      const chain=()=>repeat(11,i=>xy(14*i,0,link(i)))+C(154,0,3.6,'steel',.7)+C(154,0,1.7,shade,.65)
      return draw(xy(90,67,sprocket())+at(161,80,10,group('scale(.64)',sprocket()))+
        at(40,122,-9,xy(0,-5,chain())+chain()+xy(-3,10,chain())),141,98)
    }
    case 'gepaeck': {
      if(/tankring|tank.lock/.test(name)){
        const ringPlate=()=>C(0,0,56,'graphite')+C(0,0,48,'edge')+C(0,0,39,ink)+C(0,0,32,'#f0f2f5')+fasteners(44,4.8,6)+
          angled(3,()=>P('M-10-33L-15-42L-11-55H11L14-42L8-33Z','graphite',1.1)+screw(0,-45,4),30)
        return draw(at(119,79,-15,group('scale(1.28 .85)',xy(0,11,ringPlate())+ringPlate()+R(-16,49,32,10,2,'smoked')+R(-8,51,16,4,1,'blue',.5))),143,79)
      }
      if(/träger|traeger|rack|halter/.test(name)){
        const mount=()=>T('M-54 0L-82 28L-75 45L-20 14',7)+screw(-79,27,4.5)+screw(-75,43,4.5)
        const top=P('M-66-26L-55-42H56L68-23L58 20L20 33H-17L-55 23Z','smoked',1.4)+
          repeat(5,i=>R(-35,-31+11*i,70,6,2,ink,.85,nickel))+
          [-1,1].map(s=>group('scale('+s+' 1)',L('M43-33L56-21L51 12L32 20',nickel,1.8)+screw(45,-16,3.4)+screw(42,9,3.4))).join('')
        return draw(at(120,76,-15,mount()+group('scale(-1 1)',mount())+xy(3,5,top)+top),142)
      }
      const side='M-66-18Q-65-40-44-43L38-40Q59-39 65-18L69 21Q68 41 49 45L-47 43Q-66 42-67 23Z'
      const box=()=>P('M-56-34Q-42-52-20-50L55-45Q74-40 76-22L79 16Q80 33 59 42Z','graphite')+
        P(side,'smoked',1.5)+P('M-53-18Q-52-30-39-31H33Q50-31 53-15L56 19Q55 33 42 34L-39 32Q-53 30-54 18Z','graphite')+
        P('M-47-10L-40-21H36L47-7L30-3L-33-4Z','edge')+L('M-58-16Q-55-37-38-37L42-34Q59-32 60-12L63 25Q59 39 47 39H-47Q-60 35-60 21Z',nickel,.8,' stroke-dasharray="2.3 1.6"')+
        L('M-20-40Q-19-54-10-54H14Q22-54 23-41',ink,6)+R(-11,8,24,6,1,'blue',.8)+R(-55,-10,12,6,1,'steel',.8)+R(49,-8,12,6,1,'steel',.8)
      if(/seitentasche|satteltasche|blaze/.test(name))return draw(at(120,76,-12,xy(34,-15,group('scale(.75)',box()))+xy(-35,16,group('scale(.83)',box()))),143,90)
      return draw(at(120,80,-12,box()),138,78)
    }

    case 'bremse': {
      if(/beläge|belag|pad|sinter|organisch/.test(name)){
        const plate='M-50-18H-36L-31-29H-19L-13-22H30L36-30H48L51-20H62V-6L54-2V20L-43 24L-56 13V-1L-63-7V-15Z'
        const pad=()=>xy(0,4,P(plate,'edge'))+P(plate,'smoked')+
          P('M-47-10L-31-17H41L48-10V11L-31 17L-47 11Z','titanium')+
          P('M-47-15L-31-22H41L48-15V6L-31 12L-47 6Z',shade)+
          repeat(16,i=>L('M'+(-37+5*i)+'-14v18',nickel,.5,' opacity=".5"'))+L('M-10-21V11M24-21V8',ink,2.2)+H(-25,-24,3)+H(42,-25,3)
        return draw(at(122,80,-13,xy(21,-26,pad())+xy(-22,25,pad())),143,89)
      }
      if(/deckel|abdeckung|reservoir/.test(name)){
        return draw(at(121,77,-15,E(0,18,55,24,'edge')+R(-55,-16,110,37,4,'graphite')+
          repeat(20,i=>L('M'+(-52+i*5.43)+'-5v25',ink,.8))+
          E(0,-14,55,25,'smoked')+E(0,-15,47,21,'edge')+E(0,-16,40,17,'graphite')+
          E(0,-16,30,11,'smoked')+L('M-20-15H16',nickel,1.7)+screw(48,-14,3)+screw(-48,-14,3)),134,71)
      }
      const rotor=C(0,0,60,'edge')+C(0,0,58,'alloy')+C(0,0,43,'#e8ebef')+
        repeat(6,i=>C(0,0,44+i*2.3,'none',.35,i%2?paper:shade))+
        angled(18,()=>C(0,-55,1.7,ink,.5)+C(3,-51,1.7,ink,.5)+C(6,-47,1.55,ink,.4))+
        spokes(40,20,6,8)+C(0,0,40,'none',5,rubber)+C(0,0,22,'graphite')+C(0,0,12,'#e8ebef')+
        angled(8,()=>C(0,-42,4.8,'edge')+C(0,-42,3.6,'steel')+H(0,-42,2.3)+H(0,-17,2.6))
      return draw(at(120,78,-18,group('scale(1 .94)',xy(0,3,rotor)+rotor)),143,68)
    }
    case 'verkleidung': {
      if(/flügel|kotfl|hinterrad|mudguard|radabdeck/.test(name)){
        return draw(at(121,83,-12,P('M-86 15Q-39-59 26-38Q65-28 89 6L59-1L45 37L20 38Q13-6-10-8L-44 13Z','smoked')+
          P('M-86 15Q-5-69 89 6L62-11Q1-42-45 7Z','edge')+L('M-62 7Q-18-27 15-17',nickel,1.25)+
          P('M14-6L49-6L41 32H27Z','graphite')+screw(33,3,3.3)+screw(37,26,3.3)),134,83)
      }
      if(/side|seite|wing|downforce/.test(name)){
        const vane=()=>P('M-67-17L33-14L65-3L45 15L-25 21L-55 9Z','smoked')+
          P('M-65-15L-26 3L65-3L37-12Z','edge')+L('M-35 12L37 8L54-1',nickel,2.5)+screw(-47,-5,3.1)+screw(36,-6,3)
        return draw(at(114,79,-21,xy(11,-27,vane())+xy(-15,25,vane())),138)
      }
      const shell=P('M-82-33L-18-20L26-6L70-36L85-14L67 35L-57 32Z','smoked')+
        P('M-82-33L-28-14L14 23L-53 9Z','graphite')+
        P('M-71-21L-14 6L-53-1Z',voids)+P('M26-6L70-36L58 20L-11 27Z','edge')+
        P('M30 0L59-22L48 11L0 21Z','smoked')+L('M-47 15L-14 25L59 22',nickel,1.4)+
        screw(-68,-24,3.4)+screw(70,-23,3.4)+rivetRow(36,23,2,17,0,2.4)
      return draw(at(120,78,-10,xy(-4,8,shell)+shell),136)
    }
    case 'kupplung': {
      if(/feder|spring/.test(name)){
        const coil=()=>E(0,-30,17,8,'edge')+E(0,-30,10,5,ink)+R(-16,-28,32,59,5,'smoked',.5)+
          repeat(7,i=>at(0,-25+9*i,-10,P('M-17-4Q0 2 17-4V2Q0 12-17 2Z','steel',.8)))
        return draw(at(120,80,-18,xy(49,-9,coil())+xy(-48,-10,coil())+xy(0,11,coil())),138)
      }
      const friction=()=>angled(12,()=>R(-6,-63,12,12,1,'edge',.8))+C(0,0,57,'titanium')+C(0,0,40,voids)+angled(36,()=>P('M-4-54H4L3-43H-3Z','#705640',.75))+C(0,0,36,'#eaedf0')+C(0,0,39,'none',2.3,'steel')
      const pressure=()=>C(0,0,57,'alloy')+angled(12,()=>P('M-2-54H2L4-31H-4Z','edge',.7))+C(0,0,40,'edge')+angled(6,()=>C(0,-29,11,'edge')+H(0,-29,7.7))+C(0,0,18,'alloy')+H(0,0,12)
      return draw(at(120,79,-16,group('scale(1 .79)',xy(26,-7,friction())+xy(15,-3,pressure())+xy(0,0,friction())+xy(-14,4,pressure())+xy(-29,8,/druck|deckel|plate/.test(name)?pressure():friction()))),142,89)
    }
    case 'motor': {
      if(/dichtung|gasket/.test(name)){
        const gasket=P('M-90-20L-73-38H-51L-43-30L-24-35H28L51-30L62-37H75L94-24V17L78 36H48L40 28H24L17 36H-18L-29 27L-37 35H-68L-90 24Z','edge')+
          [-55,0,55].map(x=>C(x,0,26,'graphite')+C(x,0,23,'steel')+C(x,0,20,'#edf0f3')+H(x+20,-23,3)+H(x-20,24,3)).join('')+
          H(-81,-20,4.5)+H(84,22,4)+H(-27,-23,4)+H(29,21,4)+H(-6,29,3)+H(0,-29,3)
        return draw(at(120,79,-15,group('skewX(-6) scale(1 .9)',xy(0,3,gasket)+gasket)),141)
      }
      if(/schraube|ablass|magnet/.test(name)){
        const bolt=()=>collar(-32,-17,53,34)+repeat(10,i=>at(-28+4*i,0,-5,collar(-1,-18,2,36)))+
          collar(16,-23,9,46,'copper')+P('M24-23L40-23L48-10V11L40 23H24Z','edge')+P('M31-8L48-10V11L31 9Z','steel')+
          E(-33,0,9,17,'edge')+E(-35,0,6,11,ink)+collar(-48,-7,14,14,'graphite')+E(-48,0,3,7,'rim')
        return draw(at(120,76,-18,xy(31,-23,bolt())+xy(-34,23,bolt())),138)
      }
      const outlet=collar(-80,-6,22,12)+collar(-84,-5,7,10)+collar(-65,-11,73,22,'alloy')+
        repeat(6,i=>R(-63+i*6.2,-13,6.5,26,3,'alloy',.6))+
        R(-23,-11,24,22,2,'alloy',.8)+L('M-13-10V10','#3864b0',2.3)+L('M-7-10V10','#3864b0',1.4)
      const wrench=P('M-1-18L17-18L24-12V12L17 18H-1L-6 12V-12Z','steel')+
        P('M-6-9L24-10V10L-6 9Z','alloy')+L('M-4-9H21',paper,.7)+collar(20,-13,12,26)+collar(29,-18,8,36)+
        collar(37,-15,3,30,'copper')+collar(40,-12,38,24,'steel')+repeat(12,i=>at(42+i*3,0,-6,collar(0,-13,1.5,26)))+
        E(78,0,4.5,12,'edge')+E(79,0,3.6,9,ink)+collar(81,-3,8,6,'steel')+T('M78 10L90 10Q94 9 94 0',3,true)
      return draw(at(118,79,29,outlet+wrench),138)
    }
    default:return ''
  }
}

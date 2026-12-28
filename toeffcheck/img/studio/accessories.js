// MT-09 (2024) study. All accessories are schematic, not installation or clearance data.
// Geometry uses millimetres: origin below rear axle, +x forward, +y up, +z rider's right.
// Stock groups come from studio/mt09.py. Never dispose a mesh owned by the glTF loader.
import * as THREE from './lib/three.module.min.js';

const mounted = new WeakMap();
const V = a => new THREE.Vector3(...a);
const sides = [-1, 1], tau = 2 * Math.PI;
const circle = (x, y, z, r, a) => [x+r*Math.cos(a), y+r*Math.sin(a), z];

function removePrevious(bike) {
  const previous = mounted.get(bike);
  if (!previous) return;
  const {root, original, finishes} = previous;
  root.removeFromParent();
  root.traverse(node => node.geometry?.dispose());
  for (const material of finishes.values()) {
    material.map?.dispose();
    material.dispose();
  }
  for (const [node, data] of original) {
    node.visible = data.visible;
    node.position.copy(data.position);
    node.quaternion.copy(data.rotation);
    node.updateMatrix();
  }
  mounted.delete(bike);
}

// Original procedural 2/2 twill. Generate only if a carbon part is selected.
function carbonMap() {
  const n=64, data=new Uint8Array(n*n*4);
  for(let y=0;y<n;y++) for(let x=0;x<n;x++) {
    const warp=(Math.floor(x/8)+Math.floor(y/8))%4<2;
    const u=warp?x:y, v=warp?y:x;
    const fiber=Math.sin(Math.PI*(u%8+.5)/8);
    const intensity=(warp?85:155)+45*fiber+10*Math.cos(v*tau/16)+7*(u%2);
    data.set([intensity,intensity,intensity,255],(y*n+x)*4);
  }
  const map=new THREE.DataTexture(data,n,n);
  map.wrapS=map.wrapT=THREE.RepeatWrapping;
  map.magFilter=THREE.LinearFilter;
  map.minFilter=THREE.LinearMipmapLinearFilter;
  map.generateMipmaps=true;
  map.needsUpdate=true;
  return map;
}

// One draw per material and slot, including short tubes, fasteners and chain links.
function workshop(group) {
  const batches = new Map();
  function add(material, geometry, centre, orientation) {
    if (orientation) geometry.applyQuaternion(orientation);
    if (centre) geometry.translate(...centre);
    let batch = batches.get(material);
    if (!batch) batches.set(material, batch = {p: [], n: [], i: [], uv: []});
    const offset = batch.p.length / 3;
    const {position, normal} = geometry.attributes;
    for (const value of position.array) batch.p.push(value);
    for (const value of normal.array) batch.n.push(value);
    if (material.map) for (const value of geometry.attributes.uv.array) batch.uv.push(value);
    const index = geometry.index;
    for (let i = 0; i < (index ? index.count : position.count); i++)
      batch.i.push(offset + (index ? index.array[i] : i));
    geometry.dispose();
  }
  function finish() {
    for (const [material, data] of batches) {
      const geometry = new THREE.BufferGeometry();
      geometry.setAttribute('position', new THREE.Float32BufferAttribute(data.p, 3));
      geometry.setAttribute('normal', new THREE.Float32BufferAttribute(data.n, 3));
      if (data.uv.length) geometry.setAttribute('uv',new THREE.Float32BufferAttribute(data.uv,2));
      geometry.setIndex(data.i);
      const mesh = new THREE.Mesh(geometry, material);
      mesh.castShadow = !material.transparent;
      mesh.receiveShadow = true;
      group.add(mesh);
    }
  }
  function rod(m, a, b, radius, end = radius, sides = 16) {
    const direction = V(b).sub(V(a));
    const length = direction.length();
    if (length < .01) return;
    const angle = new THREE.Quaternion().setFromUnitVectors(V([0,1,0]), direction.normalize());
    add(m, new THREE.CylinderGeometry(end, radius, length, sides),
      V(a).lerp(V(b), .5).toArray(), angle);
  }
  function pipe(m, pts, r, detail = 5, closed = false) {
    const curve = new THREE.CatmullRomCurve3(pts.map(V), closed);
    add(m, new THREE.TubeGeometry(curve, detail*pts.length, r, 10, closed));
  }
  function oval(m, at, scale, roll=0) {
    const g = new THREE.SphereGeometry(1, 24, 12);
    g.scale(...scale).rotateZ(roll);
    add(m, g, at);
  }
  // Bevelled side profile, extruded across the bike.
  function panel(m, pts, z, depth, bevel=1.2) {
    const shape = new THREE.Shape(pts.map(p => new THREE.Vector2(...p)));
    const b = Math.min(depth*.32, bevel);
    const g = new THREE.ExtrudeGeometry(shape, {
      depth: depth-2*b, bevelEnabled: b>0, bevelSegments: 2, bevelThickness: b, bevelSize: b
    });
    add(m, g, [0,0,z-depth/2+b]);
  }
  function box(m, at, dims, b=1.5, roll=0) {
    const [x,y,z] = at, [w,h,d] = dims;
    const cos = Math.cos(roll), sin = Math.sin(roll);
    const a=w/2-b, c=h/2-b;
    panel(m, [[-a,-c],[a,-c],[a,c],[-a,c]].map(([u,v]) =>
      [x+u*cos-v*sin,y+u*sin+v*cos]),z,d,b);
  }
  // Rings are ordered sections of equal vertex count. Open sheets are double sided.
  function surface(m, rings, wrap=false, cap=false) {
    const g = new THREE.BufferGeometry(), index = [];
    if (m.map) {
      if (wrap) {
        rings=rings.map(row=>[...row,row[0]]);
        wrap=false;
      }
      const uv=[];
      let u=0;
      for(const [j,row] of rings.entries()) {
        if(j) u+=V(row[0]).distanceTo(V(rings[j-1][0]))/32;
        for(const i of row.keys()) uv.push(u,i*9/(row.length-1));
      }
      g.setAttribute('uv',new THREE.Float32BufferAttribute(uv,2));
    }
    const n=rings[0].length;
    g.setAttribute('position', new THREE.Float32BufferAttribute(rings.flat(2),3));
    for (let j=0; j<rings.length-1; j++) for (let i=0;i<(wrap?n:n-1);i++) {
      const a=j*n+i, b=j*n+(i+1)%n;
      index.push(a,a+n,b,b,a+n,b+n);
    }
    if (cap) {
      const end=(rings.length-1)*n;
      for (let i=1;i<n-1;i++) index.push(0,i,i+1,end,end+i+1,end+i);
    }
    g.setIndex(index);
    g.computeVertexNormals();
    add(m,g);
  }
  function ring(m,x,y,z,outer,inner,depth,steps=48) {
    const profile=[[outer,-1],[outer,1],[inner,1],[inner,-1],[outer,-1]];
    surface(m,profile.map(([r,s])=>Array.from({length:steps},(_,i)=>
      circle(x,y,z+s*depth/2,r,i*tau/steps))),true);
  }
  return {finish,rod,pipe,oval,panel,box,surface,ring};
}

export function equip(bike, items = []) {
  removePrevious(bike);
  const selected = new Map(items.filter(a => a?.visible && a.slot).map(a=>[a.slot,a]));
  if (!selected.size) return;
  const root = new THREE.Group();
  root.name = 'MT09_accessories';
  root.scale.setScalar(.001);
  root.position.x = -.715;
  const original = new Map(), finishes = new Map();
  mounted.set(bike,{root, original, finishes});
  function material(color,metalness=.45,roughness=.32,opacity=1,emission=0) {
    const key=[color,metalness,roughness,opacity,emission].join('/');
    if (!finishes.has(key)) finishes.set(key, new THREE.MeshStandardMaterial({
      color, metalness,roughness, opacity, transparent:opacity<1, depthWrite:opacity===1,
      side: THREE.DoubleSide, emissive:color, emissiveIntensity:emission
    }));
    return finishes.get(key);
  }
  const black = material('#14161b',.28,.37), steel = material('#acb2bb',.82,.24);
  const satin = material('#515764',.68,.31), rubber = material('#17191e',.03,.65);
  const chrome = material('#ced9e7',.91,.12), red=material('#de2027',.3,.18,1,.9);
  const led = material('#e2f3ff',.16,.15,1,1.8), seam = material('#878b94',.18,.51);
  const bronze = material('#b69471',.77,.3), weld = material('#866c56',.7,.43);
  const active = key => selected.has(key);
  const variant = key => selected.get(key)?.variant;
  const offset = variant('riser')==='pullback' ? -20 : 0;
  const lift = active('riser') ? 26 : 0;
  const plateX = active('plate') ? -121 : -225;
  const plateH = active('plate') ? 811 : 757;
  const rearDrop = active('lowering') ? (variant('lowering')==='low35'?35:25) : 0;
  const frame = new THREE.Matrix4().makeRotationZ(Math.atan(rearDrop/1430));
  function rotateAround(matrix, point) {
    const p = V(point);
    return matrix.setPosition(p.clone().sub(p.applyMatrix4(matrix)));
  }
  rotateAround(frame,[.715,.30,0]);
  const swing = rotateAround(new THREE.Matrix4().makeRotationZ(-Math.atan(rearDrop*920/1430/510)),
    [-.715,.315,0]);
  const replace = new Set(['exhaust','plate','mirror','grip','frontSignal','rearSignal',
    'tailLight','riderPegs','passengerPegs','seat','rearDisc','chain','handlebar','levers']);
  bike.traverse(node=>{
    if (node===bike) return;
    const part = node.name.split('__')[0], slot = part.replace(/^stock_/,'');
    const hide = (part.startsWith('stock_') && active(slot) && replace.has(slot) &&
      !(slot==='levers' && variant('levers')==='brakeOnly' && node.name.includes('__left__'))) ||
      (part==='stock_passengerSeat' && active('seatCover')) ||
      (part==='stock_rearFender' && active('rearFender') && variant('rearFender')!=='extension');
    const moveBar = (lift || offset) && ['handlebar','grip','levers','mirror','controls'].includes(slot);
    const moveSignals = active('plate') && part==='stock_rearSignal';
    const fixed = /^(frontWheel|rearWheel|rearAxle|frontAxle|stock_rearDisc)$/.test(part);
    const drop = rearDrop && node.isMesh && !fixed;
    if (!hide && !moveBar && !moveSignals && !drop) return;
    original.set(node,{visible:node.visible,position:node.position.clone(),rotation:node.quaternion.clone()});
    if (hide) { node.visible=false; return; }
    if (moveBar) node.position.add(V([offset/1000,lift/1000,0]));
    if (moveSignals) node.position.add(V([.104,.054,0]));
    if (drop) node.applyMatrix4(['swingarm','stock_chain','stock_rearFender'].includes(part)?swing:frame);
  });
  bike.add(root);
  for (const [slot,item] of selected) {
    const group = new THREE.Group();
    group.name='accessory_'+slot;
    group.userData={label:item.label,variant:item.variant,note:item.note};
    const v = item.variant, paint = material(item.color), metal=material(item.color,.78,.24);
    const textile=material(item.color,.04,.63);
    const {finish,rod,pipe,oval,panel,box,surface,ring} = workshop(group);
    function fastener(x,y,z,d=1,r=5) {
      rod(steel,[x,y,z],[x,y,z+3*d],r,r,6);
      rod(black,[x,y,z+3*d],[x,y,z+3.5*d],r*.48,r*.48,6);
    }
    function stud(x,y,z,r=4) {
      rod(steel,[x,y,z],[x,y+3,z],r,r,8);
      rod(black,[x,y+3,z],[x,y+3.5,z],r*.53,r*.53,6);
    }
    switch(slot) {
      case 'exhaust': {
        // Three separate stainless headers, weld beads, collector and right-hand silencer.
        for (let i=-1;i<=1;i++) {
          const z=i*79, x=1003-i*11;
          const pts=[[915,563,z],[980,526,z],[x,424,z],[x+4,302,z],
            [x-25,235,z],[918,195,z*.87],[819,185,z*.63],[736,184,z*.53]];
          pipe(bronze,pts,20,7);
          rod(steel,pts[0],V(pts[0]).lerp(V(pts[1]),.34).toArray(),26,24);
          for (const j of [2,5,6]) {
            const axis=V(pts[j+1]).sub(V(pts[j-1])).normalize();
            rod(weld,V(pts[j]).addScaledVector(axis,-2).toArray(),
              V(pts[j]).addScaledVector(axis,2).toArray(),21.1);
          }
        }
        const brushed=material('#8f8b85',.79,.36);
        const collector=[[525,28,32],[559,36,88],[587,40,111],[715,42,114],[757,40,83],[806,29,63]]
          .map(([x,h,w])=>Array.from({length:24},(_,i)=>[x,184+h*Math.cos(i*tau/24),w*Math.sin(i*tau/24)]));
        surface(brushed,collector,true,true);
        for(const i of [2,3]) pipe(weld,collector[i],2.7,2,true);
        // Outlet position and cross-section vary by family. Dimensions are illustrative.
        const [endX,endY,r,facets,startX]=({
          dsx10:[65,346,62,10,377], src4:[105,332,58,8,385],
          streetGP:[169,301,49,24,384], irace:[110,316,54,12,403],
          arrowTi:[41,350,58,7,380], akraTi:[85,329,62,8,391],
          crtTi:[216,290,49,32,402], crtCarbon:[216,290,49,32,402],
          tracer:[70,358,63,8,380]
        })[v] || [100,327,57,16,390];
        const crt=v.startsWith('crt'), carbonTip=['akraTi','tracer','streetGP'].includes(v);
        const carbonBody=['streetGP','crtCarbon'].includes(v);
        const weave=material('#3b3e47',.31,.29);
        if(carbonTip||carbonBody) weave.map=carbonMap();
        const inlet=V([startX,221,189]), exit=V([endX,endY,221]);
        const axis=exit.clone().sub(inlet).normalize();
        const n=V([axis.y,-axis.x,0]).normalize(), t=axis.clone().cross(n).normalize();
        function at(k,h=0,w=0) {
          return inlet.clone().lerp(exit,k).addScaledVector(n,h).addScaledVector(t,w).toArray();
        }
        pipe(brushed,[[653,183,51],[554,183,94],[490,192,158],at(-.18),at(.08)],29,6);
        rod(weld,at(-.061),at(-.045),32.5);
        const section=(k,f)=>Array.from({length:facets},(_,i)=>{
          const a=tau*(i+.5)/facets;
          return at(k,Math.cos(a)*r*f,Math.sin(a)*r*f*(crt?1:.83));
        });
        surface(satin,[section(-.04,.49),section(.04,.93),section(.12,1)],true);
        surface(carbonBody?weave:metal,[section(.08,.97),section(.12,1),section(.75,1),section(.86,.97)],true);
        surface(carbonTip?weave:metal,[section(.86,.97),section(.90,.94),
          section(.985,crt?.88:.72),section(1,crt?.80:.57)],true);
        for (const k of [.11,.831]) {
          surface(crt?steel:satin,[section(k,1.01),section(k+.021,1.012)],true);
          for(let i=0;i<6;i++) {
            const a=i*tau/6;
            const radius=r*Math.cos(Math.PI/facets)/Math.cos(a-Math.round(a*facets/tau)*tau/facets);
            oval(steel,at(k+.01,radius*Math.cos(a),radius*Math.sin(a)*(crt?1:.83)),[2.6,2.6,2.6]);
          }
        }
        const bore=r*(crt?.81:.53);
        rod(steel,at(.97),at(1.016),bore,bore,32);
        rod(black,at(1.016),at(1.020),bore-3,bore-3,32);
        if (crt) for (let j=-4;j<=4;j++) {
          const a=j*7, b=Math.sqrt((bore-5)**2-a*a);
          rod(satin,at(1.023,a,-b),at(1.023,a,b),.95,.95,6);
          rod(satin,at(1.025,-b,a),at(1.025,b,a),.95,.95,6);
        }
        const hanger=at(.28,r*.94);
        rod(satin,[391,317,164],hanger,7);
        rod(satin,[408,332,164],hanger,5);
        fastener(...hanger,1,5);
        break;
      }
      case 'chain': {
        const z=-115, rear=103, front=46;
        ring(satin,0,315,z,rear,rear-19,8,64);
        for(let i=0;i<8;i++){
          const a=i*tau/8;
          rod(satin,[0,315,z],circle(0,315,z,rear-8,a),9);
          fastener(...circle(0,315,z-5,50,a),-1,6);
        }
        const path=[], h=430-rearDrop*.63;
        const point=(x,y)=>path.push([x,y,z]);
        for(let i=0;i<34;i++) point(i*531/34,418+(h+front-418)*i/34);
        for(let i=0;i<10;i++) point(531+front*Math.sin(i*Math.PI/10),h+front*Math.cos(i*Math.PI/10));
        for(let i=0;i<35;i++) point(531-i*531/35,h-front+(212-h+front)*i/35);
        for(let i=0;i<21;i++) point(-rear*Math.sin(i*Math.PI/21),315-rear*Math.cos(i*Math.PI/21));
        for(const [i,[x,y]] of path.entries()) {
          const [a,b]=path[(i+1)%path.length], d=8+i%2*2;
          rod(black,[x,y,z],[a,b,z],7,7,6);
          for(const s of sides) rod(metal,[x,y,z+d*s],[a,b,z+d*s],4.7,4.7,7);
          rod(steel,[x,y,z-12],[x,y,z+12],3,3,8);
        }
        break;
      }
      case 'rearDisc': {
        const z=109;
        ring(metal,0,315,z,122.5,79,5,96);
        ring(satin,0,315,z,82,77,5.1);
        for(let i=0;i<6;i++){
          const a=i*tau/6;
          for(const d of sides) rod(metal,circle(0,315,z,35,a),circle(0,315,z,82,a+.26*d),6);
          fastener(...circle(0,315,z+4,41,a),1,7);
        }
        for(let i=0;i<36;i++) for(const r of [89,101,114]){
          const [x,y]=circle(0,315,z,r,i*tau/36+.005*r);
          rod(black,[x,y,z-2.8],[x,y,z+2.8],3.1,3.1,8);
        }
        // The stock rear disc mesh also contains its caliper and bracket.
        box(black,[42,398,111],[58,84,43],7,-.21);
        rod(satin,[0,315,130],[29,367,130],8);
        for(const y of [380,413]) fastener(42,y,134,1,9);
        break;
      }
      case 'lowering':
        for (const d of sides) {
          rod(metal,[366,465,45*d],[511,361,45*d],12);
          fastener(366,465,56*d,d,7);
          fastener(511,361,56*d,d,7);
        }
        break;
      case 'riderPegs':
      case 'passengerPegs': {
        const rider = slot==='riderPegs', x=rider?(v==='rearset'?371:395):204;
        const y=rider?(v==='rearset'?352:329):540;
        for (const d of sides) {
          const s=178*d;
          if (rider) {
            panel(metal,[[x-46,y+45],[x+32,y+78],[510,394],[494,323],[x+9,y-19],[x-34,y-9]],s,15,4);
            for(let i=0;i<4;i++) fastener(x+9+24*i,y+36,187*d,d);
            pipe(satin,[[x,y,189*d],[x+39,y-37,195*d],[x+127,y-49,197*d]],6);
            rod(rubber,[x+127,y-49,197*d],[x+127,y-49,235*d],10);
          } else {
            pipe(metal,[[296,636,143*d],[x,y,s],[347,590,145*d]],11,2);
          }
          rod(black,[x,y,s],[x,y,202*d],19,15);
          rod(metal,[x,y,188*d],[x,y,276*d],13,12,12);
          for(let i=0;i<12;i++) rod(satin,[x,y,(206+6*i)*d],[x,y,(208+6*i)*d],14,14,12);
          fastener(x,y,276*d,d);
        }
        break;
      }
      case 'mirror': {
        const end=v==='barEnd', narrow=v==='rsx3';
        for (const d of sides) {
          const x=end?923:1003, y=end?1147:(narrow?1232:1250), z=end?435:363;
          const base = end?[935,1048,410*d]:[1005,1075,246*d];
          const stalk=end? [base,[935,1049,425*d],[926,1113,419*d],[x,y-12,z*d]] :
            [base,[1005,1111,246*d],[1004,1160,260*d],[1001,y-10,319*d],[x,y,z*d]];
          pipe(metal,stalk,end?7:6);
          rod(satin,base,V(base).lerp(V(stalk[1]),.8).toArray(),11);
          if(!end) {
            // The standard clamp belongs to the removed mirror assembly.
            rod(black,[1005,1045,246*d],[1005,1078,246*d],13);
            rod(metal,[1001,1050,257*d],[1013,1050,233*d],17);
            rod(satin,[1005,1072,246*d],[1005,1080,246*d],14,14,6);
          }
          const profile=end ? Array.from({length:30},(_,i)=>[45*Math.cos(i*tau/30),45*Math.sin(i*tau/30)]) :
            (narrow ? [[-66,-23],[-60,1],[-13,25],[61,33],[69,20],[52,-15],[15,-22]] :
              [[-62,-21],[-69,4],[-45,24],[42,41],[66,30],[64,6],[44,-24],[-11,-31]]);
          const face=(k,f)=>profile.map(([a,b])=>[x+k+.20*a,y+b*f,d*(z+a*f)]);
          surface(metal,[face(-9,.98),face(-4,1),face(8,.88),face(19,.38)],true,true);
          surface(chrome,[face(-10,.91),face(-11,.89)],true,true);
          fastener(...stalk[1],d);
        }
        break;
      }
      case 'handlebar':
        pipe(metal,[[935,1048,-409],[1017,1048,-212],[1090,993,-102],[1090,993,102],
          [1017,1048,212],[935,1048,409]],11,4);
        rod(satin,[1090,993,-107],[1090,993,107],14);
        break;
      case 'riser':
        for (const d of sides) {
          const base=[1090,967,39*d], top=[1090+offset,995+lift,39*d];
          rod(metal,base,top,20);
          box(paint,top,[54,38,34],5);
          for(const a of sides) stud(top[0]+a*16,top[1]+19,top[2],5);
        }
        break;
      case 'levers':
        for (const d of sides) {
          if(v==='brakeOnly' && d<0) continue;
          const length=({classic:386,vx:374,fold:389,vxsf:365,vario:381,vario2:369,vario3:391})[v]||381;
          const base=[1014,1046,257*d], knuckle=[1048,1036,267*d], end=[1008,1026,length*d];
          rod(steel,[1014,1036,257*d],[1014,1056,257*d],9);
          rod(metal,base,knuckle,10,8);
          pipe(metal,[knuckle,[1052,1034,282*d],[1032,1030,(length-49)*d],end],6.5);
          oval(metal,end,[9,9,10]);
          rod(red,[1031,1049,248*d],[1031,1057,248*d],10,10,8);
          stud(1031,1057,248*d);
          if (['fold','vxsf','vario2','vario3'].includes(v)) {
            rod(satin,[1048,1025,267*d],[1048,1044,267*d],10);
            stud(1048,1044,267*d);
          }
          if (v.startsWith('vario')) {
            rod(satin,[1032,1030,(length-49)*d],end,8,7,8);
            stud(1026,1037,(length-38)*d);
          }
        }
        break;
      case 'grip':
        for (const d of sides) {
          const at=u=>[933+.555*u,1048,(409-u)*d];
          rod(rubber,at(0),at(120),16);
          for(let i=0;i<16;i++) rod(paint,at(i*7+3),at(i*7+6),17.3);
          rod(satin,at(-4),at(3),18);
          rod(metal,at(115),at(125),23);
        }
        break;
      case 'reservoir':
        rod(black,[1053,1127,234],[1053,1138,234],35);
        rod(metal,[1053,1138,234],[1053,1144,234],33);
        rod(black,[1053,1144,234],[1053,1146,234],24);
        for(const d of sides) stud(1053+d*23,1146,234);
        break;
      case 'handGuard':
        for(const d of sides) {
          const high=v==='adventure'?58:35;
          pipe(satin,[[935,1048,d*409],[953,1047,d*440],[1040,1038,d*424],[1083,1041,d*275],[1014,1056,d*228]],7);
          const rows=[[410,986,.35],[427,1026,.68],[386,1065,1],[292,1098,.96],[236,1091,.42]]
            .map(([z,x,f])=>[[-1,-11],[-.8,2],[.20,9],[.94,-4],[1,-8]]
              .map(([a,b])=>[x+b,1045+a*high*f,d*z]));
          surface(paint,rows);
          pipe(black,rows.map(row=>row[0]),3);
          pipe(satin,rows.map(row=>row[4]),2);
          fastener(1025,1047,429*d,d);
        }
        break;
      case 'plate': {
        const spread=({vShape:86,xShape:72,short:41,rg:53,evotech:62})[v]||45;
        for (const d of sides) {
          const z=spread*d;
          rod(metal,[-58,859,34*d],[-125,803,z],7);
          if(v==='xShape') rod(metal,[-41,849,32*d],[-125,803,-z],5);
          if(v==='evotech'||v==='rg') panel(metal,[[-126,806],[-63,856],[-36,843],[-95,804]],d*38,7,2);
          fastener(-65,847,d*42,d,5);
          rod(black,[plateX,plateH,0],[plateX,plateH,d*125],7);
        }
        box(metal,[-121,808,0],[31,18,201],3,.30);
        box(led,[-138,805,0],[12,6,40],1);
        // Unlettered Swiss-size placeholder, tilted rearward.
        box(black,[-154,732,0],[8,148,189],2,-.37);
        box(material('#d5d7da',.18,.48),[-160,734,0],[4,140,180],1,-.37);
        box(red,[-190,657,0],[10,16,71],2,-.37);
        for (const d of sides) {
          rod(satin,[-139,783,d*67],[-145,786,d*67],4.5,4.5,6);
          rod(satin,[-179,681,d*67],[-185,684,d*67],4.5,4.5,6);
        }
        break;
      }
      case 'frontSignal':
      case 'rearSignal':
      case 'tailLight':
      case 'dayLight': {
        const front=slot==='frontSignal', tail=slot==='tailLight', day=slot==='dayLight';
        const x=front?1130:tail?-131:day?1206:plateX;
        const y=front?706:tail?908:day?660:plateH;
        const r=front?10:day?14:v==='bullet'?15:8, dir=day||front?1:-1;
        const lens=material(item.color,.15,.2,1,day?1.8:.87);
        for(const d of sides) {
          const z=(front?262:tail?48:day?214:137)*d;
          rod(black,[x-dir*9,y,z-39*d],[x,y,z],6);
          rod(black,[x-dir*(day?25:13),y,z],[x+dir*9,y,z],r*.76,r);
          if(day||front){
            oval(black,[x,y,z],[11,r,28]);
            oval(lens,[x+10,y,z],[4,r*.73,25]);
          } else {
            rod(satin,[x-9,y,z],[x-11,y,z],r);
            rod(lens,[x-11,y,z],[x-13,y,z],r*.89);
            if (!tail) rod(red,[x-13,y,z],[x-14,y,z],r*.55);
          }
        }
        break;
      }
      case 'screen': {
        const [height,width,alpha] = ({
          tour:[316,194,.41],sportBlack:[187,157,.96],sportSmoke:[187,157,.59],
          ermax:[216,163,.86],naked:[169,144,.91],dark:[223,162,.78]
        })[v] || [195,155,.7];
        const acrylic=material(item.color,.16,.13,alpha);
        const rows = Array.from({length:16},(_,i)=>{
          const t=i/15, w=width*(.61+.43*Math.sin(.82*Math.PI*t));
          return Array.from({length:25},(_,j)=>{
            const k=j/12-1;
            return [1311-t*height*.38-45*k*k+Math.sin(t*Math.PI)*13,
              893+t*height+Math.pow(k,4)*(22-53*t),k*w];
          });
        });
        surface(acrylic,rows);
        pipe(satin,rows.at(-1),1.5,2);
        for(const edge of [0,24]) pipe(black,rows.map(r=>r[edge]),1.8,2);
        for(const d of sides){
          const mounts=[2,5].map(i=>rows[i][12+9*d]);
          pipe(black,[[1167,920,85*d],...mounts.map(([x,y,z])=>[x-7,y-4,z])],5);
          for (const [x,y,z] of mounts){
            rod(black,[x-8,y-4,z],[x+3,y+1,z],7);
            rod(steel,[x+3,y+1,z],[x+5,y+2,z],4,4,6);
          }
        }
        break;
      }
      case 'tankRing': {
        const radius = v==='pro'?71:v==='bf90'?60:66;
        const loop=(r,h)=>Array.from({length:40},(_,i)=>
          [774+Math.cos(i*tau/40)*r, h, Math.sin(i*tau/40)*r]);
        surface(paint,[loop(radius,1003),loop(radius,1016),loop(40,1016),loop(40,1003),loop(radius,1003)],true);
        for(let i=0;i<6;i++){
          const a=i*tau/6;
          stud(774+Math.cos(a)*50,1016,Math.sin(a)*50);
        }
        box(v==='pro'?red:black,[714,1019,0],[32,15,44],4);
        break;
      }
      case 'tankBag': {
        const y=active('tankRing')?1018:1008;
        const profile = [[672,y+8],[855,y+4],[878,y+18],[890,y+74],[876,y+98],[712,y+108],[660,y+62]];
        box(black,[769,y,0],[150,16,151],4);
        panel(textile,profile,0,188,13);
        box(rubber,[789,y+105,0],[155,16,160],7,-.06);
        for(const d of sides) {
          pipe(seam,[[664,y+57,93*d],[709,y+91,93*d],[866,y+83,93*d],[887,y+67,93*d]],1.7);
          pipe(black,[[698,y+52,96*d],[721,y+61,96*d],[854,y+57,96*d]],3);
          box(steel,[851,y+50,97*d],[10,23,4],1,-.39);
        }
        break;
      }
      case 'seat':
      case 'seatCover': {
        if(v==='sportRack') {
          box(black,[64,911,0],[278,36,198],9,-.06);
          for(let i=-2;i<=2;i++) box(metal,[72,939,48*i],[304,14,29],4,-.06);
          for(const d of sides) for(const x of [-22,172]) stud(x,950-x*.06,d*92,6);
          break;
        }
        const cowl=slot==='seatCover', extra=v.startsWith('high')?28:v==='bagster'?16:8;
        const rows=cowl?
          [[-79,927,910,65],[-36,960,885,110],[90,978,854,142],[167,972,812,158],[226,934,806,153],[244,881,831,140]]:
          [[169,867,831,137],[197,878,795,151],[267,861,756,165],[361,846,741,161],
           [467,837,716,143],[539,840,703,138],[626,789,712,150],[664,764,742,139]];
        const section=[[0,0],[.55,.008],[.83,.05],[.96,.16],[1,.34],[.97,.68],[.83,.934],[0,1],
          [-.83,.934],[-.97,.68],[-1,.34],[-.96,.16],[-.83,.05],[-.55,.008]];
        const rings=rows.map(([x,h,b,w])=>section.map(([a,t])=>
          [x,(h+(cowl?0:extra))*(1-t)+b*t,w*a]));
        surface(cowl?paint:textile,rings,true,true);
        for(const d of sides) {
          const index=d===1?3:11;
          pipe(cowl?black:seam,rings.map(r=>r[index]),cowl?3:1.4);
          if (!cowl) {
            pipe(black,rings.map(r=>r[index+(d>0?1:-1)]),2.2);
            // The seams follow the actual cushion sections, including each height variant.
            for(let i=0;i<6;i++){
              const row=i<3?2:3, f=(i%3+.36)/3;
              const stitch=[1,2,3,4].map((j,k)=>{
                const index=d>0?j:section.length-j;
                const p=V(rings[row][index]).lerp(V(rings[row+1][index]),f+.041*k);
                return [p.x,p.y+.6,p.z+d*.65];
              });
              pipe(rubber,stitch,1.22,2);
            }
          }
        }
        break;
      }
      case 'sideRack':
      case 'sideBag': {
        const bag=slot==='sideBag', hard=v==='urban';
        const [length,depth,height]=({blaze:[460,180,320],urban:[380,230,360],vloc:[400,150,340]})[v]||[0,0,0];
        const directions=v==='vlocLeft'?[-1]:v==='slcRight'?[1]:sides;
        for(const d of directions){
          if (!bag || !active('sideRack')) {
            const anchors=[[238,695,179*d],[73,809,179*d],[-165,824,180*d],[-167,719,179*d],[136,667,179*d]];
            if(v==='cbow') anchors.splice(0,1);
            if(v==='stealth') anchors.splice(3,2);
            pipe(bag?black:metal,anchors, v==='stealth'?7:10,3,v!=='stealth' && v!=='shad3p');
            for(const [x,y] of [[-74,831],[161,760]]){
              rod(satin,[x,y,99*d],[x-17,y-17,178*d],9);
              fastener(x-17,y-17,190*d,d,6);
            }
            rod(black,[229,549,178*d],[128,676,180*d],8);
          }
          if(!bag) continue;
          const z=d*(191+depth/2), out=d*(191+depth), cx=36, cy=713;
          const outline=[[-.49,.31],[-.40,.45],[.30,.46],[.448,.31],[.46,-.16],
            [.32,-.376],[.07,-.457],[-.34,-.444],[-.469,-.251]];
          const path=(k,z)=>outline.map(([a,b])=>[cx+a*k*length,cy+(b-.095*a)*height*k,z]);
          const hull=[.79,.95,1,.98,.91,.72].map((k,i)=>path(k,z+[-.49,-.43,-.23,.28,.43,.5][i]*d*depth));
          surface(hard?paint:textile,hull,true,true);
          pipe(black,hull[3],5,3,true);
          pipe(seam,path(.915,out-.064*d*depth),2,3,true);
          pipe(black,[[cx-70,cy+143,z],[cx-54,cy+171,z],[cx+50,cy+168,z],[cx+76,cy+128,z]],8);
          box(satin,[cx-54,cy+69,out],[106,13,6],2,-.12);
          box(red,[cx-.47*length,cy+21,z],[9,18,depth*.51],3,-.09);
          if(!hard) {
            pipe(black,path(.65,out),2.7,3,true);
            box(steel,[cx+74,cy+92,out+3*d],[7,24,5],1,-.55);
          }
        }
        break;
      }
      case 'rearRack': {
        const extension=v==='extension';
        const w=extension?450:({givi:300,shad:314,street:275,smart:248,alu:304,easy:264})[v]||290;
        const l=extension?300:236;
        // The wide add-on plate needs its own carrier, represented by neutral rails.
        if(extension) for(const d of sides)
          pipe(black,[[91,789,142*d],[-57,827,115*d],[-183,899,103*d],[-323,899,103*d]],10);
        else for(const d of sides){
          pipe(metal,[[183,756,158*d],[35,785,138*d],[-181,849,123*d],[-279,902,98*d]],12);
          pipe(metal,[[-10,826,114*d],[-139,878,115*d],[-185,902,102*d]],9);
          for(const x of [181,21]) fastener(x,789-x*.17,163*d,d,6);
        }
        for(const d of sides) {
          box(metal,[-235,906,d*(w/2-14)],[l,18,28],5);
          box(metal,[-235+d*(l/2-15),906,0],[32,18,w-19],4);
          for(const s of sides) stud(-235+d*(l/2-16),915,s*(w/2-22),5);
        }
        for(let i=-2;i<=2;i++) box(paint,[-235+i*l/7,906,0],[l/12,15,w-34],3);
        if(v==='easy'||v==='alu')
          pipe(metal,[[-142,908,-87],[-142,965,-77],[-142,967,77],[-142,908,87]],8);
        break;
      }
      case 'engineGuard':
        for(const d of sides){
          const x=d>0?644:747,y=d>0?436:380;
          ring(paint,x,y,226*d,111,72,18,48);
          oval(black,[x,y,226*d],[83,83,17]);
          for(let i=0;i<6;i++){
            const a=tau*i/6;
            const [qx,qy]=circle(x,y,0,94,a);
            rod(satin,[qx,qy,183*d],[qx,qy,235*d],9);
            fastener(qx,qy,235*d,d,6);
          }
          for(let j=-2;j<=2;j++)
            rod(paint,[x-44,y+j*12,241*d],[x+44,y+j*12+8,241*d],2.8);
        }
        break;
      case 'frontSlider':
      case 'rearSlider':
      case 'frameSlider': {
        const front=slot==='frontSlider', rear=slot==='rearSlider';
        const x=front?1430:rear?0:969, y=front?300:rear?315:495;
        const r=({grind:26,gsg:25,sw:24,r19:35,street:31,tracer:36})[v]||30;
        for(const d of sides){
          // Axle end faces in the refined MT-09 export, in millimetres.
          const z=rear?(d>0?147.1:150.5):front?(d<0?124.3:133):184;
          const at=k=>[x,y,(k+z)*d];
          const l=front||rear?47:112;
          rod(metal,at(-18),at(l-26),r*.54,r*.66);
          rod(satin,at(l-30),at(l-22),r*.95,r);
          rod(rubber,at(l-22),at(l-5),r);
          rod(paint,at(l-5),at(l),r,r*.81);
          fastener(...at(l),d,7);
        }
        break;
      }
      case 'crashBar':
        for(const d of sides){
          const top=v==='upper', z=d*(top?276:264);
          const pts=top?[[554,536,163*d],[641,582,z],[909,591,z],[1008,520,z],
            [934,418,z],[797,399,z],[569,457,193*d]]:
            [[528,447,171*d],[595,389,z],[777,289,z],[961,315,z],
              [1000,438,z],[955,492,178*d]];
          pipe(metal,pts,13.5,6);
          if(!top) pipe(metal,[[949,493,177*d],[890,567,z],[749,548,z],[592,388,z]],12,5);
          if(top) {
            rod(metal,[797,399,z],[587,447,240*d],11);
            rod(satin,[587,447,209*d],[587,447,252*d],16);
            fastener(587,447,252*d,d,7);
          }
          for(const p of [pts[0],pts.at(-1)]) {
            rod(satin,p,[p[0],p[1],p[2]+d*10],19);
            fastener(p[0],p[1],p[2]+d*10,d,8);
          }
          const guard=top?[781,589,z]:[971,341,z];
          rod(rubber,guard,[guard[0]+(top?60:25),guard[1]+(top?1:65),z],17);
        }
        break;
      case 'radiatorGuard': {
        const point=(u,w)=>[1086+u*133,421+u*255,w];
        const spacing=v==='puig'?16:12;
        for(const s of sides) {
          rod(metal,point(0,198*s),point(1,198*s),6);
          rod(metal,point((s+1)/2,-198),point((s+1)/2,198),6);
          for(let i=-454;i<=198;i+=spacing) {
            const start=Math.max(0,(-198-i)/255),end=Math.min(1,(198-i)/255);
            if (start>=end) continue;
            rod(paint,point(start,(i+start*255)*s),point(end,(i+end*255)*s),1.55,1.55,5);
          }
        }
        break;
      }
      case 'forkSeal':
        for(const d of sides) {
          const stem=y=>[1430-(y-300)*.459,y,103*d];
          rod(rubber,stem(475),stem(481),25,31);
          rod(paint,stem(481),stem(490),31,30);
          rod(satin,stem(490),stem(492),30.5);
        }
        break;
      case 'frontFender':
      case 'rearFender': {
        const front=slot==='frontFender', extended=v==='extension';
        const x=front?1430:0, y=front?300:315, r=front?320:342, w=front?74:105;
        const start=front?155:extended?44:13;
        const end=front?180:extended?79:v==='sport'?76:87;
        const rows=Array.from({length:23},(_,i)=>{
          const a=(start+(end-start)*i/22)*Math.PI/180;
          const width=w*(1-.19*Math.pow(1-i/11,4));
          return Array.from({length:17},(_,j)=>{
            const s=j/8-1;
            return circle(x,y,s*width,r+4-20*Math.pow(s,4),a);
          });
        });
        surface(paint,rows);
        for (const j of [0,16]) pipe(black,rows.map(row=>row[j]),2.8,2);
        pipe(black,rows.at(-1),3,2);
        if (v==='chainGuard') {
          panel(metal,[[-14,466],[206,494],[425,481],[448,462],[113,452],[1,446]],-116,44);
        }
        break;
      }
      case 'frontWing':
      case 'sideWing':
        for(const d of sides) {
          const front=slot==='frontWing', sport=v==='downforce';
          const x=front?1280:1125, y=front?773:597, z=(front?89:210)*d;
          const span=sport?114:84, width=front?104:157;
          const contour=[[.46,.04],[.19,.091],[-.52,.021],[-.45,-.025],[.28,-.03]];
          const rows=[0,.33,.79,.97,1].map(t=>
            contour.map(([a,b])=>[x+(a-t*.23)*width*(1-.33*t),
              y+b*width+16*t*t+Math.max(0,t-.93)*251,z+d*span*t]));
          surface(paint,rows,true,true);
          pipe(satin,rows.map(row=>row[2]),1.7);
          fastener(x-18,y+4,z+d*17,d);
        }
        break;
      case 'bellyPan': {
        const long=v==='race'||v==='sport';
        const x=long?441:508, y=v==='puig'?359:v==='race'?303:326;
        const span=[[x,228,217,181],[x+72,245,176,193],[682,236,135,190],
          [842,245,135,175],[957,273,175,163],[1030,y,226,128],[1078,y-24,282,79]];
        for(const d of sides) {
          const shell=span.map(([u,top,low,w])=>[
            [u,top-5,(w-17)*d],[u,top,w*d],[u,top-9,(w+2)*d],
            [u,low+(top-low)*.36,(w-6)*d],[u,low+8,(w-33)*d],[u,low,0]
          ]);
          surface(paint,shell);
          pipe(satin,shell.map(row=>row[1]),2);
          pipe(black,shell.map(row=>row[4]),2.5);
          const inset=span.slice(1,5).map(([u,top,low,w],i)=>{
            const height=top-low;
            return [[u,top-.29*height,(w+2)*d],[u,top-(i===0 || i===3 ? .3 : .49)*height,w*d]];
          });
          surface(black,inset);
          for(const i of [1,4]) fastener(...shell[i][2],d);
        }
        break;
      }
      case 'standFoot': {
        const z=-186;
        box(metal,[335,43,z],[83,11,64],5);
        box(black,[335,37,z],[86,5,67],2);
        for(const d of sides) for(const s of sides) stud(335+d*31,49,z+s*21,4);
        break;
      }
      case 'stand': {
        const fold=v==='flex';
        const h=fold?662:710;
        box(metal,[505,h/2+36,-341],[72,h,64],7);
        box(satin,[501,487,-304],[46,234,22],5);
        for(const y of [380,530]) {
          rod(satin,[506,y,-348],[506,y,-166],17);
          fastener(506,y,-374,-1,11);
        }
        pipe(black,[[514,564,-341],[610,h-11,-341],[811,h+123,-341]],11);
        rod(rubber,[720,h+61,-341],[834,h+140,-341],16);
        for(const d of sides) {
          box(metal,[505+d*175,76,-341],[368,56,64],5);
          box(metal,[505+d*333,71,-101],[60,46,649],5);
          for(const z of [-414,195]) {
            const x=505+d*333;
            box(steel,[x,49,z],[40,30,36],3);
            rod(rubber,[x,30,z-14],[x,30,z+14],30);
            fastener(x,30,z-14,-1,9);
          }
          if (fold) fastener(505+d*64,79,-374,-1,11);
        }
        break;
      }
      case 'drainPlug':
        rod(metal,[788,227,130],[788,211,152],12,12,6);
        fastener(788,211,152,1,6);
        break;
      default:
        continue;
    }
    finish();
    if (['handlebar','grip','levers','handGuard','mirror','reservoir'].includes(slot))
      group.position.set(offset,lift,0);
    if (rearDrop && !['frontSlider','rearSlider','rearDisc','chain','stand'].includes(slot)) {
      const back=slot==='rearFender';
      const transform=rotateAround((back?swing:frame).clone().setPosition(0,0,0),back?[0,315,0]:[1430,300,0]);
      group.applyMatrix4(transform);
    }
    root.add(group);
  }
  return root;
}

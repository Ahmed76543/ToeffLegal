"""Passform | MT-09 MY24, Cyan Storm study. Blender 5.x. New scene, no external textures or add-ons.
The side elevation uses construction coordinates with x right, y down, z towards observer.
All surfaces except the documented hard points are estimated. See README.md.
"""
import bpy, bmesh, math, sys
from mathutils import Vector as V
from math import sin, cos, pi, tau, sqrt
from collections import defaultdict
from pathlib import Path

root=Path(__file__).resolve().parents[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
mats={}
def finish(name,hexcode,metal=.0,rough=.4,coat=0,glow=0):
    m=bpy.data.materials.new(name)
    m.use_nodes=True
    color=tuple((int(hexcode[i:i+2],16)/255)**2.2 for i in (0,2,4))+(1,)
    m.diffuse_color=color
    p=m.node_tree.nodes.get('Principled BSDF').inputs
    p["Base Color"].default_value=color
    p['Metallic'].default_value=metal
    p['Roughness'].default_value=rough
    p['Coat Weight'].default_value=coat
    p['Coat Roughness'].default_value=.145
    if glow:
        p['Emission Color'].default_value=color
        p['Emission Strength'].default_value=glow
    mats[name]=m
finish('graphite','51505a',.54,.24,.38)
finish('fairing','5c5b69',.54,.30,.38)
finish('reflector','e7eff4',.94,.17,.34)
finish('brushed','b4b4b6',.78,.34)
finish('lens','464d5a',.41,.12,.78)
finish('sidewall','151619',.0,.49)
finish('vinyl','202225',.08,.43)
finish('piping','49484c',.09,.55)
finish('rim','00dee2',.17,.31,.21)
finish('satin','35363b',.58,.28,.45)
finish('ink','3b3c46',.5,.285,.4)
finish('stripe','11f5f6',.27,.24,.35)
finish('rubber','242527',0,.62)
finish('tread','07070a',0,.83)
finish('saddle','242426',.0,.61)
finish('trim','19191c',.15,.37)
finish('black','101116',.32,.3)
finish('iron','424246',.59,.38)
finish('casting','62626a',.61,.35)
finish('cover','313237',.47,.34)
finish('anodised','24262b',.78,.235)
finish('alloy','9297a2',.79,.3)
finish('machined','c4c6c7',.87,.235)
finish('chrome','dce0e6',.97,.13)
finish('titanium','b5b3b2',.89,.235)
finish('bronze','b49b87',.91,.235)
finish('weld','79625c',.78,.36)
finish('oil','5e331d',.4,.32)
finish('amber','ff8b14',.25,.22,.4,.16)
finish('stop','ec1822',.25,.19,.65,1.6)
finish('led','e3eef6',.17,.19,.38,.44)
finish('lcd','1c2d41',.51,.17,.6)
parts=defaultdict(lambda:([],[]))
section='chassis'
def group(name):
    global section
    section=name
def add(m,v,f,b=0):
    verts,faces=parts[(section,m,b)]
    start=len(verts)
    verts.extend(tuple(i) for i in v)
    faces.extend([start+i for i in face] for face in f)
def skin(m,rings,loop=False,caps=True,b=0):
    rows=len(rings)
    n=len(rings[0])
    f=[]
    for j in range(rows if loop else rows-1):
        a=j*n
        c=(j+1)%rows*n
        f.extend((a+i,a+(i+1)%n,c+(i+1)%n,c+i) for i in range(n))
    if not loop and caps: f+=[tuple(range(n)),tuple(range((rows-1)*n,rows*n))]
    add(m,[v for row in rings for v in row],f,b)
def curve(pts,n):
    p=list(map(V,pts))
    out=[]
    for i in range(len(p)-1):
        a,b,c,d=p[max(i-1,0)],p[i],p[i+1],p[min(i+2,len(p)-1)]
        for k in range(n):
            u=k/n
            out.append(b+.5*u*((c-a)+u*((2*a-5*b+4*c-d)+u*(3*b-a-3*c+d))))
    return out+[p[-1]]
def pipe(m,r,pts,n=12,s=1,edge=0):
    p=curve(pts,s) if s>1 else list(map(V,pts))
    rings=[]
    h=None
    for i,q in enumerate(p):
        tangent=(p[min(i+1,len(p)-1)]-p[max(0,i-1)]).normalized()
        if h is None: h=tangent.orthogonal().normalized()
        w=tangent.cross(h).normalized()
        h=w.cross(tangent).normalized()
        t=r if isinstance(r,(int,float)) else r[i]
        rings.append([q+t*(h*cos(j*tau/n)+w*sin(j*tau/n)) for j in range(n)])
    skin(m,rings,b=edge)
def rod(m,r,a,b,n=16,e=0):
    pipe(m,r,[a,b],n,edge=e)
def disc(m,x,y,z,r,w,n=24,e=0):
    rod(m,r,(x,y,z-w/2),(x,y,z+w/2),n,e)
def plate(m,pts,z,w,b=1):
    skin(m,[[(p[0],p[1],(p[2] if len(p)>2 else z)+a*w/2) for p in pts] for a in (-1,1)],b=b)
def box(m,x,y,z,X,Y,Z,b=1):
    plate(m,[(x-X/2,y-Y/2),(x+X/2,y-Y/2),(x+X/2,y+Y/2),(x-X/2,y+Y/2)],z,Z,b)
def bolt(x,y,z,r=3,d=1):
    disc('black',x,y,z,r*1.45,1.3,12)
    disc('alloy',x,y,z+d,r,2.2,6)
    disc('trim',x,y,z+d*2.2,r*.51,.35,6)
def lathe(m,x,y,profile,n=80):
    skin(m,[[(x+r*cos(i*tau/n),y+r*sin(i*tau/n),z) for i in range(n)] for r,z in profile],True)
def ring(m,x,y,z,r,w,h,n=64):
    lathe(m,x,y,[(r-w/2,z-h/2),(r+w/2,z-h/2),(r+w/2,z+h/2),(r-w/2,z+h/2)],n)
def orbit(x,y,r,a,z):
    return (x+r*cos(a),y+r*sin(a),z)
# Outline lettering converted into mesh geometry, aligned to the part beneath it.
def inscription(text,m,mapping):
    font=bpy.data.curves.new('lettering','FONT')
    font.body=text
    font.align_x='CENTER'
    font.align_y='CENTER'
    font.size=1
    font.resolution_u=2
    ob=bpy.data.objects.new('lettering',font)
    scene.collection.objects.link(ob)
    bpy.context.view_layer.update()
    mesh=ob.to_mesh()
    coords=[(a.co.x,a.co.y) for a in mesh.vertices]
    w=max(x for x,y in coords)-min(x for x,y in coords)
    h=max(y for x,y in coords)-min(y for x,y in coords)
    mid=(max(y for x,y in coords)+min(y for x,y in coords))/2
    add(m,[mapping(x/w,(y-mid)/h) for x,y in coords],[tuple(face.vertices) for face in mesh.polygons])
    ob.to_mesh_clear()
    bpy.data.objects.remove(ob,do_unlink=True)
    bpy.data.curves.remove(font)
def vented_rotor(x,y,z,r):
    # Each annular sector surrounds a drilled hole; short interior walls join both faces.
    count=42
    for row in (0,1):
        radii=(r-20+row*10,r-10+row*10)
        for i in range(count):
            a=tau*(i+row*.34)/count
            a0=a-pi/count
            a1=a+pi/count
            radius=sum(radii)/2+1.45*sin(i*3+row*2)
            cx,cy,_=orbit(x,y,radius,a,z)
            rm,rp=radii
            rect=[(rp,a),(rp,a1),((rm+rp)/2,a1),(rm,a1),(rm,a),(rm,a0),((rm+rp)/2,a0),(rp,a0)]
            edge=[orbit(x,y,rad,t,z) for rad,t in rect]
            hole=[orbit(cx,cy,1.48,a+t*pi/4,z) for t in range(8)]
            for d in sides:
                verts=[(u,v,z+1.3*d) for u,v,_ in edge+hole]
                faces=[(j,(j+1)%8,(j+1)%8+8,j+8) for j in range(8)]
                add('brushed',verts,[f if d>0 else tuple(reversed(f)) for f in faces])
            skin('iron',[[(u,v,z+1.3*d) for u,v,_ in hole] for d in sides],caps=False)
    for rad in (r-.18,r-19.82):
        ring('alloy',x,y,z,rad,.51,2.6,84)
    for rad in (r-1.7,r-2.15,r-9,r-9.37,r-17.8):
        ring('alloy',x,y,z,rad,.16,2.63,84)
sides=(-1,1)
# Tyres, split spokes, machined disc carriers and calipers
for front,x,y,R,W in [(False,379,586,156,44.5),(True,1087,593.5,148.5,29.7)]:
    group('frontWheel' if front else 'rearWheel')
    prof=[(107,-W*.8),(110,-W*.95),(116,-W*.99),(121,-W)]
    prof+=[(121+(R-121)*cos(i*pi/24),W*sin(i*pi/24)) for i in range(-11,12)]
    prof+=[(121,W),(116,W*.99),(110,W*.95),(107,W*.8)]
    lathe('rubber',x,y,prof,112)
    for d in sides:
        for i in range(27 if front else 30):
            a=tau*i/(27 if front else 30)+d*.042
            path=[]
            for j in range(7):
                t=(.04+.17*j) if i%2 else (.34+.118*j)
                path.append(orbit(x,y,121+(R-121)*cos(t)-.28,a+.16*t+.025*sin(t*4),d*W*sin(t)))
            pipe('tread',[.27,.68,.92,1.02,.88,.69,.25],path,5)
        ring('tread',x,y,d*W,120,.8,.45)
        # Recessed band, mould marks, size and rotation arrow on the tyre.
        for k in range(9):
            a=.43+k*tau/9
            rod('sidewall',.22,orbit(x,y,120.6,a,d*(W+.1)),orbit(x,y,125.6,a,d*(W-.16)),5)
        for label,arc,span in [('120/70 ZR17' if front else '180/55 ZR17',1.32,.56),('RADIAL',3.8,.34),('TUBELESS',2.78,.46)]:
            def arcpoint(u,v):
                rr=121.5+v*4.4
                return orbit(x,y,rr,arc+u*span*d,d*(W+.24-.016*(rr-121)**2))
            inscription(label,'sidewall',arcpoint)
        angle=4.48
        rod('anodised',1.5,orbit(x,y,103,angle,d*W*.64),orbit(x,y,94,angle,d*W*.64),8)
        rod('alloy',1.63,orbit(x,y,103,angle,d*W*.64),orbit(x,y,101,angle,d*W*.64),8)
        ring('rubber',x,y,d*W,116,.72,.7)
        for i in range(2):
            ring('rubber',x,y,d*(W-.27),125+2*i,.49,.9,88)
        for i in range(24):
            a=i*tau/24
            rod('tread',.54,orbit(x,y,127,a,d*(W-.27)),orbit(x,y,132,a+.035,d*(W-1.1)),5)
        z=d*W*.84
        lathe('rim',x,y,[(105,z),(108,z+d*1.4),(111,z+d*.6),(111,z-4*d),(108,z-d*6),(105,z-d*6)])
        ring('satin',x,y,z,107,1,.92)
    ring('rim',x,y,0,104,5,W*1.62)
    for i in range(5):
        a=i*tau/5+.11
        for d in sides:
            def spoke(u,v,w): return (x+u*cos(a)-v*sin(a),y+u*sin(a)+v*cos(a),w)
            skin('rim',[[spoke(r,v+d*o,w) for v,w in [(-h,-t),(h,-t),(h,t),(-h,t)]] for r,o,h,t in [(16,11,7,13),(32,15,3,9),(80,16,2.2,6),(98,17,2.7,6),(104,17,5,7)]],b=.85)
    disc('rim',x,y,0,23,2*W-2,36,1.8)
    disc('casting',x,y,0,14,2*W+19)
    for d in sides:
        if not front and d<0:continue
        if not front:group('stock_rearDisc')
        z=d*(38 if front else 54)
        r=73.7 if front else 60.65
        vented_rotor(x,y,z,r)
        ring('anodised',x,y,z,r-22,7,3)
        for i in range(6):
            a=i*tau/6+.18
            for t in (-1,1):
                rod('anodised',3.9,orbit(x,y,17,a,z),orbit(x,y,r-21,a+.33*t,z),8)
            u,v,_=orbit(x,y,r-20,a,z)
            bolt(u,v,z+d*1.25,3.8,d)
            u,v,_=orbit(x,y,20,a,z)
            bolt(u,v,z+d*2,3.1,d)
        for i in range(6):
            a=i*tau/6+.18
            u,v,_=orbit(x,y,r-20,a,z)
            ring('machined',u,v,z,4.5,1.2,4.3,18)
        # Floating calipers, bridge and bleed nipple
        cx,cy=(1022,578) if front else (400,545)
        plate('iron',[(cx-15,cy-14),(cx-6,cy-24),(cx+9,cy-21),(cx+16,cy-7),(cx+11,cy+19),(cx-13,cy+21)],z,23,3)
        for i in sides:
            disc('casting',cx-2*i,cy+i*9,z+12*d,9,4,14,.8)
            bolt(cx-2*i,cy+i*9,z+14*d,5,d)
        if front:
            # Front caliper bracket connects the casting to the fork leg.
            plate('anodised',[(1006,587),(1052,600),(1078,572),(1087,587),(1054,615),(1007,607)],z+d*11,8,2)
            pipe('black',2.1,[(1013,565,57*d),(1008,548,59*d),(1003,536,62*d)],9,3)
            bolt(1044,603,55*d,4.4,d)
            for j in sides:
                disc('machined',cx-2*j,cy+j*9,z+14*d,7.4,2.8,24,.55)
                disc('iron',cx-2*j,cy+j*9,z+15.7*d,4.4,.7,8)
                disc('alloy',cx-2*j,cy+j*9,z+16.2*d,3.65,.4,8)
        else:
            plate('anodised',[(363,588),(373,575),(395,541),(412,539),(438,575),(423,577),(410,571),(389,596)],z,9,1.5)
            pipe('trim',1.65,[(398,531,61),(406,522,65),(433,523,66),(468,531,61)],9,4)
    group('frontAxle' if front else 'rearAxle')
    disc('anodised',x,y,0,9,130 if front else 149)
    for d in sides:
        bolt(x,y,(65 if front else 74)*d,7,d)
# rear drive
group('stock_chain')
ring('alloy',379,586,-54,49,9,4)
for i in range(8):
    a=i*tau/8
    rod('casting',5,(379,586,-54),orbit(379,586,46,a,-54))
    bolt(*orbit(379,586,25,a,-58),3,-1)
path=[(379+u*263,535-29*u,-57) for u in [i/29 for i in range(29)]]+[(642+23*sin(i*pi/9),529-23*cos(i*pi/9),-57) for i in range(9)]+[(642-263*u,552+85*u,-57) for u in [i/30 for i in range(30)]]+[(379-51*sin(i*pi/18),586+51*cos(i*pi/18),-57) for i in range(18)]
for i,q in enumerate(path):
    rod('iron',3.9,path[i-1],q,6)
    disc('alloy',*q,2.7,11,7)
    disc('iron',*q,1.5,12,6)

# Formed box-section arms, pivot, footrest carriers
for d in sides:
    group('swingarm')
    plate('iron',[(350,578),(418,563),(511,511),(566,509),(615,545),(594,571),(520,582),(353,611)],62*d,17,4)
    plate('casting',[(402,577),(488,531),(532,518),(554,539),(498,563),(398,600)],70*d,4,1.5)
    box('anodised',380,588,71*d,44,25,5,1)
    box('alloy',380,588,73*d,23,20,2)
    bolt(379,586,76*d,7,d)
    pipe('trim',2,[(407,541,61*d),(458,536,63*d),(513,510,65*d),(601,512,66*d)],9,4)
    for i in range(6):box('casting',396+i*2,584,74*d,.6,12,1,.1)
    group('chassis')
    plate('iron',[(589,476),(629,446),(697,400),(795,343),(880,327),(936,313),(961,372),(912,409),(870,507),(848,506),(835,403),(795,409),(681,464),(649,498),(663,592),(626,604)],d*67,31,4)
    plate('casting',[(602,477),(685,412),(813,352),(837,362),(808,393),(674,454),(637,498),(658,576),(636,583)],d*82,6,2)
    plate('casting',[(844,390),(902,400),(870,501),(854,502)],76*d,20,3)
    plate('cover',[(855,405),(887,412),(868,483)],87*d,2,1)
    pipe('iron',8,[(675,420,72*d),(542,386,73*d),(441,333,65*d),(373,311,48*d)],12,2)
    pipe('iron',7,[(448,341,65*d),(566,438,63*d),(604,499,68*d),(643,531,70*d)],10)
    plate('cover',[(473,349),(583,370),(681,412),(654,434),(587,433),(525,410)],65*d,14,3)
    plate('iron',[(514,379),(554,376),(677,414),(674,423)],74*d,3,.9)
    for x,y,r in [(863,497,5),(647,492,7),(637,552,7),(726,431,6),(674,419,4),(601,487,4),(627,513,3)]:
        disc('iron',x,y,d*86,1.56*r,7,18,1)
        bolt(x,y,d*90,r,d)
    group('stock_riderPegs')
    plate('casting',[(536,516),(565,510),(610,545),(575,582),(563,545)],97*d,9,2)
    rod('anodised',5,(573,580,d*97),(627,550,d*97))
    rod('alloy',6,(576,583,d*94),(576,583,d*127))
    for j in range(8): disc('alloy',576,583,d*(101+j*3),6.5,1.7,12)
    disc('anodised',576,583,127*d,5,3,16)
    bolt(576,583,d*128,2.9,d)
    rod('machined',2.6,(577,588,123*d),(575,598,123*d))
    plate('anodised',[(538,523),(542,514),(577,525),(587,544),(563,543)],d*103,6,2)
    pipe('alloy',3,[(583,581,110*d),(598,603,112*d),(642,611,115*d)],8)
    disc('iron',642,611,119*d,4,14)
    for x,y in [(582,557),(594,547),(577,583)]:bolt(x,y,d*104,3,d)
    group('stock_passengerPegs')
    for x,y in [(525,406),(572,427)]:rod('iron',6,(x,y,64*d),(501,482,93*d),9)
    rod('alloy',5,(505,484,92*d),(469,449,110*d),10)
    for j in range(8):disc('iron',474+j*3,455+j*3,(108-j)*d,3,7,8)
    bolt(501,482,d*99,4,d)
    pipe('machined',2.2,[(473,450,111*d),(473,456,114*d),(497,481,107*d),(503,483,101*d)],8,2)
    plate('casting',[(467,451),(472,446),(501,478),(503,488),(477,467)],d*103,5,1.8)
group('chassis')
rod('alloy',12,(541,497,0),(675,438,0))
pipe('machined',4.7,[(548+i*1.29+7*cos(i*.57),494-i*.56+16*cos(i*.57),16*sin(i*.57)) for i in range(92)],8)
box('black',559,526,0,45,38,111,4)
pipe('anodised',6,[(639,557,-88),(619,616,-106),(548,737,-113)],12)
rod('iron',10,(639,557,-88),(626,590,-100),14)
rod('alloy',2,(624,570,-107),(576,659,-111),10)
for i in range(14):
    rod('machined',3.25,(620-1.9*i,577+3.5*i,-107),(618.7-1.9*i,579.4+3.5*i,-107),12)
box('anodised',546,739,-113,25,5,19,2)
# Stainless headers and under-body collector
group('stock_exhaust')
for j in range(3):
    z=(j-1)*41
    pts=[(845,473,z),(881,508,z),(884+j*3,586,z),(865+j*2,625,z),(830,641,z),(771,650,z),(700,650,z)]
    pipe('bronze',12.7,pts,24,5)
    for ix in (0,1,2):
        c=curve(pts,5)
        pos=7+ix*3
        axis=(c[pos+1]-c[pos-1]).normalized()
        rod('weld',13.3,c[pos]-axis*1.8,c[pos]+axis*2.2,24)
        rod('titanium',13.38,c[pos]-axis*1.95,c[pos]-axis*.85,24)
        rod('bronze',13.42,c[pos]+axis*1.3,c[pos]+axis*2.44,24)
    rod('iron',14.5,(845,473,z),(853,481,z),16)
    rod('machined',15,(852,480,z),(854,482,z),18)
    # Weld beads follow each header centre line.
    pipe('titanium',13.1,[(802,645,z),(773,650,z),(699,650,z)],16,3)
    rod('weld',13.6,(788,648,z),(792,647,z))
plate('titanium',[(536,641),(553,589),(590,586),(621,622),(705,627),(757,636),(755,670),(593,669),(551,660)],0,137,8)
for d in sides:
    for i in [0,1]:
        pipe('weld' if i==0 else 'machined',1.8,[(544,627+i*3,d*67),(580,642+i*3,d*69),(647,647+i*3,d*69),(743,649+i*3,d*68)],10,3)
    plate('machined',[(547,627),(560,593),(585,592),(619,638),(588,636)],69*d,2,1)
    plate('black',[(549,644),(603,653),(618,666),(581,662)],68*d,2)
    for x in (656,718):
        box('weld',x,649,68*d,5,41,2,1)
        box('machined',x+3,649,68*d,1,39,3,.3)
# Radiator and intake
group('chassis')
plate('black',[(920,409),(974,402),(905,538),(873,528)],0,201,3)

for d in sides:
    plate('iron',[(911,427),(929,405),(982,401),(914,539),(882,531)],108*d,18,3)
    plate('casting',[(917,429),(939,414),(982,402),(961,438),(915,534),(891,528)],118*d,5,2)
    # The bent shroud spans the core edge.
    skin('iron',[[(x0,y,z0*d),(x1,y+1,z1*d),(x1+3,y+2,(z1-5)*d),(x1+4,y+2,99*d),(x1,y,95*d),(x0,y,114*d)] for x0,x1,y,z0,z1 in
                  [(928,982,405,115,116),(920,973,415,121,120),(912,963,434,122,123),(884,917,529,118,120),(885,914,535,114,117)]],b=1.2)
    pipe('casting',1.15,[(918,430,122*d),(925,432,122*d),(949,436,122*d),(960,439,122*d)],7,3)
    plate('cover',[(925,422),(939,409),(976,406),(962,431)],119*d,2)
    bolt(920,422,d*119,3,d)
# Front suspension
group('fork')
for d in sides:
    z=d*51
    def stem(y):return (1087-(593.5-y)*.459,y,z)
    for m,r,a,b in [('anodised',13.8,261,397),('trim',15,276,296),('iron',15.8,371,391),('black',13,390,496),('anodised',14.2,484,505),('chrome',10.2,505,571),('anodised',12,556,596),('alloy',12.8,258,264)]:
        rod(m,r,stem(a),stem(b),24,.7)
    disc('iron',1087,593.5,z,12,23,18,1)
    disc('black',1027,544,65*d,15,8)
    disc('amber',1027,544,70*d,12,2,36,.85)
    ring('bronze',1027,544,d*71,11.45,.62,1.04,36)
    for i in range(-4,5):
        h=sqrt(11**2-(i*2.2)**2)
        rod('bronze',.15,(1027-h,544+i*2.2,71*d),(1027+h,544+i*2.2,71*d),4)
    for m,r,a,b in [('iron',14.7,389,392),('trim',14.9,486,489),('machined',12,502,504),('trim',12.5,506,507),('iron',12.9,557,561)]:
        rod(m,r,stem(a),stem(b),24,.35)
    rod('iron',4,(1059,559,z),(1044,563,60*d))
    bolt(1073,579,64*d,3,d)
    bolt(1085,600,65*d,3,d)
    rod('cover',3,(1026,544,z),(1063,558,z))
    pipe('trim',1.85,[(1019,568,d*59),(983,491,d*66),(974,475,d*66),(999,420,d*50),(965,349,d*21),(895,264,d*80),(876,226,d*115)],8,4)
for y in (285,381):
    rod('anodised',13,(1087-(594-y)*.459,y,-54),(1087-(594-y)*.459,y,54))
    rod('iron',17,(1087-(594-y)*.459-34,y,-32),(1087-(594-y)*.459,y,32))
def mudguard(x,y,r,w,a1,a2,m):
    rings=[]
    for i in range(29):
        t=i/28
        a=(a1+t*(a2-a1))*pi/180
        h=sin(t*pi)**.4
        rings.append([orbit(x,y,r-o,a,z*w*(.35+.65*h)) for z,o in [(-1,14),(-.91,6),(-.6,2),(0,0),(.6,2),(.91,6),(1,14),(1,16),(.6,6),(0,4),(-.6,6),(-1,16)]])
    skin(m,rings)
group('stock_frontFender')
mudguard(1087,593.5,158,42,202,294,'graphite')
for d in sides:
    side_pts=[(1021,477),(1044,454),(1103,441),(1095,464),(1098,535),(1092,553),(1080,552),(1059,503),(1023,495)]
    plate('ink',side_pts,d*42,6,3)
    plate('satin',[(1031,483),(1083,468),(1093,476),(1091,535),(1084,538),(1067,489)],d*45,2,.9)
    for y in (514,536):bolt(1079+(y-514)*.34,y,47*d,4,d)
    pipe('trim',1.45,[(1007,507,39*d),(1013,485,44*d),(1034,481,45*d),(1048,493,47*d)],8,4)
    bolt(1012,488,46*d,3.35,d)
inscription('YAMAHA','alloy',lambda u,v:orbit(1087,593.5,158.4-v*v*.12,4.968+v*.038,36*u))

group('stock_rearFender')
mudguard(379,586,168,53,309,349,'trim')

# Tank: shoulder, knee scallops and hard highlights along the folded upper edge
group('tank')
def loft(m,sections,shape,s=2):
    rows=curve(sections,s)
    skin(m,[[(x,u+(l-u)*t,z*w) for t,z in shape] for x,u,l,w in rows])
def cross(half):
    return half+[(y,-z) for y,z in half[-2:0:-1]]
loft('graphite',[(638,366,379,57),(649,338,394,72),(662,311,400,80),(704,271,402,95),(739,252,385,111),(783,253,364,128),(839,263,352,126),(884,285,348,114),(917,302,324,92),(924,308,313,82)],cross([(0,0),(.007,.32),(.048,.54),(.127,.76),(.179,.91),(.228,.983),(.275,1),(.334,.992),(.56,.908),(.76,.807),(.91,.755),(.97,.674),(1,0)]),4)
loft('trim',[(735,248,256,29),(769,245,257,43),(841,249,274,50),(869,256,283,49),(914,289,311,61),(935,304,315,54)],cross([(0,0),(.06,.8),(.21,.98),(.66,1),(1,0)]))
for r,m,h in [(22,'anodised',246),(17,'alloy',245),(13,'iron',244)]:
    rod(m,r,(762,h,0),(762,h+3,0),36,.6)
for i in range(6):
    a=i*tau/6
    rod('machined',1,(762+16*sin(a),244.2,16*cos(a)),(762+16*sin(a),246,16*cos(a)),7)
for d in sides:
    def side(m,pts,b=1,w=3):
        plate(m,[(x,y,d*z) for x,y,z in pts],0,w,b)
    # Side shroud, folded leading edge and intake. The badge sits on the lacquered face.
    side('ink',[(782,353,99),(839,317,118),(905,294,110),(945,306,85),(923,337,92),(874,368,103),(819,369,92)],1.6,8.5)
    side('black',[(858,350,115),(887,309,119),(913,301,119),(924,315,106),(873,359,111)],1.4,9)
    side('ink',[(905,302,116),(923,305,102),(943,310,80),(918,334,90),(880,353,110)],2,7)
    side('graphite',[(793,288,125),(846,293,130),(903,300,120),(897,318,122),(860,350,119),(808,355,114)],2.75,6)
    side('black',[(790,354,106),(861,350,118),(902,305,120),(911,305,119),(869,355,116),(812,358,108)],.5,3)
    side('stripe',[(812,350,121),(857,345,126),(864,350,126),(815,353,121)],.06,1.1)
    side('stripe',[(857,345,126),(891,307,127),(902,307,127),(863,350,126)],.07,1.16)
    pipe('fairing',1.3,[(732,280,111*d),(766,274,124*d),(835,294,134*d),(897,303,124*d)],9,3)
    pipe('trim',1.1,[(786,353,103*d),(865,354,117*d),(899,322,119*d),(915,303,113*d)],7,3)
    side('satin',[(846,274,87),(870,273,77),(900,285,81),(925,302,88),(882,292,101)],1,4)
    side('black',[(864,278,94),(879,279,91),(900,292,94),(882,288,99)],.5,1)
    bolt(900,287,84*d,2.3,d)
    disc('alloy',840,324,128*d,12.4,5,40)
    disc('black',840,324,131*d,11.7,2,36)
    ring('chrome',840,324,132*d,10.2,.8,.9,40)
    for i in range(3):
        a=i*tau/3-pi/2
        for q in (-1,1):
            pipe('machined',.55,[orbit(840,324,9,a,d*133),orbit(840,324,5,a+.36*q,d*133),orbit(840,324,6,a+pi-.28*q,d*133)],6)
    # A flush, raked lettering insert, parallel to the leading edge of the stripe.
    side('ink',[(872,350,121),(906,309,122),(920,310,122),(884,351,121)],.82,3.7)
    inscription('MT-09','machined',lambda u,v:(896+u*d*24-v*3.6,330-u*d*28-v*3,d*(123.8+u*d*.7)))
    pipe('black',1.65,[(642,389,65*d),(686,401,75*d),(714,394,86*d),(781,359,102*d),(815,351,116*d)],8,4)

group('stock_seat')
foam=cross([(0,0),(.014,.51),(.09,.89),(.17,.982),(.26,1),(.69,.96),(.9,.91),(.98,.76),(1,0)])
loft('saddle',[(467,311,328,68),(484,310,352,77),(511,318,368,85),(568,331,374,81),(622,336,385,72),(651,335,394,69),(694,354,381,75),(710,366,370,72)],foam,4)
group('stock_passengerSeat')
loft('saddle',[(346,285,293,45),(352,276,295,56),(419,284,312,72),(473,288,337,80),(495,300,341,75),(505,318,332,67)],foam,4)
for d in sides:
    pipe('trim',1.45,[(355,282,54*d),(405,288,71*d),(468,295,80*d),(497,318,75*d)],8,3)
pipe('trim',3.7,[(449,304,-81),(462,287,-62),(466,284,0),(462,287,62),(449,304,81)],10,4)
group('tail')
loft('trim',[(316,290,294,36),(346,283,324,55),(394,297,348,63),(454,308,369,69),(514,365,419,65),(532,387,418,62)],foam)
for d in sides:
    side('graphite',[(368,291,60),(430,303,80),(468,313,85),(505,365,85),(545,414,72),(503,408,80),(412,343,72)],2,7)
    side('satin',[(373,298,66),(420,308,83),(435,354,80),(410,340,75)],.9,2)
    side('ink',[(431,313,85),(471,322,90),(524,396,82),(495,388,87)],1,2)
    side('cover',[(319,287,39),(370,289,61),(414,349,69),(351,327,59)],1.5,5)
    pipe('fairing',1.55,[(376,293,d*63),(424,303,d*82),(472,314,d*86),(499,343,d*87)],8,3)
    side('satin',[(412,317,82),(427,319,86),(502,402,84),(482,384,84)],1.8,4)
group('stock_tailLight')
plate('stop',[(313,289),(350,294),(365,312),(343,305)],0,93,2)
group('stock_plate')
box('trim',292,350,0,98,13,35,3)
plate('anodised',[(213,354),(219,347),(241,344),(285,344),(309,353),(277,359),(230,360)],0,52,3)
box('trim',229,369,0,13,23,41,3)
plate('trim',[(211,360),(215,348),(347,338),(397,332),(383,352),(252,363),(225,451),(214,455),(239,360)],0,32,2)
box('cover',264,356,0,51,15,95,2)
plate('black',[(248,368),(256,369),(222,455),(213,456)],0,91,1)
plate('alloy',[(240,388),(242,388),(217,449),(215,449)],0,87,.3)
box('stop',236,384,0,7,9,37)
for d in sides:
    for key,x,y,z,Z in [('rear',267,366,34,68),('front',936,392,93,140)]:
        group('stock_'+key+'Signal')
        rod('trim',4,(x,y,d*z),(x,y,d*Z),10)
        box('anodised',x,y,d*(Z-6),14,14,32,6)
        sense=1 if key=='front' else -1
        box('lens',x+sense*5,y,d*(Z-6),6,10,30,2.7)
        box('alloy',x+sense*8,y,d*(Z-6),2,6.2,24,1)
        box('reflector',x+sense*9,y,d*(Z-6),1.6,3.4,22,.45)
        for j in range(4):
            box('lens',x+sense*10,y,d*(Z-13+5*j),1.1,3,1.2,.2)
        disc('iron',x,y,d*(Z-21),6.3,5,16,.7)
# Projector and side winglets
group('head')
loft('trim',[(936,302,334,36),(956,279,343,47),(982,280,346,57),(995,296,348,50),(1029,354,362,8)],cross([(0,0),(.1,.72),(.28,1),(.87,.91),(1,0)]),3)
nose=[
    [(973,302),(1003,305),(1026,316),(1029,321),(1036,335),(1043,353),(1043,358),(1034,362),(987,352)],
    [(972,298),(1005,305),(1026,316),(1029,321),(1036,335),(1043,353),(1043,358),(1030,361),(986,353)],
    [(969,290),(1005,302),(1025,316),(1028,321),(1033,335),(1040,350),(1038,356),(1023,361),(985,353)],
    [(967,284),(996,280),(1015,294),(1022,309),(1029,335),(1037,349),(1034,355),(1020,359),(986,352)],
    [(967,280),(987,278),(1008,287),(1016,302),(1023,325),(1029,345),(1024,352),(1006,357),(980,346)],
    [(955,294),(979,285),(999,294),(1011,300),(1012,318),(1010,337),(1004,345),(991,350),(968,335)],
    [(952,297),(969,293),(985,296),(998,300),(1003,317),(997,332),(986,339),(973,342),(960,329)],
    [(949,301),(958,298),(973,299),(984,302),(987,316),(981,328),(978,332),(966,329),(958,324)]]
rows=[[(x,y,z) for x,y in row] for z,row in zip([0,12,19,23,41,58,66,69],nose)]
skin('fairing',[[(x,y,-z) for x,y,z in row] for row in rows[:0:-1]]+rows)
plate('trim',[(967,279),(979,257),(992,251),(1006,267),(1014,289),(986,288)],0,45,3.8)
for d in sides:
    side('trim',[(976,324,68),(995,329,67),(1026,345,45),(1041,354,17),(1033,363,15),(1003,355,52),(986,345,64)],1.3,4)
    side('casting',[(993,347,63),(1026,358,42),(1042,360,8),(1024,374,9),(1006,361,52)],.84,5)
    side('anodised',[(976,278,26),(990,258,29),(1008,273,29),(1015,289,24),(1005,287,28)],1.5,4)
    bolt(997,275,31*d,2.25,d)
    rod('black',4.8,(995,276,30*d),(996,256,29*d),12)
    path=[(989,334,66*d),(1000,339,63*d),(1012,344,57*d),(1031,352,40*d),(1040,356,18*d)]

    pipe('lens',4.65,path,12,2)
    pipe('reflector',2.6,[(x+3,y+1,z+d*1.1) for x,y,z in path],10,3)
    pipe('led',1.35,[(x+4.6,y+.75,z+d*2.25) for x,y,z in path],10,3)
    for x,y,z in [(980,278,41),(966,301,62),(989,350,52)]:
        bolt(x,y,z*d,2.25,d)
    side('satin',[(977,273,33),(988,256,30),(1000,259,32),(994,277,36)],1.1,4)
    bolt(993,276,43*d,2.5,d)
    pipe('iron',2.3,[(965,331,d*44),(976,356,40*d),(1006,378,27*d),(1033,360,23*d)],8,3)
def windowpoint(a,u,v):
    return (1019+a+.53*v,302+v,u*(1-v*.012))
def aperture(m,width,height,a,b):
    contour=[(-.81,-1),(.81,-1),(1,-.71),(1,.71),(.81,1),(-.81,1),(-1,.71),(-1,-.71)]
    skin(m,[[windowpoint(x,w*width,v*height) for w,v in contour] for x in (a,b)],b=.7)
aperture('trim',21,13,-8,1)
aperture('anodised',18.8,11.7,1,2)
aperture('black',16.4,10.2,2,3)
for radius,depth,m in [(9.2,3.8,'casting'),(8.6,4.6,'lens'),(7.1,5.2,'black'),(5.9,5.9,'lcd'),(4.9,6.6,'lens')]:
    rod(m,radius,windowpoint(depth-1.3,0,0),windowpoint(depth+.1,0,-.6),32)
for d in sides:
    rod('reflector',.72,windowpoint(6.4,4*d,-4),windowpoint(6.4,2*d,-5),6)
    rod('machined',1,windowpoint(4,12*d,-7),windowpoint(4,10*d,5),8)
    rod('black',5,(969,268,33*d),(988,293,34*d))
    bolt(977,262,39*d,3.1,d)

# Display and wiring
plate('black',[(948,261),(985,220),(999,232),(965,279)],0,84,4)
plate('trim',[(961,261),(992,228),(1000,235),(978,265)],0,78,2.5)
plate('anodised',[(962,257),(992,232),(997,235),(978,261)],0,57,1.5)
for d in sides:
    rod('iron',7.4,(990,249,24*d),(999,254,24*d),16)
    rod('black',6,(996,252,24*d),(1001,257,24*d),16)
    rod('machined',2.8,(998,254,24*d),(1002,258,24*d),6)
    rod('anodised',1.6,(1000,257,24*d),(1003,259,24*d),6)
plate('lcd',[(949,260),(982,221),(985,224),(953,263)],0,72,1)
for y in (238,243,248):rod('stripe',.5,(967+(244-y)*.9,y,-24),(967+(244-y)*.9,y,6))
rod('trim',9,(974,263,0),(947,306,0))
group('stock_handlebar')
pipe('anodised',6,[(844,222,-202),(858,222,-153),(891,223,-107),(919,251,-43),(919,251,43),(891,223,107),(858,222,153),(844,222,202)],16,4)
for d in sides:
    group('controls')
    rod('iron',8,(948,285,18*d),(917,249,18*d),12)
    box('anodised',917,248,19*d,21,18,12,3)
    box('cover',871,222,139*d,28,29,17,4)
    box('trim',875,225,131*d,27,17,14,4)
    rod('chrome',3.2,(873,212,d*133),(873,217,d*133),8)
    bolt(866,224,148*d,2,d)
    box('stop' if d>0 else 'iron',866,209,139*d,9,6,9,1)
    pipe('trim',2.1,[(865,230,145*d),(881,244,113*d),(912,246,69*d),(945,279,45*d),(941,348,25*d)],8,4)
    group('stock_grip')
    rod('rubber',8,(840,222,d*201),(870,222,d*149),18)
    disc('anodised',842,222,d*203,8.5,7,16,1.2)
    bolt(842,222,d*207,3,d)
    for j in range(15):
        disc('tread',843+j*1.69,222,d*(198-j*3),8.15,1.2,12)
    group('stock_levers__'+('right' if d>0 else 'left'))
    pipe('machined',3.3,[(882,224,d*130),(903,231,d*143),(909,233,d*159),(895,234,d*197)],12,4)
    rod('machined',3.3,(895,234,d*197),(892,234,d*202),12)
    disc('machined',892,234,d*202,4,5,12,.8)
    group('stock_mirror')
    pipe('anodised',2.85,[(878,213,d*122),(880,187,d*124),(877,165,d*149),(877,136,d*178)],12,4)
    rod('black',5,(878,217,d*122),(879,201,d*122))
    for j in range(5):rod('iron',5.5,(879,201+j*2.8,d*122),(879,202+j*2.8,d*122),12)
    # swept asymmetric mirror shell
    def shell(m,off,scale):
        shape=[(139,144),(146,132),(185,102),(205,99),(216,105),(211,133),(201,144),(174,143)]
        smooth=curve([shape[-1]]+shape+[shape[0],shape[1]],4)[4:-5]
        skin(m,[[(off+dx+.07*(z-179),124+(y-124)*f*scale,d*(179+(z-179)*f*scale)) for z,y in smooth] for dx,f in [(-2,.91),(0,1),(7,.99),(15,.71),(18,.48),(20,.24)]],b=.55)
    shell('trim',864,1)
    rod('black',6.5,(876,141,d*177),(875,133,d*179))
    rod('cover',7,(878,204,d*122),(878,211,d*122),6)
    group('controls')
    rod('iron',6,(878,215,d*122),(888,224,d*123),12)
    disc('trim',10+868,223,128*d,10,11,20,1)
    rod('machined',4,(882,216,130*d),(882,230,130*d),6)
    pipe('black',2.9,[(879,225,d*133),(912,234,d*108),(939,252,72*d),(943,289,57*d)],9,4)
    pipe('trim',2,[(865,222,d*139),(890,218,d*122),(938,236,80*d),(942,272,47*d)],9,4)
    for j in range(3):
        box('vinyl',857,217+6*j,140*d,3.2,3,8,1)
    pipe('alloy',3,[(881,223,d*132),(895,229,d*137),(908,235,d*143),(911,235,d*150)],10,2)
    for j in range(3):
        rod('iron',10,(871+j*3,222,d*(150-j*4)),(872+j*3,222,d*(148-j*4)),16)
    group('stock_mirror')
    shell('chrome',862.7,.91)
group('controls')
rod('anodised',4,(879,217,122),(901,206,116))
for m,r,y,h in [('black',13,179,6),('oil',12,185,18),('anodised',12,202,6)]:
    rod(m,r,(901,y,116),(901,y+h,116),18,.7)

# Intake louvres, cables, fixings and perimeter stitching
for d in sides:
    group('tank')
    for i in range(6):
        x=799+10*i
        pipe('black',1.65,[(x,251+.22*(x-800),24*d),(x+9,253+.245*(x-800),41*d)],8)
    group('chassis')
    for i in range(3):
        pipe('anodised',2.8,[(754,411,70*d),(781,391,67*d),(855,381-i*4,69*d),(899,349-i*5,75*d)],9,4)
    for i in range(7):
        u=746+10*i
        rod('iron',1.8,(u,477-7*i,86*d),(u+19,496-7*i,86*d),9)
    group('stock_seat')
    pipe('trim',.97,[(494,320,81*d),(537,330,85*d),(597,340,79*d),(644,342,71*d),(692,359,77*d)],8,4)
    group('fork')
    rod('anodised',3,(1034,561,d*58),(1051,552,d*58))
    for x,y in [(1014,594),(1030,559),(1064,546),(990,375),(950,293)]:
        bolt(x,y,63*d,2.8,d)

group('controls')
pipe('trim',2.3,[(905,205,116),(908,211,107),(896,216,120),(882,219,120)],9,3)
for i in range(8):
    t=i*tau/8
    rod('iron',1,(901+12.55*sin(t),180,116+12.55*cos(t)),(901+12.55*sin(t),184,116+12.55*cos(t)),7)
for j in range(2):
    rod('black',2,(891,188+5*j,123),(899,188+5*j,128),6)
for d in sides:
    for i in (-1,1):
        rod('alloy',2.65,(917+i*5,236,d*19),(917+i*5,240,d*19),6)
    for j in range(2):
        bolt(957+j*13,256-j*16,39*d,1.6,d)
    group('stock_passengerSeat')
    bolt(467,304,80*d,3.6,d)
    disc('trim',467,304,79*d,6,2,20)
    group('stock_seat')
    for j in range(25):
        x=520+4.6*j
        y=326+(x-520)*.118
        z=d*(85-(x-520)*.12)
        rod('piping',.36,(x,y,z),(x+2.8,y+.36,z-.29*d),5)
    group('stock_plate')
    side('iron',[(226,362,15),(301,338,16),(329,343,17),(251,375,16),(233,410,16)],2,5)
    bolt(258,353,18*d,3,d)
    bolt(285,347,17*d,3,d)
    group('stock_exhaust')
    for j in range(23):
        a=j*3.8
        rod('bronze',.7,(572+a,643+a*.051,70*d),(573.3+a,641+a*.051,70*d),5)
    for j in range(2):
        rod('iron',9,(576+j*19,656,48*d),(573+j*19,665,53*d),16)
        rod('black',7.55,(575+j*19,663,52*d),(573+j*19,666,54*d),16)

# Front ABS tone wheel, cast stator case and routed harness on chain side
group('frontWheel')
ring('iron',1087,593.5,-43,33,7,1,72)
for j in range(36):
    a=tau*j/36
    rod('alloy',.64,orbit(1087,593.5,30,a,-43.9),orbit(1087,593.5,36,a,-43.9),6)
group('controls')
for d in sides:
    for j in range(4):
        box('iron',865+j*4,219,146*d,2,5,3,.36)
# CP3 castings and plumbing. Construction outlines follow the left and right
# MY24 side elevations separately. They are visual estimates of the housings.
def cp3_detail():
    def turned(m,x,y,d,profile,n=36):
        skin(m,[[orbit(x,y,r,j*tau/n,d*h) for j in range(n)] for h,r in profile])

    def cast(m,pts,d,back,front,shrink=.94):
        # Two draft angles leave a broad highlight on the edge of the casting.
        x=sum(u for u,v in pts)/len(pts)
        y=sum(v for u,v in pts)/len(pts)
        skin(m,[[(x+(u-x)*k,y+(v-y)*k,d*z) for u,v in pts] for z,k in
                [(back,1),(front-2,1),(front-.5,.5+.5*shrink),(front,shrink)]])

    def screw(x,y,d,z,r=2.7,stand=5):
        # Cast boss, metal flange and socket in the face of the hex head.
        turned('iron',x,y,d,[(z-stand,r*1.88),(z-.6,r*1.65),(z,r*1.5)],10)
        disc('alloy',x,y,d*(z+.17),1.2*r,.65,10)
        turned('machined',x,y,d,[(z+.38,r),(z+1.9,r),(z+2.26,.8*r)],6)
        disc('trim',x,y,d*(z+2.32),r*.44,.24,6)

    def rib(m,pts,d,z,r=1.35):
        pipe(m,r,[(x,y,d*z) for x,y in pts],7)

    group('cp3')
    cast('iron',[(631,525),(668,491),(694,473),(720,463),(762,459),
                 (806,475),(854,497),(849,524),(810,578),(775,626),
                 (684,621),(650,594)],1,-69,69)
    plate('cover',[(657,539),(694,523),(807,525),(841,551),(825,597),
                   (806,618),(759,629),(691,626),(657,590)],0,149,5)
    # Inclined cylinder casting under the twin-spar frame.
    plate('iron',[(711,486),(762,439),(789,412),(833,409),(861,429),
                  (867,468),(822,520),(777,553)],0,147,4)
    for d in sides:
        cast('cover',[(740,499),(773,456),(797,424),(824,415),(846,428),
                      (853,473),(812,517),(779,539)],d,71,80)
        rib('iron',[(748,510),(784,460),(793,432),(803,424),(821,420),
                    (837,427),(845,448),(846,470),(810,511)],d,79.6,1.9)
        rib('iron',[(784,460),(799,442),(809,440),(823,452),(837,453)],d,80)
        rib('casting',[(762,479),(812,515)],d,80,.87)
        for x,y in [(794,473),(817,490)]:
            u,v=(x-14,y+19)
            rod('iron',3.45,(u,v,80*d),(x,y,80*d),9)
            rod('alloy',2.55,(x-1,y+1.36,80*d),(x+1,y-1.36,80*d),6)
        turned('iron',824,472,d,[(78,8),(83,7),(84,6)],14)
        disc('trim',824,472,d*84.2,3.6,.55,12)
        screw(796,424,d,83)
        plate('trim',[(709,439),(738,421),(764,451),(743,477)],d*46,29,1.7)
        pipe('rubber',2.3,[(694,423,d*62),(710,455,d*60),
                           (745,475,d*73),(752,500,d*68)],8,3)
        pipe('trim',1.6,[(710,423,d*63),(713,454,d*62),
                         (747,471,d*71),(760,506,d*72)],7,3)
        box('anodised',717,456,d*61,11,8,12)
        # Joint between cylinder block and oil pan.
        cast('iron',[(692,571),(780,580),(797,607),(784,625),
                     (760,635),(691,627),(680,610)],d,67,76)
        rib('casting',[(673,604),(697,620),(754,625),(786,613)],d,75,.95)
        for x,y in [(703,620),(752,624),(778,615)]:
            screw(x,y,d,77,2.45)
    # Oil pan and drain boss. The low finned section is on the chain side.
    cast('cover',[(717,591),(780,587),(781,643),(773,663),
                  (728,664),(722,654)],-1,26,77)
    for x in (729,750,771):
        rib('iron',[(x-1,598),(x,637),(x,661)],-1,76,1.9)
        rod('casting',3.6,(x,610,-76),(x,623,-76),9)
        rod('alloy',2.6,(x,622,-76),(x,624,-76),6)
    rib('iron',[(721,616),(780,616)],-1,76,2)
    rod('iron',8,(768,618,58),(768,630,65),12)

    # Right-hand clutch shell, domed centre and release arm.
    cast('cover',[(646,511),(660,486),(687,474),(705,474),(729,488),
                  (748,513),(745,548),(735,566),(734,601),(718,616),
                  (688,612),(663,584),(651,552)],1,66,88)
    turned('trim',697,527,1,[(85,49),(88,50),(89,50),(90,47)],46)
    turned('cover',697,527,1,[(89,48),(91,48.6),(95,47.4),(99,44),
                              (102,38),(104,30),(105,23),(105,21)],48)
    turned('iron',697,527,1,[(104,23),(105.6,22.5),(106.1,21),(106.5,17)],36)
    pipe('cover',1.64,[(696,573,96),(695,565,101),(696,553,104),
                       (698,542,106),(703,525,106),(711,515,106),
                       (719,505,103),(737,499,99)],8,2)
    rod('cover',10,(719,510,91),(745,494,95),14)
    rod('iron',7,(739,498,95),(750,491,96),12)
    rod('casting',3.1,(747,493,96),(758,486,97),8)
    pipe('rubber',2,[(756,487,97),(763,468,90),(754,441,85),
                     (736,426,76),(733,398,68)],8,3)
    cast('iron',[(664,558),(711,569),(733,559),(737,583),(727,607),
                 (715,613),(689,611),(669,593)],1,85,91)
    turned('trim',712,585,1,[(90,12.7),(92,12.2),(93,11.2)],24)
    disc('oil',712,585,93,8.9,.8,20)
    disc('cover',712,585,93.6,8.2,.9,20)
    rib('iron',[(710,578),(714,591)],1,94,1.6)
    rib('cover',[(673,568),(679,589),(692,603),(717,605),(727,601)],1,91,1.6)
    for x,y in [(649,521),(665,490),(694,476),(732,494),(746,515),
                (743,535),(735,560),(734,587),(718,612),(690,609),
                (669,588),(661,559)]:
        screw(x,y,1,93,2.6,10)
    # The small crankshaft-end cover has an irregular perimeter and radial webs.
    cast('iron',[(737,569),(744,535),(759,523),(793,520),(813,544),
                 (815,571),(784,585),(750,592)],1,68,90)
    cast('cover',[(738,562),(745,535),(760,524),(792,520),(813,546),
                  (812,570),(781,581),(749,589)],1,87,96)
    turned('cover',771,551,1,[(94,25),(97,24),(100,21),(101,17.6),
                              (105.6,15.5),(106,14)],36)
    turned('iron',771,551,1,[(105.5,15.1),(106.2,14.4),(106.4,13.7)],32)
    # Embossed lettering is cast into the small cover, not applied as a decal.
    glyph={
        'Y':[[(-1.2,-1.8),(0,0),(1.2,-1.8)],[(0,0),(0,1.8)]],
        'A':[[(-1.2,1.8),(0,-1.8),(1.2,1.8)],[(-.7,.5),(.7,.5)]],
        'M':[[(-1.3,1.8),(-1.3,-1.8),(0,.4),(1.3,-1.8),(1.3,1.8)]],
        'H':[[(-1.1,-1.8),(-1.1,1.8)],[(1.1,-1.8),(1.1,1.8)],[(-1.1,0),(1.1,0)]]}
    for i,ch in enumerate('YAMAHA'):
        for stroke in glyph[ch]:
            rib('cover',[(771+(i-2.5)*3.48+u,551+v) for u,v in stroke],1,106.43,.335)
    for x,y in [(745,532),(791,524),(810,547),(808,568),(781,581),(753,586),(738,560)]:
        rib('iron',[(771+(x-771)*.54,551+(y-551)*.54),(x,y)],1,95.5)
        screw(x,y,1,97,2.65,11)
    pipe('black',2.15,[(749,621,75),(760,602,88),(773,592,91),
                       (843,566,81),(865,561,67),(860,520,58)],8,3)
    pipe('rubber',1.6,[(747,615,75),(756,601,88),(772,590,90),
                       (841,563,81),(859,556,68),(856,529,54)],7,3)
    for x,y,z in [(762,599,89),(829,570,82)]:
        rod('trim',3.35,(x-2,y+1,z),(x+2,y-1,z),8)

    # Left-hand alternator, cast webs and inspection screw.
    cast('iron',[(706,528),(714,496),(727,484),(750,484),(785,506),
                 (795,533),(792,576),(776,599),(742,604),(720,588)],-1,69,90)
    cast('cover',[(708,531),(720,498),(738,487),(755,490),(783,508),
                  (792,543),(787,578),(769,598),(744,600),(722,586)],-1,88,96)
    turned('iron',754,558,-1,[(91,38),(97,38),(99,37.6),(103,35.8),
                              (106,31),(108.7,21),(109,14)],46)
    turned('trim',754,558,-1,[(108,14),(110,13.6),(111,12)],24)
    turned('cover',754,558,-1,[(110,11),(111.4,10.6),(111.8,10)],24)
    disc('black',754,558,-112,3,.55,6)
    for pts in [[(775,505),(762,509),(750,520),(744,519),(742,494)],
                [(721,500),(739,522),(751,519),(764,524),(780,515)],
                [(714,534),(720,513),(731,524),(733,528)]]:
        rib('iron',pts,-1,96,1.7)
    for a in (3.5,3.97,4.64,5.39):
        pipe('iron',1.68,[orbit(754,558,r,a,-z) for r,z in
                           [(21,108),(32,105.6),(38,98),(40,93)]],7)
    for x,y in [(712,535),(721,499),(757,491),(779,507),
                (793,539),(786,578),(768,598),(738,600),(712,575)]:
        screw(x,y,-1,97,2.7,11)
    # Front sprocket housing, shifter rod and the water pump.
    cast('cover',[(644,502),(672,483),(699,484),(708,502),
                  (692,590),(659,586),(650,570)],-1,60,85)
    rib('iron',[(656,538),(668,529),(686,530),(694,536),(686,575)],-1,84,2.2)
    turned('iron',682,551,-1,[(82,14),(87,12),(87.6,10)],18)
    for x,y in [(655,518),(682,488),(696,497),(668,585)]:
        screw(x,y,-1,86)
    rod('iron',3.3,(707,520,-89),(693,618,-87),9)
    rod('alloy',2,(702,558,-89),(698,592,-88),9)
    rod('casting',4,(704,553,-89),(703,559,-89),8)
    rod('casting',4,(698,590,-88),(697,597,-88),8)
    for x,y in [(707,520),(693,618)]:
        disc('iron',x,y,-90,7.5,14,12)
        screw(x,y,-1,97)
    rod('iron',5,(692,616,-86),(666,599,-78),8)
    cast('iron',[(786,501),(820,510),(841,534),(828,568),
                 (812,574),(791,564),(785,540)],-1,66,92)
    turned('cover',815,538,-1,[(90,21),(94,20),(97,17),(98,15)],24)
    for x,y in [(790,507),(812,515),(834,524),(829,566),(811,560),(790,535)]:
        screw(x,y,-1,95,2.6,10)
    rod('cover',10.8,(813,540,-95),(837,533,-97),14)
    rod('iron',12,(837,533,-97),(843,531,-97),14)
    rod('black',12,(791,595,-49),(825,595,-49),16)
    rod('casting',12.5,(817,595,-49),(822,595,-49),16)

    # Different routing on each side of the radiator, with crimped bands.
    def hose(points,radius,grooves):
        route=curve(points,4)
        pipe('rubber',radius,route,12)
        for i in (2,len(route)-3):
            c=route[i]
            axis=(route[i+1]-route[i-1]).normalized()
            rod('alloy',radius+.47,c-axis*1.7,c+axis*1.7,14)
            sign=1 if c.z>0 else -1
            block=c+V((0,0,(radius+.22)*sign))
            rod('casting',1.8,block-V((0,3,0)),block+V((0,3,0)),8)
        for i in range(3,len(route)-3,grooves):
            c=route[i]
            axis=(route[i+1]-route[i-1]).normalized()
            rod('trim',radius+.24,c-axis*.65,c+axis*.65,10)
    hose([(842,518,70),(852,528,80),(861,545,86),(873,555,90),
          (887,553,93),(893,544,95),(897,529,96)],7.1,1)
    hose([(835,533,-97),(846,530,-97),(858,528,-93),(865,527,-83),
          (862,520,-71),(852,509,-63)],8,2)
    hose([(893,526,-94),(888,549,-95),(879,567,-92),(861,578,-85),
          (838,589,-79),(821,594,-70),(816,594,-54)],7.7,1)
    # Thin fins stand just proud of the core at the same rake as its front edge.
    group('chassis')
    def core(y,z):
        return (974.14-69*(y-402)/136,y,z)
    for i in range(47):
        y=411+i*2.6
        rod('iron',.64,core(y,-99),core(y,99),6)
    for i in range(-92,93,8):
        rod('trim',.58,core(411,i),core(531,i),6)
    for d in sides:
        rib('trim',[(919,427),(913,449),(893,498),(885,518),(887,530)],d,116,2.7)
        cast('iron',[(919,430),(934,420),(969,422),(963,435),
                     (915,536),(891,530),(892,520)],d,116,121)
        rib('casting',[(922,433),(932,430),(958,436)],d,120.6,1.25)
        for x,y in [(920,421),(904,532)]:
            screw(x,y,d,121,2.45,8)
        # Frame bosses and front engine hanger.
        for x,y,r in [(863,497,5),(647,492,7),(637,552,7),(726,431,6)]:
            turned('iron',x,y,d,[(80,2*r),(86,1.88*r),(89,1.56*r)],18)
            ring('casting',x,y,d*89.4,1.52*r,.94,.95,20)
        rib('iron',[(609,487),(611,510),(628,535),(637,539)],d,82,2)
        rib('cover',[(900,414),(891,432),(873,496)],d,83,1.85)
    group('fork')
    # ABS lead follows the brake hose and the fork brace.
    pipe('rubber',1.26,[(1034,563,-58),(1022,537,-63),(995,510,-70),
                        (978,481,-68),(977,466,-65),(1002,426,-50),
                        (994,396,-34),(968,361,-34)],7,3)
    for d in sides:
        pipe('rubber',1.45,[(1025,566,56*d),(1018,555,58*d),(1006,532,63*d),
                            (981,494,67*d),(978,470,67*d),(991,435,54*d),
                            (1000,419,50*d),(989,390,41*d),(967,366,33*d)],7,3)
        rod('iron',3.2,(976,477,66*d),(980,484,66*d),9)
        rod('alloy',3,(1021,572,58*d),(1018,565,59*d),8)
    group('controls')
    # Front brake reservoir feed and wiring below the instruments.
    pipe('rubber',2.3,[(901,202,116),(907,208,119),(922,214,115),
                       (920,225,114),(894,225,124),(880,221,132)],9,4)
    for d in sides:
        rod('iron',5.1,(883,225,d*128),(895,226,d*118),10)
        pipe('black',1.4,[(884,223,134*d),(910,235,103*d),(939,241,58*d),
                          (962,256,21*d),(967,273,19*d)],7,3)
        pipe('rubber',2.65,[(938,252,d*35),(946,266,d*39),
                            (959,270,d*43),(969,258,d*34)],9,3)
        for x,y in [(950,266),(963,264)]:
            screw(x,y,d,40,1.85,9)

cp3_detail()

# Consolidate by replaceable assembly, finish, and edge radius.
assemblies=defaultdict(list)
for (name,m,b),(v,f) in parts.items():
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata([((x-734)*.00202,-z*.00202,(742-y)*.00202) for x,y,z in v],[],f)
    bm=bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
    if b:
        edges=[e for e in bm.edges if e.is_manifold and e.calc_face_angle()>.59]
        if edges:
            bmesh.ops.bevel(bm,geom=edges,offset=b*.00202,segments=2,affect='EDGES',clamp_overlap=True)
    for face in bm.faces:face.smooth=True
    for e in bm.edges:
        if e.is_manifold and e.calc_face_angle()>.79:e.smooth=False
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    assemblies[name,m].append(mesh)
for (name,m),meshes in assemblies.items():
    label=name+'__'+m
    bm=bmesh.new()
    for mesh in meshes:bm.from_mesh(mesh)
    data=bpy.data.meshes.new(label)
    bm.to_mesh(data)
    bm.free()
    data.update()
    obj=bpy.data.objects.new(label,data)
    obj.data.materials.append(mats[m])
    scene.collection.objects.link(obj)
    obj.select_set(True)
# Bake a small directional occlusion term into vertex colours for the web.
# Blender Cycles still computes its own light transport for the studio still.
from mathutils.bvhtree import BVHTree
points=[]
polygons=[]
for obj in scene.objects:
    data=obj.data
    base=len(points)
    points.extend(v.co.copy() for v in data.vertices)
    polygons.extend(tuple(base+i for i in f.vertices) for f in data.polygons)
tree=BVHTree.FromPolygons(points,polygons)
rays=[]
for i in range(54):
    z=2*(i+.5)/54-1
    r=sqrt(1-z*z)
    rays.append(V((cos(i*2.39996)*r,sin(i*2.39996)*r,z)))
for obj in scene.objects:
    data=obj.data
    ao=data.color_attributes.new(name='Contact',type='BYTE_COLOR',domain='POINT')
    data.color_attributes.active_color=ao
    values=[]
    for v in data.vertices:
        normal=v.normal
        source=v.co+normal*.00125
        total=0
        occ=0
        for direction in rays:
            facing=normal.dot(direction)
            if facing<.025: continue
            total+=facing
            dist=tree.ray_cast(source,direction,.235)[3]
            if dist is not None:occ+=facing*(1-dist/.235)**1.33
        values.append(max(.10,(1-occ/max(total,.001))**1.52))
    for _ in range(2):
        weighted=[x*2 for x in values]
        weights=[2]*len(values)
        for e in data.edges:
            a,b=e.vertices
            weighted[a]+=values[b]
            weighted[b]+=values[a]
            weights[a]+=1
            weights[b]+=1
        values=[w/c for w,c in zip(weighted,weights)]
    for i,value in enumerate(values):ao.data[i].color=(value,value,value,1.)

print('Mesh count',len(assemblies),'faces',sum(len(o.data.polygons) for o in scene.objects))
bpy.ops.export_scene.gltf(filepath=str(root/'studio/mt09-source.glb'),export_format='GLB',use_selection=True,export_yup=True,export_vertex_color="ACTIVE",export_materials='EXPORT',export_extras=False,export_animations=False)
def point(obj,target):
    obj.rotation_euler=(V(target)-obj.location).to_track_quat('-Z','Y').to_euler()
def softbox(name,loc,power,color,size,height):
    lamp=bpy.data.lights.new(name,'AREA')
    lamp.shape='RECTANGLE'
    lamp.energy=power
    lamp.color=color
    lamp.size=size
    lamp.size_y=height
    obj=bpy.data.objects.new(name,lamp)
    scene.collection.objects.link(obj)
    obj.location=loc
    point(obj,(0,0,.55))
softbox('Overhead',(-.7,-1.1,3.3),180,(.93,.95,1),3,.55)
softbox('Fill',(2.8,-2,1.6),105,(.83,.88,1),1.4,2.2)
softbox('Softbox',(-2.2,-1.8,1.42),64,(1,.94,.91),.48,1.86)
softbox('Rim',(-.9,1.3,1.8),225,(.44,.61,1),2.25,.6)
softbox('Strip',(2.5,1.5,1.22),115,(.84,.93,1),.42,2.2)
softbox('Bounce',(0,-.6,-1),19,(.7,.75,.88),2,1)
camera=bpy.data.objects.new('Camera',bpy.data.cameras.new('Camera'))
scene.collection.objects.link(camera)
scene.camera=camera
camera.location=(2.82,3.98,1.76)
point(camera,(0,0,.638))
camera.data.lens=78
scene.world=bpy.data.worlds.new('Studio')
scene.world.use_nodes=True
env=scene.world.node_tree.nodes.new('ShaderNodeTexEnvironment')
env.image=bpy.data.images.load(str(root/'toeffcheck/img/studio/studio_small_09_1k.hdr'))
env.image.pack()
world_bg=scene.world.node_tree.nodes.get('Background')
world_bg.inputs['Strength'].default_value=.38
scene.world.node_tree.links.new(env.outputs['Color'],world_bg.inputs['Color'])
# Fine roughness and relief are applied after GLB export. The web viewer shades them in object space.
for name,frequency,strength,depth in [('saddle',690,.36,.00075),('rubber',465,.17,.00039),('iron',780,.16,.00035),('cover',850,.22,.00025),('trim',890,.135,.00023),('brushed',1300,.19,.00018),('vinyl',645,.25,.00043)]:
    t=mats[name].node_tree
    coords=t.nodes.new('ShaderNodeTexCoord')
    noise=t.nodes.new('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value=frequency
    noise.inputs['Detail'].default_value=2.4
    bump=t.nodes.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value=strength
    bump.inputs['Distance'].default_value=depth
    t.links.new(coords.outputs['Object'],noise.inputs['Vector'])
    t.links.new(noise.outputs['Fac'],bump.inputs['Height'])
    t.links.new(bump.outputs['Normal'],t.nodes.get('Principled BSDF').inputs['Normal'])
scene.render.engine='CYCLES'
scene.cycles.samples=24
scene.cycles.max_bounces=4
scene.cycles.use_denoising=True
scene.render.film_transparent=True
scene.render.image_settings.file_format='PNG'
scene.render.image_settings.color_mode='RGBA'
scene.render.resolution_percentage=100
scene.render.resolution_x=2040
scene.render.resolution_y=1360
scene.view_settings.look='AgX - Medium High Contrast'
scene.render.filepath='//mt09-studio.png'
bpy.ops.object.select_all(action='DESELECT')
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(root/'studio/mt09.blend'),compress=True)
if '--quick' in sys.argv:
    scene.cycles.samples=4
    scene.render.resolution_percentage=50
if '--render' in sys.argv:
    bpy.ops.render.render(write_still=True)

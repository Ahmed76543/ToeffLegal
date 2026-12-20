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
finish('graphite','494a51',.49,.25,.68)
finish('rim','09e9ef',.28,.235,.54)
finish('satin','30333c',.58,.28,.45)
finish('ink','323340',.5,.285,.4)
finish('stripe','11f5f6',.27,.24,.35)
finish('rubber','202126',.03,.63)
finish('tread','07070a',0,.83)
finish('saddle','212026',0,.68)
finish('trim','17191e',.15,.37)
finish('black','101116',.32,.3)
finish('iron','39393d',.59,.38)
finish('casting','55565d',.61,.35)
finish('cover','313237',.47,.34)
finish('anodised','272932',.78,.235)
finish('alloy','9297a2',.79,.3)
finish('machined','c4c6c7',.87,.235)
finish('chrome','dce0e6',.97,.13)
finish('titanium','b8aba0',.9,.28)
finish('bronze','b9976f',.86,.276)
finish('weld','79625c',.78,.36)
finish('oil','864423',.4,.32)
finish('amber','ff811a',.08,.24,.4,.35)
finish('stop','ec1822',.25,.19,.65,1.6)
finish('led','dcf4ff',.04,.14,.42,3.8)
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
                path.append(orbit(x,y,121+(R-121)*cos(t)-.28,a+.11*t+.04*sin(t*4),d*W*sin(t)))
            pipe('tread',[.29,.84,1.14,1.31,1.2,.8,.28],path,5)
        ring('tread',x,y,d*W,120,.8,.45)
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
        ring('machined',x,y,z,r-10,20,2.6,96)
        for u in (3,6,14,18):
            ring('alloy',x,y,z,r-u,.35,2.77,88)
        ring('anodised',x,y,z,r-22,7,3)
        for i in range(6):
            a=i*tau/6+.18
            for t in (-1,1):
                rod('anodised',3.9,orbit(x,y,17,a,z),orbit(x,y,r-21,a+.33*t,z),8)
            u,v,_=orbit(x,y,r-20,a,z)
            bolt(u,v,z+d*1.25,3.8,d)
            u,v,_=orbit(x,y,20,a,z)
            bolt(u,v,z+d*2,3.1,d)
        for i in range(42):
            a=i*tau/42
            for u in (0,1):
                px,py,_=orbit(x,y,r-5-8*u-sin(3*i)*2,a+.049*u,z)
                disc('cover',px,py,z,1.42,2.9,7)
        cx,cy=(1022,578) if front else (400,545)
        plate('iron',[(cx-15,cy-14),(cx-6,cy-24),(cx+9,cy-21),(cx+16,cy-7),(cx+11,cy+19),(cx-13,cy+21)],z,23,3)
        for i in sides:
            disc('casting',cx-2*i,cy+i*9,z+12*d,9,4,14,.8)
            bolt(cx-2*i,cy+i*9,z+14*d,5,d)
        rod('anodised',4,(x,y,z+12*d),(cx-9,cy+17,z+12*d))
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
    plate('alloy',[(602,477),(685,412),(813,352),(837,362),(808,393),(674,454),(637,498),(658,576),(636,583)],d*82,6,2)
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
    for j in range(8): disc('anodised',576,583,d*(101+j*3),6.5,1.7,10)
    pipe('alloy',3,[(583,581,110*d),(598,603,112*d),(642,611,115*d)],8)
    disc('iron',642,611,119*d,4,14)
    for x,y in [(582,557),(594,547),(577,583)]:bolt(x,y,d*104,3,d)
    group('stock_passengerPegs')
    for x,y in [(525,406),(572,427)]:rod('iron',6,(x,y,64*d),(501,482,93*d),9)
    rod('alloy',5,(505,484,92*d),(469,449,110*d),10)
    for j in range(8):disc('trim',474+j*3,455+j*3,(108-j)*d,3,7,8)
group('chassis')
rod('alloy',12,(541,497,0),(675,438,0))
pipe('machined',4.7,[(548+i*1.29+7*cos(i*.57),494-i*.56+16*cos(i*.57),16*sin(i*.57)) for i in range(92)],8)
box('black',559,526,0,45,38,111,4)
pipe('anodised',6,[(639,557,-88),(613,610,-106),(548,716,-92)],10)
box('anodised',546,717,-92,26,5,18,2)
# Three-cylinder power unit, casting ribs, fastener rings
group('cp3')
plate('cover',[(650,524),(683,472),(737,461),(769,414),(837,397),(870,426),(879,483),(842,548),(852,587),(815,621),(692,640),(663,611)],0,132,8)
box('iron',760,583,0,148,89,142,11)
plate('iron',[(728,492),(790,414),(847,416),(863,457),(791,555)],0,158,5)
for d in sides:
    for j in range(4):
        rod('casting',3.2,(735+17*j,500+12*j,81*d),(793+17*j,431+12*j,81*d),8)
    for j in range(3):
        rod('cover',3,(754+j*12,452-j*13,83*d),(818+j*12,503-j*13,83*d),8)
    for x,y,r in ([(698,526,53),(775,554,39),(712,596,20)] if d>0 else [(749,554,55),(816,519,26),(687,508,32)]):
        disc('iron',x,y,86*d,r+3,18,40,2)
        disc('cover',x,y,97*d,r,18,40,3)
        disc('iron',x,y,106*d,r*.53,7,32,2.5)
        disc('cover',x,y,110*d,r*.42,2,32,.55)
        ring('anodised',x,y,104*d,r*.92,1.6,2.9,40)
        for j in range(8 if r>30 else 4):
            a=j*tau/(8 if r>30 else 4)
            u,v,z=orbit(x,y,r+.8,a,96*d)
            disc('casting',u,v,z,5,7,10)
            bolt(u,v,z+d*4,2.7,d)
    for j in range(3):
        pipe('black',2.1,[(711+j*7,624,92*d),(746+j*5,605,92*d),(772+j*10,591,99*d),(851,555+j*4,86*d),(867,514,75*d)],8,3)
    for x,y in [(749,463),(800,435),(827,472),(827,509),(809,587),(694,611),(743,612)]:
        bolt(x,y,90*d,4,d)
    plate('casting',[(682,588),(705,592),(708,613),(691,616)],85*d,9,1.5)
    pipe('trim',6.2,[(847,482,78*d),(861,536,81*d),(883,557,82*d),(901,526,82*d)],12,3)
    for i in range(7):
        rod('anodised',7,(864+i*2,543+i*2,82*d),(865+i*2,545+i*2,82*d),10)
box('black',725,622,0,90,29,84,4)
group('stock_exhaust')
for j in range(3):
    z=(j-1)*41
    pts=[(845,473,z),(881,508,z),(884+j*3,586,z),(865+j*2,625,z),(830,641,z),(771,650,z),(700,650,z)]
    pipe('bronze',12.7,pts,18,5)
    for i in range(3):
        rod('weld' if i==1 else 'titanium',13.2,(886+j*3-i,592+i*3,z),(885+j*3-i,595+i*3,z))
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
for i in range(37):
    rod('iron',1.05,(968-i*1.77,412+3.32*i,-96),(968-i*1.77,412+3.32*i,96),6)
for z in range(-90,91,12):rod('trim',1,(968,412,z),(904,532,z),6)
for d in sides:
    plate('iron',[(911,427),(929,405),(982,401),(914,539),(882,531)],108*d,18,3)
    plate('alloy',[(920,431),(961,438),(915,534),(891,528)],118*d,3,1)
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
    disc('amber',1027,544,70*d,12,2,28,.85)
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
mudguard(1087,593.5,158,42,202,294,'ink')
for d in sides:
    plate('ink',[(1040,472),(1100,461),(1098,550),(1084,563)],d*42,5,2)
    for y in (515,541):bolt(1080+(y-515)*.34,y,46*d,4,d)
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
    side('ink',[(784,351,91),(880,326,102),(919,302,101),(947,309,79),(927,334,88),(879,367,93),(819,369,89)],1.7,9)
    side('black',[(787,345,99),(826,293,128),(912,304,111),(868,350,106),(807,355,98)],1.15,5)
    side('stripe',[(816,351,109),(858,344,116),(890,309,121),(902,309,119),(864,349,116)],.2,1)
    for i in range(5):
        x,y,z=881+i*5,345-i*5,111-i
        side('stripe',[(x,y,z),(x+3,y-5,z),(x+5,y-5,z),(x+2,y,z)],.12,.6)
    # Folded side trim, upper seam and cowl fasteners
    pipe('machined',.95,[(798,350,101*d),(847,353,109*d),(875,350,108*d),(911,319,105*d)],7,3)
    pipe('trim',1.32,[(740,256,65*d),(794,265,86*d),(866,280,92*d),(905,300,94*d)],8,3)
    for j in range(4):
        side('trim',[(885+j*6,325-j*5,122-j),(898+j*4,314-j*4,119-j),(897+j*4,319-j*4,118-j)],.5,1)
    # Recessed trim on both flanks
    disc('alloy',847,324,124*d,12.4,4,32)
    disc('black',847,324,126*d,11.3,2,32)
    ring('casting',847,324,127*d,9.7,.6,.9,32)
    for i in range(3):
        a=i*tau/3-pi/2
        for q in (-1,1):
            pipe('alloy',.48,[orbit(847,324,9,a,d*128),orbit(847,324,5,a+.36*q,d*128),orbit(847,324,6,a+pi-.28*q,d*128)],6)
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
group('stock_tailLight')
plate('stop',[(313,289),(350,294),(365,312),(343,305)],0,93,2)
group('stock_plate')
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
        box('amber',x+(6 if key=='front' else -6),y,d*(Z-6),3,6,26,1.4)
# Headlight cowl and optical surfaces
group('head')
loft('ink',[(943,310,321,43),(956,293,334,57),(983,276,339,68),(1008,294,353,64),(1032,323,364,39),(1045,355,361,17)],cross([(0,0),(.04,.62),(.19,1),(.84,.93),(.93,.72),(1,0)]),2)
plate('anodised',[(980,323),(1032,348),(1030,362),(1014,376),(985,359)],0,80,3)
plate('trim',[(962,275),(978,269),(1001,267),(1024,301),(1003,299)],0,47,3)
for d in sides:
    side('ink',[(963,302,55),(981,281,43),(1017,295,49),(1034,328,64),(995,321,71)],1.2,5)
    side('trim',[(974,329,69),(1002,332,67),(1043,355,22),(1030,364,24),(992,350,63)],1.3,5)
    pipe('led',1.8,[(989,333,70*d),(1011,341,61*d),(1033,352,35*d),(1043,355,14*d)],10,3)
    pipe('alloy',1.75,[(1001,352,48*d),(1018,359,39*d),(1039,362,10*d)],8,2)
rod('black',18,(1005,305,0),(1027,305,0),24)
rod('chrome',13,(1025,305,0),(1031,305,0),24)
rod('lcd',11,(1030,305,0),(1034,305,0),24)
rod('led',6,(1034,305,0),(1035,305,0),20)
# Display and wiring
plate('cover',[(948,261),(985,220),(999,232),(965,279)],0,78,3)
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
    box('stop' if d>0 else 'iron',866,209,139*d,9,6,9,1)
    pipe('trim',2.1,[(865,230,145*d),(881,244,113*d),(912,246,69*d),(945,279,45*d),(941,348,25*d)],8,4)
    group('stock_grip')
    rod('rubber',8,(840,222,d*201),(870,222,d*149),18)
    disc('anodised',842,222,d*203,8.5,7,16,1.2)
    bolt(842,222,d*207,3,d)
    for j in range(15):
        disc('tread',843+j*1.69,222,d*(198-j*3),8.15,1.2,12)
    group('stock_levers__'+('right' if d>0 else 'left'))
    pipe('alloy',2.55,[(882,224,d*130),(916,237,d*146),(916,234,d*161),(900,226,d*202)],10,3)
    disc('machined',900,226,d*202,4,5,12,.8)
    group('stock_mirror')
    pipe('anodised',2.45,[(878,213,d*122),(880,187,d*124),(876,163,d*153),(877,136,d*178)],10,3)
    rod('black',5,(878,217,d*122),(879,201,d*122))
    # swept asymmetric mirror shell
    def shell(m,off,scale):
        shape=[(139,144),(146,132),(185,102),(205,99),(216,105),(211,133),(201,144),(174,143)]
        skin(m,[[(off+dx,124+(y-124)*f*scale,d*(179+(z-179)*f*scale)) for z,y in shape] for dx,f in [(-2,.91),(0,1),(7,.99),(16,.65),(20,.23)]],b=1.3)
    shell('anodised',864,1)
    shell('chrome',863,.91)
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
    group('cp3')
    for x,y in [(735,546),(694,564),(664,524),(717,486),(801,542),(794,579),(776,528)]:
        bolt(x,y,106*d,2.5,d)
    rod('iron',3.1,(689,554,d*110),(713,502,d*110),8)
    rod('black',6,(726,503,d*101),(745,491,d*104))
    bolt(742,492,105*d,4,d)
group('controls')
for i in range(5):
    rod('alloy',.85,(901-i*4,197,129),(903-i*4,197,129),6)
# Front ABS tone wheel, cast stator case and routed harness on chain side
group('frontWheel')
ring('iron',1087,593.5,-43,33,7,1,72)
for j in range(36):
    a=tau*j/36
    rod('alloy',.64,orbit(1087,593.5,30,a,-43.9),orbit(1087,593.5,36,a,-43.9),6)
group('cp3')
ring('anodised',749,554,-111,21,3,2,42)
disc('casting',749,554,-112,16,4,40,1)
for j in range(9):
    a=tau*j/9
    rod('iron',1.65,orbit(749,554,29,a,-105),orbit(749,554,47,a+.12,-105),7)
    bolt(*orbit(749,554,50,a+.12,-106),2.6,-1)
for j in range(3):
    pipe('trim',2.2,[(696,465,-83-j*3),(729,479,-92-j*3),(789,482,-95-j*3),(854,505,-83-j*3)],8,4)
group('controls')
for d in sides:
    for j in range(4):
        box('iron',865+j*4,219,146*d,2,5,3,.36)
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
scene.world.color=(.23,.24,.28)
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

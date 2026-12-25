"""The other seven worlds. Run: blender -b -P worlds.py -- ossara quillon ..."""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kit import *
pi=math.pi;cos,sin=math.cos,math.sin;SPP=int(os.environ.get('SPP','72'));nz=lambda x,y,k=0:noise.noise(Vector((x,y,k)));AMB=(1,.50,.17);WARM=(1,.68,.38);TEAL=(.12,.78,.80);RED=(1,.10,.07);WHITE=(.75,.88,1)
fr=lambda x,y,yaw:(lambda a,b,c=0:(x+a*cos(yaw)-b*sin(yaw),y+a*sin(yaw)+b*cos(yaw),c))
def far(w,m,n,r0,r1,h0,h1,seed=0,z=-4,flat=1):
    for k in range(n):
        a=k/n*2*pi+w.r.uniform(-.12,.12);R=w.r.uniform(r0,r1);H=w.r.uniform(h0,h1);W=w.r.uniform(.8,1.7)*H*flat;w.rock(m,(R*cos(a),R*sin(a),z),(W,W*.8,H),seed+k,12,.4,cut=z-1)
def house(w,x,y,yaw,W,D,H,m,z=0,dome=0,door=True,trim='wood',lit=WARM,solid=True,litp=.35):
    L=fr(x,y,yaw);r=w.r;w.obox(m,(x,y,z-1),(W,D,H+1),yaw,step=1.5,skip='u');T=lambda a,b,c:L(a,b,z+c)
    for a,b,q,l in((0,-D/2,0,W),(0,D/2,0,W),(-W/2,0,pi/2,D),(W/2,0,pi/2,D)):w.obox(m,T(a,b,H),(l+.3,.35,.55),yaw+q,step=2)
    if dome:w.lathe(m,T(0,0,H),[(dome,0),(dome,.5),(dome*.93,dome*.5+.3),(dome*.7,dome*.82+.3),(dome*.35,dome*1.02+.3),(.05,dome*1.1+.3)],18)
    for side,(l,q) in enumerate(((W,0),(D,pi/2),(W,pi),(D,-pi/2))):
        dd=(D if side%2==0 else W)/2;n=(sin(yaw+q),-cos(yaw+q));t=(cos(yaw+q),sin(yaw+q));P=lambda a,o,c:(x+t[0]*a+n[0]*(dd+o),y+t[1]*a+n[1]*(dd+o),z+c);dz=r.uniform(-l/4,l/4)
        if door and side in(0,2) or r.random()<.4:
            w.obox('wood' if trim=='wood' else 'metal_d',P(dz,.0,0),(1.5,.22,2.5),yaw+q,step=.9);w.obox(trim,P(dz,.05,2.45),(2,.4,.25),yaw+q,step=1)
            if r.random()<.55:w.lamp(P(dz+1.15,.3,2.35),lit,22,.09)
        for a in np.arange(-l/2+1.2,l/2-1,2.4):
            for c in np.arange(1.5 if abs(a-dz)>1.7 else 4.2,H-1.3,2.9):
                if r.random()<.62:
                    on=r.random()<litp;w.obox(trim,P(a,.0,c-.12),(1.15,.24,.14),yaw+q,step=1.5)
                    if on:w.obox('lit_%d_%d_%d'%tuple(int(v*130) for v in lit),P(a,-.02,c),(.8,.1,1.1),yaw+q,step=3);w.light(P(a,.7,c+.5),lit,16,.3,.2)
                    else:w.obox('metal_d',P(a,-.02,c),(.8,.1,1.1),yaw+q,step=1.5)
                    w.obox(trim,P(a,.05,c),(.07,.1,1.1),yaw+q,step=2);w.obox(trim,P(a,.0,c+1.1),(1.1,.28,.13),yaw+q,step=1.5)
        if trim=='wood' and H>4:
            for a in np.arange(-l/2+.7,l/2,1.1):w.tube('wood',[P(a,-.2,H-.55),P(a,.55,H-.55)],.075,5)
    if solid:
        for a in np.arange(-W/2,W/2+.01,.5):
            for b in np.arange(-D/2,D/2+.01,.5):
                q=L(a,b);i,j=w.ij(q[0],q[1])
                if 0<=i<w.nx and 0<=j<w.ny:w.open[j,i]=False;w.top[j,i]=max(w.top[j,i],z+H)
def fits(op,x,y,yaw,W,D):
    L=fr(x,y,yaw);return not any(op(*L(a,b)[:2]) for a in np.linspace(-W/2-.4,W/2+.4,7) for b in np.linspace(-D/2-.4,D/2+.4,7))
def clutter(w,op,n,R,z=lambda x,y:0,edge=1.6):
    """crates and barrels, only against the edges of open ground"""
    k=0;t=0
    while k<n and t<n*60:
        t+=1;x,y=w.r.uniform(-R,R),w.r.uniform(-R,R)
        if op(x,y) and not all(op(x+edge*cos(a),y+edge*sin(a)) for a in np.linspace(0,2*pi,8)):
            i,j=w.ij(x,y)
            if not(0<=i<w.nx and 0<=j<w.ny and w.open[j,i]):continue
            k+=1;(w.crate(x,y,z(x,y),w.r.uniform(.6,1.1),w.r.random()*3) if w.r.random()<.55 else w.barrel(x,y,z(x,y)))
def pole(w,x,y,z,c=AMB,p=110,h=4.4,m='metal_d',cone=True):
    w.tube(m,[(x,y,z-.5),(x,y,z+h)],[.09,.055],7);w.lathe(m,(x,y,z+h),[(.32,0),(.26,.12),(.05,.3)],10);w.lamp((x,y,z+h-.08),c,p,.14);w.round(x,y,.2,z+h)
    if cone:w.floats.append(dict(k='cone',p=[round(x,2),round(z+h,2),round(-y,2)],s=1,c=c))

def ossara():
    w=World('ossara',(170,190),seed=4);r=w.r;S=lambda y:7*sin(y/21)
    def op(x,y):return abs(x-S(y))<4.7 and -62<y<72 or math.hypot(x,y+2)<17 or abs(y-5*sin(x/16)-14)<3.3 and abs(x)<62 or abs(y+30-3*sin(x/12))<2.7 and -48<x<6 or abs(x)<25 and -88<y<-56
    gz=lambda x,y:.10*nz(x*.12,y*.12)+.03*nz(x*.5,y*.5);w.day=.07;w.terrain('sand',-85,-95,85,95,gz,1.5);w.terrain('sand',-480,-480,480,480,lambda x,y:-.35 if max(abs(x),abs(y))<100 else -1+3*nz(x*.012,y*.012,3),16)
    w.walkfn(lambda x,y:gz(x,y) if op(x,y) else None)
    for gx in np.arange(-78,79,8.6):
        for gy in np.arange(-58,86,8.6):
            for t in range(3):
                W,D=r.uniform(6,9.4),r.uniform(6,9.4);x,y=gx+r.uniform(-1.4,1.4),gy+r.uniform(-1.4,1.4);yaw=r.uniform(-.14,.14)+math.atan(cos(y/21)/3)*-.6
                if math.hypot(x/78,(y-10)/72)<1 and fits(op,x,y,yaw,W,D):
                    house(w,x,y,yaw,W,D,r.choice([4,4.6,5.2,7.2,7.8,9.6]),r.choice(['plaster','plaster','plaster_w','plaster_r']),0,r.uniform(2.2,2.9) if r.random()<.3 else 0,litp=.22)
                    if r.random()<.16:h=r.uniform(12,17);w.obox('plaster',(x+2,y+2,3),(2.1,2.1,h),yaw,step=1.6);[w.obox('wood',(x+2,y+2,h-1.5-k*.0+q),(2.5,2.5,.18),yaw,step=1) for k,q in enumerate((0,1.6,3.2))]
                    break
    # awnings over the lanes and stalls
    for y in np.arange(-48,68,7.2):
        if abs(y+2)<18 or 9<y<19:continue
        x=S(y);z=r.uniform(4,5.2);w.sheet(r.choice(['cloth_r','cloth_o','cloth_t','cloth_w']),(x-5.2,y-1.7,z),(x+5.2,y-1.4,z+r.uniform(-.5,.5)),(x+5.2,y+1.9,z+.3),(x-5.2,y+1.6,z),.5,8,.10)
        if r.random()<.8:sd=r.choice([-1,1]);yy=y+3.4;w.stall(S(yy)+sd*3.4,yy,sd*pi/2,r.choice(['cloth_o','cloth_t','cloth_r','cloth_w']),0,3,1.7)
    for k in range(7):a=k*.9+.3;w.stall(12.4*cos(a),-2+12.4*sin(a),a-pi/2,['cloth_r','cloth_o','cloth_t','cloth_w','cloth_p'][k%5])
    # the salt pillar and well
    w.lathe('plaster_w',(0,-2,0),[(3.2,0),(3.2,.6),(2.8,.65),(2.8,.4),(1.2,.4)],28);w.rock('snow',(0,-2,3.6),(1.15,1.05,4.6),5,16,.25,cut=.3);w.round(0,-2,3.4,.6)
    for x,y in((-20,-60),(20,-60),(-21,-84),(21,-84),(S(30)+4.2,30),(S(56)-4.2,56),(-30,14)):pole(w,x,y,0,AMB,60,cone=False)
    for x,y in((-15,-66),(-13,-68),(16,-79),(17.4,-78),(15.5,-80)):w.crate(x,y,0,1.4,r.random())
    clutter(w,op,48,70);far(w,'rock_s',15,230,390,30,75,3,-6,1.3);w.ship(0,-74,0,pi/2)
    w.mark('spawn',0,-52,pi/2);w.mark('land',0,-61,pi/2);w.mark('dock',8,-60,-pi/2);w.mark('boss',10,2,pi);[w.mark('hide',*h) for h in((57,16,pi),(-44,-30,0),(S(69),69,-pi/2))];[w.mark('clue',*c) for c in((-10,-4),(30,17),(S(44),44),(-26,-31),(-36,12))]
    sun=w.lite((-.62,-.42,.52),(1,.80,.55),5.2,.012,1.0,(.34,.46,.62),1.0);w.finish(SPP,meta=dict(title='Ossara',fog=[.78,.62,.45],fogd=.0036,fogh=.018,expo=.62,sky='day',skyTop=[.16,.33,.60],skyHor=[.80,.72,.58],sun=sun,dust=1,partC=[.95,.78,.55],wet=0,gloss=0,bloom=.22,halo=.04,env=.8,litK=1.8))
def quillon():
    w=World('quillon',(170,170),seed=9);r=w.r;gz=lambda x,y:.5*nz(x*.05,y*.05)+.10*nz(x*.25,y*.25)+max(0,math.hypot(x,y)-66)**1.6*.03
    TK=[(-34,26,10,15),(-34,1,9,12),(31,-14,10,16),(37,12,8,20),(-12,46,8,13),(12,50,9,17),(-38,-26,8,11)]
    op=lambda x,y:math.hypot(x*.95,y)<62;w.terrain('snow',-85,-85,85,85,gz,1.5);w.terrain('snow',-480,-480,480,480,lambda x,y:-1 if max(abs(x),abs(y))<90 else 6+16*nz(x*.01,y*.01,2)+max(0,math.hypot(x,y)-120)*.10,16);w.walkfn(lambda x,y:gz(x,y) if op(x,y) else None)
    for i,(x,y,R,H) in enumerate(TK):
        z=gz(x,y)-1;w.lathe(['metal','metal_t','metal_o','hull'][i%4],(x,y,z),[(R,0),(R,H),(R*.96,H+.5),(R*.5,H+1.8),(.05,H+2.2)],36);w.round(x,y,R+.3,30)
        for h in np.arange(2.5,H,3.4):w.lathe('metal_d',(x,y,z+h),[(R+.02,0),(R+.18,.03),(R+.18,.3),(R+.02,.33)],36)
        w.lathe('metal_d',(x,y,z+H-.4),[(R+1.3,0),(R+1.3,.12),(R,.12)],36)
        for a in np.linspace(0,2*pi,19)[:-1]:w.tube('rust_d',[(x+(R+1.25)*cos(a),y+(R+1.25)*sin(a),z+H-.3),(x+(R+1.25)*cos(a),y+(R+1.25)*sin(a),z+H+.75)],.035,4)
        w.tube('rust_d',[(x+(R+1.25)*cos(a),y+(R+1.25)*sin(a),z+H+.75) for a in np.linspace(0,2*pi,37)],.04,5,cap=False);a0=math.atan2(-y,-x);w.lathe('snow',(x,y,z+H+.1),[(R*.97,.45),(R*.7,1.5),(.1,2.5)],24)
        for q in(-.7,0,.7):a=a0+q;w.lamp((x+(R+.5)*cos(a),y+(R+.5)*sin(a),z+min(H-2,7)),AMB,240,.17)
        for q in(-.3,.3):w.tube('rust_d',[(x+(R+.35)*cos(a0+q*.12),y+(R+.35)*sin(a0+q*.12),z),(x+(R+.35)*cos(a0+q*.12),y+(R+.35)*sin(a0+q*.12),z+H)],.04,5)
    # pipe racks
    for (x0,y0),(x1,y1) in(((-24,20),(21,6)),((-25,-4),(21,-14)),((-6,40),(-6,-34)),((-30,-22),(20,-30))):
        d=math.hypot(x1-x0,y1-y0);u=((x1-x0)/d,(y1-y0)/d);n=(-u[1],u[0])
        for k,(R,m) in enumerate(((.42,'metal'),(.28,'metal_o'),(.36,'metal_t'),(.2,'rust'))):o=(k-1.5)*.95;w.tube(m,[(x0+n[0]*o,y0+n[1]*o,5.2+R),(x1+n[0]*o,y1+n[1]*o,5.2+R)],R,10);w.tube('snow',[(x0+n[0]*o,y0+n[1]*o,5.35+R*1.75),(x1+n[0]*o,y1+n[1]*o,5.35+R*1.75)],R*.55,7,cap=False)
        for t in np.arange(0,d+.1,7.5):
            x,y=x0+u[0]*t,y0+u[1]*t;w.obox('metal_d',(x,y,5),(.3,4.6,.25),math.atan2(u[1],u[0]))
            for e in(-2,2):w.tube('metal_d',[(x+n[0]*e,y+n[1]*e,-1),(x+n[0]*e,y+n[1]*e,5)],.13,7);w.round(x+n[0]*e,y+n[1]*e,.25,5)
            if int(t/7.5)%2:w.lamp((x,y,4.8),AMB,130,.12);w.floats.append(dict(k='cone',p=[round(x,2),4.8,round(-y,2)],s=1,c=AMB))
    # flare stack and process towers
    for x,y,h,R in((22,32,52,1.0),(27,36,34,1.6),(17,37,27,2.1),(30,28,22,1.4)):
        w.tube('metal',[(x,y,-1),(x,y,h)],R,16);w.round(x,y,R+.3,30)
        for z in np.arange(5,h,5.2):w.lathe('metal_d',(x,y,z),[(R,0),(R+1,.03),(R+1,.16),(R,.2)],16);w.lamp((x-R-.9,y,z+.6),r.choice([AMB,AMB,WHITE,RED]),45,.09)
    w.rock('lit_255_150_50',(22.4,32,54.5),(1.1,1.1,3.4),2,10,.5);w.light((22,32,55),(1,.5,.15),9000,2,1.);w.floats.append(dict(k='steam',p=[17,28,-37],s=7))
    for x,y,yaw,W,D,H in((-14,-14,.1,12,8,5),(14,-40,-.15,14,8,5.4),(-17,-46,.35,10,8,7.6),(8,22,-.05,11,7,5),(-52,12,1.5,10,8,5.4),(50,-6,1.6,12,8,8)):
        z=gz(x,y);house(w,x,y,yaw,W,D,H,r.choice(['metal','metal_o','metal_t']),z,trim='metal_d',litp=.7);w.obox('snow',(x,y,z+H+.05),(W-.4,D-.4,.62),yaw,step=1.4);L=fr(x,y,yaw);w.tube('rust',[L(W/2-1.4,1,z+H),L(W/2-1.4,1,z+H+3)],.35,10);w.floats.append(dict(k='steam',p=[L(W/2-1.4,1)[0],z+H+3,-L(W/2-1.4,1)[1]],s=1.8))
    for a in range(5):x,y=[(0,-6),(-20,12),(2,33),(20,-24),(-2,-28)][a];pole(w,x,y,gz(x,y),AMB,300,5.5)
    for x,y in((-9,-58),(9,-58),(-9,-40),(9,-46)):pole(w,x,y,gz(x,y),WHITE,150,3)
    for x,y,a in((3,5,.4),(-4,11,2.8),(-24,-33,-.5)):w.stall(x,y,a,r.choice(['cloth_o','cloth_t']),gz(x,y))
    clutter(w,lambda x,y:op(x,y) and (lambda i,j:w.open[j,i])(*w.ij(x,y)),60,58,gz);far(w,'ice',18,190,400,45,120,30,-8,.9)
    for k in range(10):a=r.random()*6.28;w.rock('ice',(66*cos(a),66*sin(a),0),(r.uniform(3,7),r.uniform(3,6),r.uniform(2,8)),k,12,.45)
    w.ship(0,-51,gz(0,-51),pi/2);w.mark('spawn',0,-30,pi/2);w.mark('land',0,-39.5,pi/2);w.mark('dock',7,-36,pi);w.mark('boss',-4,3,0);[w.mark('hide',*h) for h in((-55,-4,0),(53,24,pi),(0,57,-pi/2))];[w.mark('clue',*c) for c in((-20,-10),(12,-2),(22,20),(-22,38),(-26,-40))]
    w.sky=(.075,.13,.23);w.skyp=1;w.sun=((-.5,.6,.35),(.45,.62,1),.22,.2);w.finish(SPP,meta=dict(title='Quillon',fog=[.085,.135,.205],fogd=.0125,fogh=.012,expo=1.0,sky='cloud',skyTop=[.035,.06,.11],skyHor=[.10,.155,.23],snow=1,partC=[.55,.65,.8],wet=0,gloss=0,bloom=.4,halo=.13,steamK=1.2))
def morrow():
    w=World('morrow',(170,170),seed=21);r=w.r;Z=1.1;DK=[(0,0,11),(-30,18,8.5),(28,24,9),(-24,-22,7.5),(26,-18,8),(2,42,9),(-52,-4,6.5),(54,4,6.5),(0,-52,11.5),(-34,50,6),(36,54,6)]
    PT=[(8,0),(8,3),(0,3),(0,1),(0,2),(0,4),(0,5),(5,1),(5,2),(1,6),(3,6),(2,7),(4,7),(5,9),(5,10),(1,9),(2,10)]
    def sd(x,y,a,b):ax,ay,_=DK[a];bx,by,_=DK[b];t=max(0,min(1,((x-ax)*(bx-ax)+(y-ay)*(by-ay))/((bx-ax)**2+(by-ay)**2)));return math.hypot(x-ax-t*(bx-ax),y-ay-t*(by-ay))
    op=lambda x,y:any(math.hypot(x-a,y-b)<R-.35 for a,b,R in DK) or any(sd(x,y,a,b)<1.45 for a,b in PT);w.walkfn(lambda x,y:Z if op(x,y) else None);w.quad('water',(-480,-480,0),(960,0,0),(0,960,0),60)
    for x,y,R in DK:
        for b in np.arange(-R,R,.42):
            l=math.sqrt(max(0,R*R-(b+.2)**2));w.obox(r.choice(['wood','wood','wood_l']),(x,y+b+.2,Z-.13+r.uniform(-.012,.012)),(2*l,.39,.13),0,step=1.5)
        for a in np.linspace(0,2*pi,int(R*1.6))[:-1]:w.tube('bark',[(x+R*.95*cos(a),y+R*.95*sin(a),-3),(x+R*.95*cos(a),y+R*.95*sin(a),Z+r.choice([-.1,.9,1.1]))],.14,6)
    for a,b in PT:
        ax,ay,_=DK[a];bx,by,_=DK[b];d=math.hypot(bx-ax,by-ay);yaw=math.atan2(by-ay,bx-ax);u=(cos(yaw),sin(yaw))
        for t in np.arange(0,d,.44):w.obox(r.choice(['wood','wood','wood_l']),(ax+u[0]*t,ay+u[1]*t,Z-.17+r.uniform(-.015,.015)),(.40,3.4+r.uniform(-.2,.2),.12),yaw+r.uniform(-.02,.02),step=1.7)
        for t in np.arange(3,d,4.2):
            for e in(-1.65,1.65):q=(ax+u[0]*t-u[1]*e,ay+u[1]*t+u[0]*e);w.tube('bark',[(*q,-3),(*q,Z+.95)],.09,6)
        for e in(-1.65,1.65):w.cable((ax-u[1]*e,ay+u[0]*e,Z+.9),(bx-u[1]*e,by+u[0]*e,Z+.9),.12,.03,'wood')
    def hut(x,y,yaw,R=3.1,H=3.0):
        w.lathe('wood_l',(x,y,Z),[(R,0),(R*1.04,H*.5),(R*.96,H)],14);w.lathe('leaf',(x,y,Z+H-.35),[(R+1.1,0),(R*.75,1.5),(R*.35,2.7),(.05,3.7)],14);w.lathe('wood',(x,y,Z+H-.4),[(R+1.05,0),(.3,.9)],14);q=(x+(R+.02)*cos(yaw),y+(R+.02)*sin(yaw));w.obox('lit_150_88_36',(*q,Z+.05),(.12,1.2,2.1),yaw,step=3);w.light((x+(R+.8)*cos(yaw),y+(R+.8)*sin(yaw),Z+1.6),WARM,60,.4,.4);w.round(x,y,R+.1,Z+4)
        for o in(-1.3,1.3):a=yaw+o;w.obox('lit_120_72_30',(x+R*1.02*cos(a),y+R*1.02*sin(a),Z+1.4),(.12,.8,.8),a,step=3)
        for o in(-.75,.75):w.tube('bark',[(q[0]-o*sin(yaw),q[1]+o*cos(yaw),Z),(q[0]-o*sin(yaw),q[1]+o*cos(yaw),Z+2.4)],.09,6)
    for i,(x,y,R) in enumerate(DK):
        if i in(0,8):continue
        a=math.atan2(y,x)+r.uniform(-.4,.4);hut(x+(R-3)*cos(a),y+(R-3)*sin(a),a+pi,min(3,R*.4))
    hut(6.5,5.5,pi+.7,3);hut(-6.5,5,-.6,2.6)
    def tree(x,y,s=1):
        h=r.uniform(20,30)*s;R=r.uniform(1.0,1.7)*s;lx,ly=r.uniform(-3,3),r.uniform(-3,3);T=lambda t:(x+lx*t*t,y+ly*t*t,-1+t*h);w.tube('bark',[T(t) for t in np.linspace(0,1,9)],[R*(1.35-.85*t) for t in np.linspace(0,1,9)],12);w.round(x,y,R+.5,20)
        for k in range(9):
            a=k*.7+r.random()*.4;d=R*r.uniform(2.2,3.6);w.tube('bark',[(x+R*.7*cos(a),y+R*.7*sin(a),r.uniform(2.5,4.5)*s),(x+d*.7*cos(a),y+d*.7*sin(a),1.8*s),(x+d*cos(a),y+d*sin(a),-1)],[R*.3,R*.22,R*.13],6)
        for k in range(6):
            a=r.random()*6.28;t=r.uniform(.6,1);b=T(t);d=r.uniform(4,8)*s;e=(b[0]+d*cos(a),b[1]+d*sin(a),b[2]+r.uniform(1,4));w.tube('bark',[b,((b[0]+e[0])/2,(b[1]+e[1])/2,(b[2]+e[2])/2+.8),e],[R*.3,R*.2,R*.1],6);w.rock('leaf',e,(r.uniform(4,6.5)*s,r.uniform(4,6.5)*s,r.uniform(1.4,2.4)*s),r.randrange(99),10,.7)
            for _ in range(3):p=(e[0]+r.uniform(-3,3),e[1]+r.uniform(-3,3));w.tube('leaf',[(*p,e[2]),(p[0]+.3,p[1],e[2]-r.uniform(5,12))],.05,4,step=9,cap=False)
        for k in range(r.randint(3,6)): # lamp fungus
            a=r.random()*6.28;z=r.uniform(1.5,6);q=(x+R*1.15*cos(a),y+R*1.15*sin(a),z);c=r.choice([(.18,1,.72),(.18,1,.72),(.45,.8,1)]);w.lathe('lit_%d_%d_%d'%tuple(int(v*120) for v in c),q,[(.05,0),(.42*s,.12),(.36*s,.2),(.02,.26)],10);w.light((x+(R*1.15+.6)*cos(a),y+(R*1.15+.6)*sin(a),z-.2),c,34,.3,.55)
    n=0
    while n<44:
        x,y=r.uniform(-82,82),r.uniform(-82,82)
        if all(not op(x+3.2*cos(a),y+3.2*sin(a)) for a in np.linspace(0,2*pi,9)) and not op(x,y) and not(abs(x)<9 and y<-40):tree(x,y,r.uniform(.8,1.25));n+=1
    for k in range(40):a=k/40*2*pi;R=r.uniform(95,150);tree(R*cos(a),R*sin(a),1.4)
    for x,y,R in DK:
        for a in np.arange(.4,6.3,1.6):q=(x+(R-.5)*cos(a),y+(R-.5)*sin(a));(pole(w,*q,Z,AMB,60,2.7,'bark',False) if r.random()<.75 else 0)
    for a,b in PT[::1]:
        ax,ay,_=DK[a];bx,by,_=DK[b];d=math.hypot(bx-ax,by-ay)
        for t in(.4,.62):q=(ax+(bx-ax)*t-(by-ay)/d*1.65,ay+(by-ay)*t+(bx-ax)/d*1.65);w.tube('bark',[(*q,0),(*q,3.1)],.07,6);w.lamp((*q,3.15),AMB,42,.13)
    for x,y,a in((-4.5,-6,pi+.5),(4.5,-7,pi-.5),(1,8.4,0),(2,46.5,0),(30,28.5,-.5),(-27,14,2)):w.stall(x,y,a,r.choice(['cloth_o','cloth_t','cloth_p','cloth_w']),Z,2.8,1.6)
    clutter(w,op,30,58,lambda x,y:Z,1.2);w.ship(0,-53,Z,pi/2);[w.floats.append(dict(k='steam',p=[r.uniform(-60,60),.2,r.uniform(-60,60)],s=7)) for _ in range(12)]
    w.mark('spawn',0,-30,pi/2);w.mark('land',0,-43,pi/2);w.mark('dock',6,-45,pi);w.mark('boss',2,1,0);[w.mark('hide',*h) for h in((-51,-1,0),(53,8,pi),(-34,47,0),(36,51,pi))];[w.mark('clue',*c) for c in((-28,20),(27,21),(-22,-20),(25,-16),(3,39))]
    w.sky=(.018,.040,.046);w.skyp=1;w.sun=((.4,.5,.8),(.45,.8,1),.22,.1);w.finish(SPP,meta=dict(title='Morrow Fen',fog=[.022,.058,.058],fogd=.0125,fogh=.03,expo=1.5,litK=2.0,sky='dusk',skyTop=[.012,.035,.055],skyHor=[.03,.075,.075],motes=1,partC=[.35,1,.65],wet=0,plane=0,gloss=1,bloom=.42,halo=.15,water=[.003,.012,.011],steamK=1.4))
def tarn():
    w=World('tarn',(170,170),seed=33);r=w.r;gz=lambda x,y:.5+.35*nz(x*.06,y*.06)+.1*nz(x*.3,y*.3)-max(0,x-22)*.075+max(0,-x-48)*.35;op=lambda x,y:-56<x<33 and abs(y)<66
    w.terrain('sand_b',-85,-85,60,85,gz,1.4);w.quad('water',(-60,-480,-.62),(540,0,0),(0,960,0),60);w.terrain('sand_b',-480,-480,-84,480,lambda x,y:12+30*nz(x*.01,y*.01)+(-84-x)*.15,14);w.walkfn(lambda x,y:gz(x,y) if op(x,y) else None)
    # three dead ships being cut apart: ribs, keel, half-stripped plating
    def wreck(cx,cy,Ln,R,yaw,skin,seed):
        rr=random.Random(seed);L=fr(cx,cy,yaw);n=int(Ln/3.6)
        for k in range(n+1):
            a=-Ln/2+k*Ln/n;t=1-(abs(a)/(Ln/2))**2.6*.55;th=np.linspace(-.35,pi+.35 if rr.random()<.75 else rr.uniform(1.4,2.6),17);P=[(*L(a,-R*t*cos(q))[:2],max(-1,R*t*1.05*sin(q)+1)) for q in th];w.tube('rust',P,.34,7)
            for q in(P[2],P[-3]):
                if q[2]<4:w.round(q[0],q[1],.7,9)
        w.tube('rust_d',[L(-Ln/2,0,R+1.1),L(Ln/2,0,R+1.1)],.5,8)
        for k in range(n):
            a0,a1=-Ln/2+k*Ln/n,-Ln/2+(k+1)*Ln/n
            for j in range(12):
                if rr.random()<skin and not(j<2 or j>10):
                    q0,q1=j/12*pi,(j+1)/12*pi;t0,t1=[1-(abs(a)/(Ln/2))**2.6*.55 for a in(a0,a1)];F=lambda a,t,q:A((*L(a,-R*1.03*t*cos(q))[:2],R*1.08*t*sin(q)+1));G=np.stack([np.stack([F(a0+(a1-a0)*u,t0+(t1-t0)*u,q0+(q1-q0)*v) for v in np.linspace(0,1,3)]) for u in np.linspace(0,1,4)]);uv=np.stack(np.meshgrid(np.linspace(0,3.6,4)+k*3.6,np.linspace(0,R/4,3)+j*R/4,indexing='ij'),-1);m=rr.choice(['rust','rust','metal_o','rust_d','hull']);w.grid(m,G,uv);w.grid(m,G*A([1,1,1])-A([0,0,.06]),uv,flip=True)
    wreck(2,34,58,13,.12,.52,1);wreck(16,-22,40,9,1.35,.45,2);wreck(88,40,110,24,.35,.8,3);wreck(120,-70,90,20,-.5,.7,4)
    # furnaces
    for i,(x,y) in enumerate(((-38,-34),(-40,-6),(-38,24),(-36,50))):
        z=gz(x,y);w.lathe('rust_d',(x,y,z-1),[(5.2,0),(5,3),(3.4,8),(2,11),(1.9,19),(2.2,19.3)],20);w.round(x,y,5.3,20);w.lathe('metal_d',(x,y,z+4),[(4.7,0),(5,.1),(4.9,.6),(4.4,.7)],20);q=(x+4.75,y);w.lathe('metal_d',(x+4.0,y,z-.2),[(1.9,0),(1.9,2.6),(1.2,3.3)],14);w.obox('lit_255_120_30',(x+5.86,y,z+.35),(.2,1.5,1.7),0,step=3);w.light((x+7.0,y,z+1.6),(1,.38,.08),900,.7,1.1);w.lathe('lit_255_110_30',(x,y,z+18.2),[(1.8,0),(.05,.05)],14);w.light((x,y,z+20.5),(1,.4,.1),700,1,1.);w.floats.append(dict(k='steam',p=[x,z+19,-y],s=5));w.floats.append(dict(k='steam',p=[x+8,z,-y],s=1.6))
        w.box('lit_255_90_20',x+7.4,y-.35,z+.0,x+12.5,y+.35,z+.12);w.box('rust_d',x+7.2,y-.65,z-.3,x+12.8,y-.35,z+.3);w.box('rust_d',x+7.2,y+.35,z-.3,x+12.8,y+.65,z+.3);w.light((x+10,y,z+.8),(1,.35,.07),160,.6,.3);w.solid(x+7.2,y-.6,x+12.8,y+.6,.4)
    for x,y,h,a in((-14,8,24,.3),(25,8,30,2.6),(-12,60,22,-1)):
        z=gz(x,y)
        for sx in(-1.3,1.3):
            for sy in(-1.3,1.3):w.tube('metal_o',[(x+sx,y+sy,z-1),(x+sx*.6,y+sy*.6,z+h)],.17,6)
        for k in np.arange(0,h-2,3):t=1-.4*k/h;w.tube('rust_d',[(x-1.3*t,y-1.3*t,z+k),(x+1.3*t,y-1.3*t,z+k+3)],.08,4);w.tube('rust_d',[(x+1.3*t,y+1.3*t,z+k),(x+1.3*t,y-1.3*t,z+k+3)],.08,4);w.tube('rust_d',[(x-1.3*t,y+1.3*t,z+k),(x-1.3*t,y-1.3*t,z+k+3)],.08,4)
        L=fr(x,y,a);w.tube('metal_o',[L(-7,0,z+h),L(19,0,z+h+2)],[.5,.25],6);w.tube('rust_d',[L(0,0,z+h+5),L(18,0,z+h+2)],.06,4);w.tube('rust_d',[L(0,0,z+h+5),L(-7,0,z+h)],.06,4);w.tube('metal_o',[L(0,0,z+h),L(0,0,z+h+5)],.25,6);w.obox('metal_d',L(-6,0,z+h-1.6),(2.4,2,1.6),a);w.tube('rust_d',[L(15,0,z+h+1.6),L(15,0,z+9)],.05,4);w.obox('rust',L(15,0,z+7),(3.4,2.4,1.6),a+.3);w.round(x,y,1.9,20);w.lamp(L(2,0,z+h-.8),WHITE,420,.2);w.lamp(L(18,0,z+h+1.6),RED,40,.12)
    for x,y,a in((-22,-46,.1),(-10,-34,-.2),(-24,-20,1.5),(-23,12,.05),(-24,38,1.6),(-6,-6,.3),(-46,8,1.57),(-48,38,1.6)):house(w,x,y,a,r.uniform(6,9),r.uniform(5,6.5),r.choice([3.4,3.8,6.2]),r.choice(['rust','metal_o','metal_t','rust_d']),gz(x,y),trim='metal_d',litp=.6,lit=AMB)
    for k in range(70):
        x,y=r.uniform(-50,28),r.uniform(-62,62)
        if abs(x)<9 and y<-36:continue
        a=r.random()*3;s=r.uniform(.8,3);z=gz(x,y);q=r.random()
        if q<.5:w.obox(r.choice(['rust','metal_o','rust_d','hull']),(x,y,z-.1),(s*1.5,s,.12),a,step=.8,tilt=r.uniform(-.3,.5))
        elif q<.75:w.tube(r.choice(['rust','metal_t']),[(x,y,z+.3),(x+s*2*cos(a),y+s*2*sin(a),z+.3)],.3,9)
        else:w.lathe('rust_d',(x,y,z-.2),[(1.1,0),(1.2,.3),(1.2,.6),(.4,.7)],14)
    for x,y in((-9,-58),(9,-58),(-8,-42),(-4,-22),(-16,24),(8,52),(24,-46),(-30,-56)):pole(w,x,y,gz(x,y),AMB,200,5)
    for x,y,a in((-13,-16,1.4),(-14,-2,1.6),(1,-30,3.4)):w.stall(x,y,a,r.choice(['cloth_r','cloth_o']),gz(x,y))
    clutter(w,lambda x,y:op(x,y) and (lambda i,j:w.open[j,i])(*w.ij(x,y)),40,56,gz);w.ship(0,-53,gz(0,-53),pi/2);far(w,'rock_b',9,250,420,30,90,60,-10)
    w.mark('spawn',0,-34,pi/2);w.mark('land',0,-42,pi/2);w.mark('dock',6,-44,pi);w.mark('boss',-6,16,0);[w.mark('hide',*h) for h in((-50,-20,0),(26,52,pi),(-46,58,0))];[w.mark('clue',*c) for c in((-28,-34),(-29,-8),(10,10),(-28,26),(20,-40))]
    sun=w.lite((.88,.30,.17),(1,.42,.16),4.2,.05,1.2,(.20,.14,.15),1);sun['lit']=.35;sun['shade']=.17;w.finish(SPP,meta=dict(title='Tarn Vesk',fog=[.36,.20,.13],fogd=.0065,fogh=.016,expo=.92,sky='day',skyTop=[.10,.11,.17],skyHor=[.62,.31,.16],sun=sun,dust=1,partC=[1,.45,.18],wet=.55,plane=-.62,gloss=1,bloom=.4,halo=.11,water=[.012,.012,.014],env=.8))
def halcyon():
    w=World('halcyon',(120,180),seed=44);r=w.r;H=8.5;R0=20;hall=lambda y:abs(y)<86
    op=lambda x,y:abs(x)<H-.4 and abs(y)<80 or math.hypot(x,y)<R0-.6 or abs(y-48)<3 and -30<x<0 or abs(y+42)<3 and -30<x<0 or math.hypot(x+34,y-48)<7 or math.hypot(x+34,y+42)<7;w.walkfn(lambda x,y:0 if op(x,y) else None)
    for y0,y1 in((-88,-17),(17,88)):
        w.quad('marble',(-H,y0,0),(2*H,0,0),(0,y1-y0,0),.9)
        for x in(-H+1.2,H-1.2):w.box('metal_w',x-.25,y0,0,x+.25,y1,.05,step=1.2)
        w.box('metal_d',-H-1.2,y0,4.6,-H+.3,y1,5.1,step=1.2);w.box('metal_d',H,y0,0,H+.6,y1,.9,step=1.2)
        for y in np.arange(y0+4,y1,8):
            for sd in(-1,1):
                P=[(sd*(H+.2),y,0),(sd*(H+.5),y,3),(sd*(H+.1),y,6.4),(sd*(H-2.2),y,9),(sd*3.2,y,10.4),(0,y,10.7)];w.tube('metal_w',[P[0]]+[tuple(A(P[i])*(1-t)+A(P[i+1])*t) for i in range(5) for t in(.34,.67,1)],.38,8)
            for k in range(3):w.tube('metal_d',[(H+.35,y-4+k*2.66,.9),(H+.35,y-4+k*2.66,6.4)],.07,5)
            if r.random()<.62:w.quad('metal_w',(-3.2,y-4,10.3),(0,8,0),(6.4,0,0),1.6)
            if r.random()<.55:w.quad('metal',(-H,y-4,6.3),(0,8,0),(H-3.2,0,3.9),1.6)
            c=TEAL if r.random()<.6 else RED
            if r.random()<.7:w.bar((-H+.12,y-1.2,4.2),(-H+.12,y+1.2,4.2),c,55,.05)
            if r.random()<.45:w.obox('metal_t',(-H+.5,y+2.6,0),(.9,2.2,1.3),0,step=.7);w.obox('lit_20_110_115',(-H+.97,y+2.6,.9),(.04,1.6,.3),0,step=3);w.light((-H+1.7,y+2.6,1.4),TEAL,16,.3,.2);w.solid(-H,y+1.5,-H+1,y+3.7,1.3)
        for a,b in(((-88,-45),(-39,-17)) if y0<0 else ((17,45),(51,88))):w.box('metal_w',-H-1,a,0,-H,b,4.6,step=1.2)
        for x in(-3.2,3.2):w.tube('metal_d',[(x,y0,10.3),(x,y1,10.3)],.22,7)
        for x in(-H+.4,H+.3):w.tube('metal',[(x,y0,5.6),(x,y1,5.6)],.2,8)
    # the hub: a dead beacon lamp under a glass crown
    w.lathe('marble',(0,0,0),[(R0,0),(.01,0)],56);w.lathe('metal_w',(0,0,0),[(R0,0),(R0,5)],64,yaw=pi*.63,sweep=pi*.74);w.lathe('metal_w',(0,0,0),[(R0-.12,5),(R0-.12,0)],64,yaw=pi*.63,sweep=pi*.74);w.lathe('metal_d',(0,0,5),[(R0-.3,0),(R0+.3,.1),(R0+.3,.6),(R0-.3,.7)],64)
    for k in range(16):
        a=k/16*2*pi+.19;w.tube('metal_w',[((R0-.1)*cos(a)*q,(R0-.1)*sin(a)*q,z) for q,z in((1,0),(1.01,5),(.96,9),(.8,13),(.55,16),(.22,17.6))],.36,8)
        if k%2 and not(abs(sin(a))>.86):w.round((R0-.6)*cos(a),(R0-.6)*sin(a),.5,8)
    for q,z in((.96,9),(.8,13),(.55,16),(.22,17.6)):w.tube('metal_d',[((R0-.1)*q*cos(a),(R0-.1)*q*sin(a),z) for a in np.linspace(0,2*pi,49)],.2,7,cap=False)
    w.lathe('metal_t',(0,0,0),[(4.6,0),(4.6,.5),(4,.55),(4,1),(3.3,1.05),(2.4,2.4),(2.0,2.6)],32);w.lathe('gold',(0,0,2.6),[(1.9,0),(2.0,.3),(1.6,.4)],24);w.lathe('metal_t',(0,0,7.2),[(1.6,0),(2.1,.2),(1.7,1.1),(.5,2.1),(.4,8.5)],24);w.round(0,0,4.7,8)
    for a in np.linspace(0,2*pi,13)[:-1]:w.tube('gold',[(1.7*cos(a),1.7*sin(a),2.9),(1.95*cos(a),1.95*sin(a),5),(1.7*cos(a),1.7*sin(a),7.3)],.07,6)
    w.rockball('lit_255_170_80',(0,0,4.6),.42);w.light((0,0,4.6),(1,.62,.25),420,.5,2.2)
    for y in(48,-42):
        w.quad('metal',(-30,y-3.2,0),(22,0,0),(0,6.4,0),1);w.box('metal_w',-30,y+3.2,0,-H-1,y+3.6,4.6);w.box('metal_w',-30,y-3.6,0,-H-1,y-3.2,4.6);w.box('metal_d',-30,y-3.6,4.6,-H-1,y+3.6,4.9);w.box('metal_d',-H-1.1,y-2.6,0,-H+.05,y+2.6,3.6,skip='',step=2) if 0 else None
        w.lathe('metal',(-34,y,0),[(7.4,0),(.01,0)],32);w.lathe('metal_w',(-34,y,0),[(7.4,0),(7.6,4.5),(6,6.6),(.1,7.6)],32,yaw=.5,sweep=2*pi-1.0);w.lathe('metal_t',(-34,y,0),[(.1,7.5),(5.9,6.5),(7.5,4.5),(7.3,0)],32,yaw=.5,sweep=2*pi-1.0);w.lamp((-34,y,5.6),r.choice([RED,TEAL]),220,.25)
        for k in range(4):a=1+k*1.15;w.crate(-34+5.4*cos(a),y+5.4*sin(a),0,r.uniform(.9,1.4),a)
        for xx in(-13,-21,-28):w.bar((xx,y+3.1,3.9),(xx+2,y+3.1,3.9),TEAL,50,.05)
    for y in(48,-42):w.box('metal_w',-H-1,y-3,3.6,-H,y+3,4.6,step=1.2);w.box('metal_o',-H-1.05,y-3.1,0,-H+.12,y-2.8,3.6,step=1);w.box('metal_o',-H-1.05,y+2.8,0,-H+.12,y+3.1,3.6,step=1)
    w.solid(-H-1,-88,-H,-45,8);w.solid(-H-1,-38.8,-H,-17,8);w.solid(-H-1,17,-H,44.8,8);w.solid(-H-1,51.2,-H,88,8)
    for x,y in((-5,28),(5,33),(-4,62),(4.6,-27),(-5,-62),(5,70),(6,-55)):
        for k in range(5):w.obox(r.choice(['metal_w','metal_d','metal_t']),(x+r.uniform(-1,1),y+r.uniform(-1,1),r.uniform(0,.3)),(r.uniform(.5,1.8),r.uniform(.4,1.2),r.uniform(.08,.5)),r.random()*3,step=.7,tilt=r.uniform(-.3,.3))
        w.round(x,y,1.2,.9)
    for x,y,a in((-5.6,-30,pi/2),(-5.6,36,pi/2),(12.5,-9,-2.2),(11.5,11,-.7)):w.stall(x,y,a,r.choice(['cloth_t','cloth_w','cloth_o']),0,3,1.8,col=WARM)
    for x in(-6.3,6.3):
        for y in(24,40,56,-26,-40,-56):w.lathe('metal_t',(x,y,0),[(.75,0),(.75,.6),(.6,.65),(.55,.55)],12);w.rock('leaf',(x,y,1.1),(.7,.7,.8),int(y),8,.6);w.round(x,y,.8,1.4)
    w.box('metal_d',-H-1,86,0,H+1,87,12);w.box('metal_d',-H-1,-87,0,H+1,-86,12);w.sign((0,86,4),-pi/2,6,3.6,5,TEAL,120);w.ship(0,-70,0,pi/2);clutter(w,op,14,70);w.solid(-9,-90,9,-79,9)
    w.mark('spawn',0,-48,pi/2);w.mark('land',0,-59,pi/2);w.mark('dock',5,-60,pi);w.mark('boss',7,2,pi);[w.mark('hide',*h) for h in((-32,48,0),(-32,-42,0),(0,77,-pi/2))];[w.mark('clue',*c) for c in((12,4),(-12,6),(3,46),(-4,68),(2,-36))]
    sun=w.lite((.72,.22,.60),(1,.93,.82),6.5,.01,1,(.010,.014,.022),1);sun['lit']=1.0;sun['shade']=.25;w.finish(SPP,meta=dict(title='Halcyon',fog=[.012,.017,.026],fogd=.0035,fogh=.0,expo=.85,sky='space',skyTop=[.0015,.003,.006],skyHor=[.002,.003,.005],giant=[.85,.18,-.25,.42],giantC=[.45,.62,.70],sun=sun,motes=1,partC=[.5,.5,.45],wet=.35,gloss=1,bloom=.38,halo=.10))
def ilvane():
    w=World('ilvane',(180,180),seed=55);r=w.r;VX=[(0,0),(-26,22),(30,20),(-20,-26),(24,-20),(6,46),(-50,2),(56,-4)]
    def gz(x,y):
        d=math.hypot(x,y);h=5.5*nz(x*.018,y*.018,5)+1.4*nz(x*.05,y*.05,2)+max(0,d-68)**1.45*.11;f=max(0,1-min(math.hypot(x-a,y-b) for a,b in VX)/17);f=f*f*(3-2*f);p=max(0,1-math.hypot(x,y+56)/20);p=min(1,p*2.4);h=h*(1-.85*f);return h*(1-p)+.4*p
    op=lambda x,y:math.hypot(x,y)<71;pt=[((0,-45),(0,0)),((0,0),(-26,22)),((0,0),(30,20)),((0,0),(-20,-26)),((0,0),(24,-20)),((0,0),(6,46)),((-26,22),(-50,2)),((30,20),(56,-4))]
    def pd(x,y):
        b=99
        for (ax,ay),(bx,by) in pt:t=max(0,min(1,((x-ax)*(bx-ax)+(y-ay)*(by-ay))/((bx-ax)**2+(by-ay)**2)));wob=1.6*sin(t*9);l=math.hypot(bx-ax,by-ay);b=min(b,math.hypot(x-ax-t*(bx-ax)-(by-ay)/l*wob*0,y-ay-t*(by-ay)))
        return b
    w.terrain('grass',-90,-90,90,90,gz,1.4);w.terrain('grass',-480,-480,480,480,lambda x,y:-3 if max(abs(x),abs(y))<96 else gz(x*90/max(abs(x),abs(y)),y*90/max(abs(x),abs(y)))+(max(abs(x),abs(y))-90)*.10+34*max(0,nz(x*.008,y*.008,9)),14);w.walkfn(lambda x,y:gz(x,y) if op(x,y) else None)
    for (ax,ay),(bx,by) in pt: # laid stones
        d=math.hypot(bx-ax,by-ay)
        for t in np.arange(0,d,.75):
            for _ in range(2):x,y=ax+(bx-ax)*t/d+r.uniform(-1.2,1.2),ay+(by-ay)*t/d+r.uniform(-1.2,1.2);w.lathe('rock_g',(x,y,gz(x,y)-.05),[(r.uniform(.3,.55),0),(.4,.10),(.02,.12)],7,r.random()*3)
    def cot(x,y,yaw,W,D):
        z=min(gz(*fr(x,y,yaw)(a,b)[:2]) for a in(-W/2,W/2) for b in(-D/2,D/2));house(w,x,y,yaw,W,D,3.0,'rock_g',z,litp=.75);L=fr(x,y,yaw);e=.8;h=3.1
        for s in(-1,1):o=A(L(-W/2-e,s*(D/2+e),z+2.7));u=A(L(W/2+e,s*(D/2+e),z+2.7))-o;v=A(L(-W/2-e,0,z+2.7+h))-o;(w.quad('leaf',o,u,v,1.2) if s<0 else w.quad('leaf',o+u,-u,v,1.2));(w.quad('wood',o+u-A([0,0,.15]),-u,v,1.4) if s<0 else w.quad('wood',o-A([0,0,.15]),u,v,1.4))
        for s in(-1,1):
            a=L(s*W/2,-D/2,z+3);b=L(s*W/2,D/2,z+3);c=L(s*W/2,0,z+3+h*.86);t=A([a,b,c]);n=A([s*cos(yaw),s*sin(yaw),0]);w.raw('rock_g',t,np.tile(n,(3,1)),A([[0,0],[D,0],[D/2,h]]),A([[0,1,2] if s>0 else [0,2,1]]))
        q=L(W/2-1,D/4,z);w.obox('rock_g',q,(1.1,1.1,6.4),yaw,step=1.2);w.floats.append(dict(k='steam',p=[q[0],z+6.6,-q[1]],s=1.3))
    for x,y,a,W,D in((-12,9,.4,8,6),(12,10,-.5,9,6),(-11,-9,2.7,7,5.6),(12,-8,-2.4,8,6),(-34,30,.7,8,6),(-24,34,-.2,7,5.4),(-34,16,1.5,7,5.6),(38,28,-.7,8,6),(27,31,.1,7,5.6),(-28,-33,2.4,8,6),(-14,-35,3.3,7,5.6),(33,-27,-2.3,8,6),(-2,56,0,9,6.4),(16,50,-1.3,7,5.6),(-59,8,1.2,7,5.6)):cot(x,y,a,W,D)
    # wind towers
    for i,(x,y,h) in enumerate(((0,14,24),(-46,-18,30),(46,6,28),(22,-46,26),(-30,56,30),(46,46,34))):
        z=gz(x,y)-1.5;w.lathe('rock_g',(x,y,z),[(3.1,0),(2.6,4),(1.9,h*.6),(1.5,h),(1.9,h+.4),(1.9,h+1.2),(.1,h+3.4)],18);w.round(x,y,3.3,h);a0=r.random();q=pi/2+math.atan2(-y,-x) if i else 0;n=(cos(q-pi/2),sin(q-pi/2));u=(cos(q),sin(q));C=A((x+n[0]*2.5,y+n[1]*2.5,z+h));w.tube('wood',[(x,y,z+h),tuple(C+A((n[0]*.6,n[1]*.6,0)))],.3,8)
        for k in range(5):
            a=a0+k*2*pi/5;d=A((u[0]*cos(a),u[1]*cos(a),sin(a)));e=A((-u[0]*sin(a),-u[1]*sin(a),cos(a)));Ls=h*.36;w.tube('wood',[tuple(C),tuple(C+d*Ls)],[.16,.06],6);w.sheet(['cloth_r','cloth_w','cloth_o'][i%3],C+d*Ls*.2,C+d*Ls,C+d*Ls*.96+e*1.9,C+d*Ls*.25+e*2.3,.05,6,.05)
        w.lamp((x+n[0]*2.2,y+n[1]*2.2,z+4.2),WARM,40,.12)
    # standing stones and trees
    for k in range(11):a=k/11*2*pi;x,y=58+7.5*cos(a),-6+7.5*sin(a);w.rock('rock_g',(x,y,gz(x,y)+1.3),(.65,.5,r.uniform(1.7,2.9)),k,9,.3);w.round(x,y,.8,4)
    def tree(x,y,s):
        z=gz(x,y) if math.hypot(x,y)<125 else 6;h=r.uniform(8,14)*s;w.tube('bark',[(x,y,z-.6),(x+.2,y,z+h*.85)],[.32*s,.08],7)
        for k in range(11):
            t=.16+k*.078;R=((1-t)*h*.27+.25)*r.uniform(.85,1.12);zz=z+t*h;m=22;a=np.linspace(0,2*pi,m+1)+r.random()*3;j=1+.30*np.where(np.arange(m+1)%2,1,-.75)*np.array([r.uniform(.5,1.3) for _ in range(m+1)]);j[-1]=j[0];rr=A([.04,.45,1.])*R;dz=A([.16*h*.5,.05*h*.5,-R*.42]);P=np.stack([np.stack([x+rr[q]*np.cos(a)*(j if q==2 else 1),y+rr[q]*np.sin(a)*(j if q==2 else 1),np.full(m+1,zz+dz[q])-(np.abs(j-1)*R*.35 if q==2 else 0)],-1) for q in range(3)]);uv=np.stack(np.broadcast_arrays(a[None]*R*.6,(rr*1.2)[:,None]),-1);w.grid('leaf',P,uv);w.grid('leaf',P-A([0,0,.05]),uv,flip=True)
    n=0
    while n<150:
        x,y=r.uniform(-120,120),r.uniform(-120,120)
        if pd(x,y)<4.5 or min(math.hypot(x-a,y-b) for a,b in VX)<14 or math.hypot(x,y+56)<17 or nz(x*.03,y*.03,8)<-.05:continue
        i,j=w.ij(x,y)
        if 0<=i<w.nx and 0<=j<w.ny and math.hypot(x,y)<71 and not w.open[j,i]:continue
        tree(x,y,r.uniform(.8,1.5));w.round(x,y,.5,8);n+=1
    for k in range(60):
        x,y=r.uniform(-85,85),r.uniform(-85,85)
        if pd(x,y)>3 and math.hypot(x,y+56)>15:q=r.uniform(.4,1.6);w.rock('rock_g',(x,y,gz(x,y)),(q*1.3,q,q*.8),k,8,.4);(w.round(x,y,q,1.2) if q>.7 else 0)
    # low walls beside the paths
    for (ax,ay),(bx,by) in pt[1:]:
        d=math.hypot(bx-ax,by-ay);u=((bx-ax)/d,(by-ay)/d);sd=r.choice([-1,1])
        for t in np.arange(13,d-12,1.05):x,y=ax+u[0]*t-u[1]*sd*3,ay+u[1]*t+u[0]*sd*3;w.obox('rock_g',(x,y,gz(x,y)-.3),(1.15,.55,1.2+r.uniform(-.1,.15)),math.atan2(u[1],u[0])+r.uniform(-.06,.06),step=1);w.round(x,y,.5,1)
    for x,y,a in((-4.5,-4.5,2.6),(5,-4,-2.6),(5.6,4,-.8),(-5.4,4.4,.8),(-24,25,0),(30,16,3)):w.stall(x,y,a,r.choice(['cloth_r','cloth_o','cloth_w','cloth_t']),gz(x,y),2.9,1.7)
    for x,y in((-9,-48),(9,-48),(-10,-64),(10,-64),(3,-26),(-3,22),(-14,14),(17,8)):pole(w,x,y,gz(x,y),WARM,60,3.2,'bark',False)
    clutter(w,lambda x,y:op(x,y) and (lambda i,j:w.open[j,i])(*w.ij(x,y)) and pd(x,y)<9,24,50,gz);far(w,'rock_g',16,240,420,70,150,80,-10,.9);w.ship(0,-57,.4,pi/2);[w.floats.append(dict(k='steam',p=[r.uniform(-70,70),1,r.uniform(-70,70)],s=9)) for _ in range(12)]
    w.mark('spawn',0,-34,pi/2);w.mark('land',0,-46,pi/2);w.mark('dock',6,-47,pi);w.mark('boss',1,-1,0);[w.mark('hide',*h) for h in((58,-6,pi),(-52,1,0),(6,64,-pi/2),(-40,-40,.7))];[w.mark('clue',*c) for c in((-26,20),(28,22),(-19,-24),(22,-18),(6,44))]
    sun=w.lite((-.55,.45,.52),(1,.86,.62),4.2,.09,.7,(.40,.50,.60),1.25);w.finish(SPP,meta=dict(title='Ilvane',fog=[.50,.57,.56],fogd=.0062,fogh=.030,expo=.92,grass=1,sky='cloud',skyTop=[.30,.38,.44],skyHor=[.58,.63,.62],sun=sun,motes=1,partC=[.6,.6,.5],wet=.25,gloss=0,bloom=.2,halo=.05,steamK=.9,litK=2.2,env=.8))
def pell():
    w=World('pell',(170,180),seed=66);r=w.r;R0=30;op=lambda x,y:math.hypot(x,y)<R0 or abs(x)<7.5 and -78<y<0 or abs(y)<6 and abs(x)<62 or abs(x)<6 and 0<y<62 or any(math.hypot(x-a,y-b)<13 for a,b in((58,0),(-58,0),(0,60))) or abs(x)<17 and -82<y<-50;w.walkfn(lambda x,y:0 if op(x,y) else None)
    w.quad('marble',(-85,-90,0),(170,0,0),(0,180,0),1.25);w.terrain('rock_s',-480,-480,480,480,lambda x,y:-.5 if max(abs(x),abs(y))<100 else -2+26*max(0,nz(x*.012,y*.012,4))+(max(abs(x),abs(y))-90)*.05,16)
    def col(x,y,h=9,R=.55,m='marble',z=0):w.lathe('gold',(x,y,z),[(R*1.6,0),(R*1.6,.3),(R*1.2,.5)],16);w.lathe('stone_w',(x,y,z+.5),[(R*1.08,0),(R,h*.4),(R*.86,h-1.2)],16);w.lathe('gold',(x,y,z+h-.7),[(R*.9,0),(R*1.7,.4),(R*1.7,.7),(.1,.7)],16);w.round(x,y,R*1.6,h)
    gaps=lambda a:any(abs((a-g+pi)%(2*pi)-pi)<.24 for g in(0,pi/2,pi,-pi/2))
    for rad,h in((R0+1.2,9),(R0+6,9)):
        for k in range(44):
            a=(k+.5)/44*2*pi
            if not gaps(a):col(rad*cos(a),rad*sin(a),h)
    for q in range(4):w.lathe('stone_w',(0,0,8.9),[(R0-.2,0),(R0-.2,1.4),(R0+7.6,1.4),(R0+7.6,0),(R0-.2,0)],22,yaw=q*pi/2+.24,sweep=pi/2-.48);w.lathe('gold',(0,0,10.3),[(R0-.5,0),(R0-.5,.35),(R0,.4)],22,yaw=q*pi/2+.24,sweep=pi/2-.48);w.lathe('stone_d',(0,0,0),[(R0+8.4,0),(R0+8.4,10.4)],24,yaw=q*pi/2+.2,sweep=pi/2-.4)
    for k in range(24):
        a=(k+.5)/24*2*pi
        if not gaps(a):w.lamp((R0+3.6)*A((cos(a),sin(a),0))+A((0,0,7.2)),WARM,170,.28);w.tube('gold',[((R0+3.6)*cos(a),(R0+3.6)*sin(a),7.4),((R0+3.6)*cos(a),(R0+3.6)*sin(a),9)],.03,4)
    # the pool and the golden rings above it
    w.lathe('stone_w',(0,0,0),[(9.4,0),(9.4,.55),(8.7,.6),(8.7,.2)],48);w.lathe('water',(0,0,.32),[(8.75,0),(.01,0)],40);w.round(0,0,9.6,.6)
    for R,t1,t2,z in((5.2,.5,.3,7),(4.1,-.7,.6,7),(3,1.2,-.4,7)):
        P=[A((R*cos(a),R*sin(a),0)) for a in np.linspace(0,2*pi,49)];rot=lambda p:A((p[0]*cos(t2)+p[2]*sin(t2),p[1]*cos(t1)-(-p[0]*sin(t2)+p[2]*cos(t2))*sin(t1),p[1]*sin(t1)+(-p[0]*sin(t2)+p[2]*cos(t2))*cos(t1)));w.tube('gold',[tuple(rot(p)+A((0,0,z))) for p in P],.17,9,cap=False)
    w.rockball('lit_255_205_130',(0,0,7),.85);w.light((0,0,7),(1,.75,.42),900,.9,1.6);w.lathe('gold',(0,0,.2),[(1.1,0),(.5,1),(.22,5.4)],16)
    for a in np.linspace(0,2*pi,13)[:-1]:w.light((7.8*cos(a),7.8*sin(a),.9),(1,.7,.35),30,.3,.4)
    # avenues: columns, planters, lamps
    for y in np.arange(-48,-34,6.5):
        for s in(-1,1):col(s*8.6,y,7,.45)
    for s in(-1,1):
        for x in(40,46):
            for e in(-1,1):col(s*x,e*7.2,7,.45)
        for y in(40,46):col(s*7.2,y,7,.45)
    for x,y in [(s*x,e*4.6) for s in(-1,1) for x in(43,) for e in(-1,1)]+[(s*22*cos(a),22*sin(a)) for s in(-1,1) for a in(-.9,-.45,.45,.9)]+[(s*5.8,-41.5) for s in(-1,1)]:
        w.lathe('gold',(x,y,0),[(1.0,0),(1.15,.7),(1.0,.8),(.9,.6)],16);w.tube('bark',[(x,y,.5),(x+.1,y,2.6)],[.12,.07],6);w.rock('leaf',(x,y,3.3),(1.3,1.3,1.15),int(x*3+y),12,.45);w.round(x,y,1.15,1.6)
    for x,y in((58,0),(-58,0),(0,60)): # pavilions
        for k in range(12):
            a=(k+.5)/12*2*pi;qx,qy=x+13*cos(a),y+13*sin(a)
            if not op(qx+2*cos(a)*-1,qy) or math.hypot(qx,qy)>math.hypot(x,y)-7:col(qx,qy,7.5,.5)
        w.lathe('stone_w',(x,y,7.3),[(14,0),(14,1),(12.6,1.2),(10.6,5),(6.5,8.4),(2.2,9.8),(.1,10)],32);w.lathe('stone_w',(x,y,7.35),[(.1,9.3),(6.3,8),(10.3,4.8),(12.4,.6),(14,0)],32);w.lathe('gold',(x,y,17.2),[(.8,0),(.5,1.2),(.08,3.4)],12);w.lamp((x,y,6.6),WARM,500,.45);w.tube('gold',[(x,y,7),(x,y,16.5)],.05,5)
    # city of towers and the dome ribs
    for k in range(64):
        a=r.random()*6.28;R=r.uniform(76,190);x,y=R*cos(a),R*sin(a)
        if op(x,y) or abs(x)<30 and y<0:continue
        h=r.uniform(22,80)*(1.15-.3*(R<100));W=r.uniform(8,15);q=r.random()
        if q<.5:w.obox('facade_g',(x,y,-1),(W,W,h),a,step=4);w.lathe('gold',(x,y,h-1),[(W*.52,0),(W*.4,W*.25),(.2,W*.55),(.05,W*.95)],18)
        else:w.lathe('facade_g',(x,y,-1),[(W*.55,0),(W*.55,h*.6),(W*.42,h*.62),(W*.42,h),(.1,h+W*.5)],20)
    for k in range(9):
        a=k/9*pi;w.tube('gold',[(205*cos(a)*cos(t),205*sin(a)*cos(t),205*sin(t)-10) for t in np.linspace(0,pi,37)],1.0,6,step=99,cap=False)
    for t in(.35,.75,1.1):w.tube('gold',[(205*cos(t)*cos(a),205*cos(t)*sin(a),205*sin(t)-10) for a in np.linspace(0,2*pi,61)],.8,6,cap=False)
    # walls that shut the plaza in, and shops with banners
    for x0,y0,x1,y1 in((-32,-84,-18,-50),(18,-84,32,-50),(-26,-49,-9.8,-37),(9.8,-49,26,-37),(-54,8.4,-40,24),(40,8.4,54,24),(-54,-24,-40,-8.4),(40,-24,54,-8.4),(-24,40,-8.4,54),(8.4,40,24,54)):
        h=r.uniform(10,16);w.box('stone_w',x0,y0,0,x1,y1,h);w.box('gold',x0-.3,y0-.3,h,x1+.3,y1+.3,h+.5);w.solid(x0,y0,x1,y1,h)
        for t in np.arange(y0+2.5,y1-1.5,4):
            for x,s in((x0,-1),(x1,1)):w.box('lit_150_100_48',min(x,x+s*.06),t-.6,3.4,max(x,x+s*.06),t+.6,6.6,step=9);w.light((x+s*.9,t,5),WARM,34,.4,.25);w.box('gold',min(x,x+s*.2),t-.75,3.2,max(x,x+s*.2),t+.75,3.4)
            if r.random()<.5:s=-1 if x0>0 else 1;x=x0 if x0>0 else x1;w.sheet(r.choice(['cloth_r','cloth_t','cloth_p']),(x+s*.3,t+1.4,9),(x+s*.3,t+2.6,9),(x+s*.34,t+2.6,4),(x+s*.34,t+1.4,4),.02,4,.02)
    w.box('stone_w',-34,-90,0,34,-84,12);w.solid(-34,-90,34,-83,12)
    for k in range(9):a=k*.7+.35;w.stall(17.5*cos(a),17.5*sin(a),a-pi/2,['cloth_r','cloth_p','cloth_w','cloth_t'][k%4],0,3,1.8,col=WARM,frame='gold')
    for s in(-1,1):
        for y in(-78,-66,-54):w.lathe('gold',(s*14,y,0),[(.5,0),(.3,.3),(.12,3)],12);w.lamp((s*14,y,3.3),WARM,130,.3);w.round(s*14,y,.5,3)
    w.ship(0,-68,0,pi/2);w.mark('spawn',0,-44,pi/2);w.mark('land',0,-57,pi/2);w.mark('dock',6,-56,pi);w.mark('boss',12,-3,pi);[w.mark('hide',*h) for h in((62,4,pi),(-62,-3,0),(3,66,-pi/2))];[w.mark('clue',*c) for c in((26,4),(-25,-6),(4,36),(-54,3),(52,-4))]
    sun=w.lite((.62,-.42,.30),(1,.62,.36),2.6,.03,.9,(.16,.17,.30),1);w.finish(SPP,meta=dict(title='Pell Aurum',fog=[.32,.235,.25],fogd=.0036,fogh=.012,expo=1.0,sky='dusk',skyTop=[.055,.07,.17],skyHor=[.62,.36,.27],giant=[-.35,.42,-.85,.30],giantC=[.85,.62,.45],sun=sun,motes=1,partC=[1,.8,.45],wet=.0,plane=0,gloss=.9,bloom=.35,halo=.10,water=[.01,.02,.03]))
def space():
    w=World('space',(20,20),seed=3);w.ship(0,0,-2.6,pi/2,skid=False);w.mark('spawn',0,0,pi/2)
    for b in(-3.4,3.4):w.rockball('lit_90_190_235',(b,-5.15,.3),.42);w.light((b,-7,.3),(.35,.75,1),120,.5,1.3)
    sun=w.lite((.75,.35,.40),(1,.86,.68),7.5,.01,1,(.012,.018,.03),1);w.finish(SPP,meta=dict(title='Space',fog=[.004,.007,.012],fogd=.0,fogh=.0,expo=1.0,sky='space',skyTop=[.0015,.003,.006],skyHor=[.003,.005,.009],giant=[-.62,.10,-.78,.38],giantC=[.80,.50,.32],sun=sun,wet=0,gloss=0,bloom=.45,halo=.16))
if __name__=='__main__':
    for n in sys.argv[sys.argv.index('--')+1:]:globals()[n]()

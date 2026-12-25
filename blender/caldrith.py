"""Caldrith, the Underlight: the bottom street of a planet buried under its own city."""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kit import *
w=World('caldrith',(130,230),seed=11);r=w.r;pi=math.pi
AMB=(1,.50,.17);TEAL=(.12,.78,.80);RED=(1,.10,.07);WARM=(1,.68,.38);PINK=(1,.18,.42);WHITE=(.75,.88,1);GRN=(.35,1,.45)
# The street runs along Y, 13 m wide, bending through a square with a drain well.
H=6.5
def front(x,side,y0,y1,k):
    """one building front. side=+1 means it stands on the +x side and faces -x"""
    d=r.uniform(12,16);h=r.uniform(70,130);m=r.choice(['concrete','concrete_d','metal_d','concrete','rust_d']);f=pi if side>0 else 0;L=y1-y0;out=-side
    set_=r.uniform(0,.8);X=x+side*set_;a,b=sorted((X,X+side*d));w.box(m,a,y0,4.4,b,y1,22,skip='u');w.box('facade' if r.random()<.75 else 'concrete_d',a,y0,22,b,y1,h,skip='u');w.solid(a-.1,y0,b,y1,60)
    # ground floor: pillars, recessed shutters, doorways with light behind
    n=max(2,round(L/4.2));s=L/n
    a2,b2=sorted((X+side*1.3,X+side*d));w.box('metal_d' if m!='metal_d' else 'concrete_d',a2,y0,0,b2,y1,4.4,skip='t')
    for i in range(n+1):
        yy=y0+i*s;a3,b3=sorted((X-side*.12,X+side*1.3));w.box(m,a3,max(y0,yy-.38),0,b3,min(y1,yy+.38),4.4,skip='tu')
    a4,b4=sorted((X-side*.3,X+side*1.3));w.box('metal',a4,y0,3.75,b4,y1,4.42)
    for i in range(n):
        yc=y0+(i+.5)*s;q=r.random();xx=X+side*1.28
        if q<.36: # open shopfront: warm lit room window with frame
            c=r.choice([AMB,WARM,WARM,TEAL,WHITE]);w.quad('lit_%d_%d_%d'%tuple(int(v*150) for v in c),(xx+out*.03,yc+side*(s/2-.7),1.0),(0,-side*(s-1.4),0),(0,0,2.0),9)
            for t in np.linspace(-1,1,5):w.box('metal_d',xx+out*.1-.04,yc+t*(s/2-.7)-.05,.95,xx+out*.1+.04,yc+t*(s/2-.7)+.05,3.05,step=2)
            w.box('metal_d',xx+out*.1-.05,yc-s/2+.6,1.95,xx+out*.1+.05,yc+s/2-.6,2.03,step=2);w.light((xx+out*.7,yc,2.2),c,75,.5,.35)
        elif q<.72: # shutter with ribs
            for z in np.arange(.1,3.3,.3):w.box('rust' if r.random()<.25 else 'metal',xx+out*.13-.1,yc-s/2+.65,z,xx+out*.13+.1,yc+s/2-.65,z+.2,step=1.5)
        else: # door with a lamp over it
            w.box('rust_d',xx+out*.08-.06,yc-.7,0,xx+out*.08+.06,yc+.7,2.5);c=r.choice([RED,AMB,TEAL]);w.bar((xx+out*.2,yc-.5,2.8),(xx+out*.2,yc+.5,2.8),c,32,.04);w.obox('metal_d',(xx+out*.5,yc+1.3,0),(.8,.6,1.3),0,step=.8)
    # upper floors: ledges, balconies, boxes, ducts
    for z in(8.5,12.6,16.8,21):
        e=r.uniform(.2,.6);a5,b5=sorted((X-side*e,X));w.box(r.choice(['metal_d','concrete_d']),a5,y0,z,b5,y1,z+.35)
        i=y0+1
        while i<y1-3:
            q=r.random()
            if q<.30:
                L2=r.uniform(2.4,4);a6,b6=sorted((X-side*1.7,X));w.box('metal_d',a6,i,z+.3,b6,min(y1,i+L2),z+.45);xx=X-side*1.65
                for t in np.linspace(i,min(y1,i+L2),5):w.tube('rust_d',[(xx,t,z+.45),(xx,t,z+1.45)],.025,4)
                w.tube('rust_d',[(xx,i,z+1.45),(xx,min(y1,i+L2),z+1.45)],.035,5)
                if r.random()<.6:w.sheet(r.choice(['cloth_r','cloth_t','cloth_w','cloth_p']),(xx-side*.06,i+.3,z+1.4),(xx-side*.06,i+1.5,z+1.4),(xx-side*.12,i+1.5,z+.2),(xx-side*.12,i+.3,z+.2),.02,3,.02)
                w.quad('lit_140_84_38',(X-side*.03,i+(L2-.6 if side>0 else .6),z+.6),(0,-side*(L2-1.2),0),(0,0,2.1),9);w.light((X-side*.8,i+L2/2,z+1.9),WARM,46,.4,.3)
            elif q<.55:a6,b6=sorted((X-side*.75,X));w.box('metal',a6,i,z+1,b6,i+1.3,z+2.1,step=.9);w.lathe('metal_d',(X-side*.4,i+.65,z+2.1),[(.35,0),(.35,.2),(.02,.21)],10)
            elif q<.72:w.quad('lit_%d_%d_%d'%r.choice([(120,70,28),(30,90,95),(110,25,18)]),(X-side*.03,i+(1.4 if side>0 else 0),z+1),(0,-side*1.4,0),(0,0,1.5),9)
            i+=r.uniform(2.6,4.6)
    for _ in range(r.randint(2,4)):
        yy=r.uniform(y0+.5,y1-.5);R=r.uniform(.1,.32);xx=X-side*(R+.1);w.tube(r.choice(['rust','metal_d','rust_d','metal_t']),[(xx,yy,r.choice([0,4.5])),(xx,yy,r.uniform(20,60))],R,9)
        for z in np.arange(5,20,3.7):w.lathe('metal_d',(xx,yy,z),[(R+.02,0),(R+.07,.02),(R+.07,.2),(R+.02,.22)],9)
    # signs hung over the street
    for _ in range(max(1,int(L/9))):
        yy=r.uniform(y0+1.5,y1-1.5);c=r.choice([AMB,AMB,TEAL,RED,PINK,WARM,WHITE]);k=r.randrange(8)
        if r.random()<.6:
            z=r.uniform(4.8,9);hh=r.uniform(3.4,6);xx=X-side*1.5
            for fc in(-pi/2,pi/2):w.sign((xx,yy,z),fc,hh/4,hh,k,c,70,.1,True)
            w.box('metal_d',min(xx,X),yy-.06,z+hh+.1,max(xx,X),yy+.06,z+hh+.25);w.box('metal_d',min(xx,X),yy-.06,z-.25,max(xx,X),yy+.06,z-.1)
        else:w.sign((X-side*.35,yy,4.55),f,r.uniform(2.6,3.6),r.uniform(1.6,2.1),k,c,85)
Ys=[-112]
while Ys[-1]<112:Ys.append(min(112,Ys[-1]+r.uniform(11,18)))
for a,b in zip(Ys[:-1],Ys[1:]):
    for sd in(-1,1):
        m=(a+b)/2
        if -14<m<14:continue                   # the square
        if sd>0 and 47<m<62 or sd<0 and -62<m<-46:continue   # side alleys
        front(sd*H,sd,a+.02,b-.02,0)
# street bed, kerbs and gutters
w.terrain('street',-H-2,-112,H+2,112,lambda x,y:.05*(abs(x)/H)**2+.035*noise.noise(Vector((x*.3,y*.3,0))),1.1);w.walk(-H+.1,-108,H-.1,108,0)
for sd in(-1,1):
    for a,b in((-112,-18),(18,112)):w.box('concrete_d',min(sd*(H-1.5),sd*(H+1.4)),a,0,max(sd*(H-1.5),sd*(H+1.4)),b,.16,step=1.2);w.walk(min(sd*(H-1.5),sd*H),max(a,-108),max(sd*(H-1.5),sd*H),min(b,108),.16)
# the square: 44 m wide with a round shaft in the roof far above, letting down a little grey light
Q=22;w.terrain('street',-Q-2,-19,Q+2,19,lambda x,y:-.02+.03*noise.noise(Vector((x*.3,y*.3,4))),1.1);w.walk(-Q+.3,-17.5,Q-.3,17.5,0)
for sd in(-1,1):
    for y0 in(-18,0):
        front(sd*Q,sd,y0,y0+18,1)
    for e in(-1,1):
        x0,x1=sorted((sd*(H+1),sd*(Q+10)));y0,y1=sorted((e*18,e*24));w.box('concrete',x0,y0,0,x1,y1,24,skip='u');w.box('facade',x0,y0,24,x1,y1,110,skip='u');w.solid(x0,y0,x1,y1,60);w.box('metal_d',x0,min(e*17.4,e*18),3.7,x1,max(e*17.4,e*18),4.2)
        w.sign((sd*13.5,e*18,5.2),-e*pi/2,7,4.2,r.randrange(8),r.choice([TEAL,PINK]) if sd*e>0 else AMB,190)
        for xx in(9.5,13,17.5):w.box('rust_d',sd*xx-.9,min(e*17.85,e*18),0,sd*xx+.9,max(e*17.85,e*18),2.8);w.bar((sd*xx-.6,e*17.7,3.1),(sd*xx+.6,e*17.7,3.1),r.choice([AMB,WARM,TEAL]),30,.04)
# the well in the middle: steaming drain with rail
w.lathe('concrete',(0,0,0),[(4.3,0),(4.3,.75),(3.7,.8),(3.7,-3)],36);w.round(0,0,4.5,1);w.lathe('street',(0,0,-3),[(3.8,0),(.01,.01)],24)
for a in np.linspace(0,2*pi,13)[:-1]:w.tube('rust_d',[(4*math.cos(a),4*math.sin(a),.75),(4*math.cos(a),4*math.sin(a),1.5)],.04,5)
w.tube('rust_d',[(4*math.cos(a),4*math.sin(a),1.5) for a in np.linspace(0,2*pi,37)],.045,6,cap=False);w.light((0,0,-1.6),TEAL,420,.8,.8);w.floats.append(dict(k='steam',p=[0,-1,0],s=5))
# side alleys off the street
for sd,ya,yb in((1,48.5,53.5),(-1,-55,-50)):
    x0,x1=sorted((sd*H,sd*(H+34)));w.terrain('street',x0,ya-1,x1,yb+1,lambda x,y:.02*noise.noise(Vector((x*.4,y*.4,2))),1.1);w.walk(x0-sd,ya+.2,x1-sd,yb-.2,0)
    for y0,y1 in((ya-13,ya),(yb,yb+13)):w.box('concrete_d',x0,y0,0,x1,y1,26,skip='u');w.box('facade',x0,y0,26,x1,y1,100,skip='u');w.solid(x0,y0,x1,y1,60)
    w.box('rust_d',sd*(H+34)-1,ya-2,0,sd*(H+34)+1,yb+2,30);w.solid(sd*(H+34)-1.2,ya-2,sd*(H+34)+1.2,yb+2,30)
    for k in range(5):
        xx=sd*(H+4+k*6.4);c=r.choice([RED,AMB,TEAL]);e=ya+.05 if k%2 else yb-.05;w.box('rust',xx-.6,min(e,e+(.12 if k%2 else -.12)),0,xx+.6,max(e,e+(.12 if k%2 else -.12)),2.4);w.lamp((xx,e+(.35 if k%2 else -.35),2.9),c,60,.1);w.tube('rust',[(xx+1.4,ya+.3,0),(xx+1.4,ya+.3,20)],.14,8)
        if k%2:w.crate(xx+2,yb-.9,0,1.1,.2)
        else:w.barrel(xx+2.2,ya+.7);w.barrel(xx+2.9,ya+.6)
    w.floats.append(dict(k='steam',p=[sd*(H+15),0,-(ya+yb)/2],s=2.2));w.mark('hide',sd*(H+27),(ya+yb)/2,pi if sd>0 else 0);w.mark('clue',sd*(H+20),(ya+yb)/2+1)
# catwalks, pipes and cables across the street
for y in(-92,-66,-33,29,41,74,99):
    z=r.choice([7.2,9.4,13.2]);wd=r.uniform(1.6,2.6);w.box('metal_d',-H-1,y,z,H+1,y+wd,z+.22,step=1.3)
    for yy in(y,y+wd):
        w.tube('rust_d',[(-H,yy,z+1.15),(H,yy,z+1.15)],.04,5)
        for x in np.linspace(-H,H,8):w.tube('rust_d',[(x,yy,z+.2),(x,yy,z+1.15)],.025,4)
    for x in(-3,3):w.box('metal_d',x-.1,y-.1,z-.35,x+.1,y+wd+.1,z)
    w.bar((-2,y+wd/2,z-.12),(2,y+wd/2,z-.12),r.choice([AMB,WHITE,TEAL]),85,.05)
for y in np.arange(-108,108,9.5):
    if abs(y)<20:continue
    z=r.uniform(5.4,12);w.cable((-H,y,z),(H,y+r.uniform(-3,3),z+r.uniform(-1,1)),r.uniform(.5,1.4));w.cable((-H,y+.5,z+.4),(H,y+r.uniform(-2,4),z+.3),r.uniform(.4,1.8),.05)
    if r.random()<.55:
        R=r.uniform(.3,.7);z=r.uniform(14,24);w.tube(r.choice(['rust','metal_t','metal_d']),[(-H-1,y,z),(H+1,y,z)],R,12)
        for x in(-4,0,4):w.tube('metal_d',[(x-.15,y,z),(x+.15,y,z)],R+.08,12)
for k in range(9):y=r.uniform(-100,100);z=r.uniform(26,60);w.tube('metal_d',[(-H-2,y,z),(H+2,y+r.uniform(-8,8),z+r.uniform(-3,3))],r.uniform(.6,1.8),12)
for k in range(6):y=-95+k*38;z=34+k%3*13;w.box('concrete_d',-H-2,y,z,H+2,y+r.uniform(5,9),z+3)
# lamp posts, clutter, stalls
for y in np.arange(-100,101,16):
    if abs(y)<19:continue
    sd=1 if int((y+100)/16)%2 else -1;x=sd*(H-1.75);w.tube('metal_d',[(x,y,0),(x,y,4.6)],[.09,.06],8);w.tube('metal_d',[(x,y,4.5),(x-sd*1.1,y,4.7)],.045,6);w.lathe('metal_d',(x-sd*1.1,y,4.45),[(.3,0),(.24,.12),(.06,.28)],10);w.lamp((x-sd*1.1,y,4.42),AMB,150,.13);w.round(x,y,.2,4);w.floats.append(dict(k='cone',p=[round(x-sd*1.1,2),4.4,-round(float(y),2)],s=1,c=AMB))
for x,y,a,c in((-4.6,-84,pi/2,'cloth_r'),(4.6,-73,-pi/2,'cloth_t'),(4.6,-40,-pi/2,'cloth_o'),(-4.6,-28,pi/2,'cloth_w'),(-4.6,33,pi/2,'cloth_t'),(4.6,38,-pi/2,'cloth_r'),(-4.6,63,pi/2,'cloth_o'),(4.6,82,-pi/2,'cloth_p'),(-13,8,.5,'cloth_r'),(-13.5,-7,2.4,'cloth_t'),(13,-8,-2.6,'cloth_o'),(14,7,-.6,'cloth_w'),(7.5,12.5,0,'cloth_p')):w.stall(x,y,a+pi if abs(x)<6 else a,c,.16 if abs(x)<6 else 0,col=r.choice([AMB,WARM,WARM,(1,.35,.15)]));w.floats.append(dict(k='steam',p=[x,2.4,-y],s=1.0)) if r.random()<.5 else 0
for _ in range(46):
    y=r.uniform(-104,104);sd=r.choice([-1,1])
    if abs(y)<20 or 44<y<58 and sd>0 or -59<y<-46 and sd<0:continue
    x=sd*r.uniform(H-.9,H-.4);(w.crate(x,y,.16,r.uniform(.6,.95),r.random()*3) if r.random()<.55 else w.barrel(x,y,.16))
for x,y in((-19,14),(-18,15),(19,-15),(20,-14),(-20,-3),(19.5,1)):w.crate(x,y,0,1.3,r.random()*2)
w.crate(-18.6,14.6,1.2,.9,.4)
# landing deck at the south end, exit north
w.box('metal_d',-H-1.2,-112.4,0,H+1.2,-111.6,14);w.box('metal_d',-H-1.2,111.6,0,H+1.2,112.4,20);w.sign((0,111.5,6),-pi/2,9,5.4,2,TEAL,260)
w.solid(-9,-113,9,-108,20);w.solid(-9,108.5,9,113,20)
for k in range(8):w.bar((-H+.2+k*1.8,-111.4,3+(k%2)*2),(-H+1.2+k*1.8,-111.4,3+(k%2)*2),AMB,30,.05)
w.ship(0,-99,0,pi/2);
w.mark('spawn',0,-22,pi/2);w.mark('land',0,-88.5,pi/2);w.mark('boss',-14.6,2.2,0);w.mark('dock',4.4,-90.5,pi);w.mark('hide',0,100,-pi/2);w.mark('hide',-19,-12,0);w.mark('hide',18,11,pi);w.mark('clue',3,-62,0);w.mark('clue',-3,70,0);w.mark('clue',12,14.5,0);w.mark('clue',0,93,0)
w.sun=((.03,-.02,1),(.62,.80,1),.16,.25);w.sky=(.020,.034,.042);w.skyp=1
w.finish(int(os.environ.get('SPP','96')),meta=dict(title='The Underlight',fog=[.030,.050,.056],fogd=.0125,fogh=.010,expo=1.0,rain=1,wet=1,traffic=1,sky='city'))

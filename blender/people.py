"""Hunter, crowd and ship parts. All people share one skeleton so any coat, head and gear can be mixed. Faces +Y here."""
import bpy,bmesh,numpy as np,math,os,json,gzip,base64,random
from mathutils import Vector,noise as mnoise,Matrix
from mathutils.kdtree import KDTree
ROOT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..');A=np.array;pi=math.pi
B={'hips':(None,(0,0,.98),(0,0,1.10)),'spine':('hips',(0,0,1.10),(0,.0,1.30)),'chest':('spine',(0,0,1.30),(0,-.01,1.50)),'neck':('chest',(0,-.01,1.50),(0,.0,1.60)),'head':('neck',(0,.0,1.60),(0,.02,1.82))}
for s,x in(('L',-1),('R',1)):
    B['arm'+s]=('chest',(x*.185,-.01,1.455),(x*.245,-.02,1.17));B['fore'+s]=('arm'+s,(x*.245,-.02,1.17),(x*.285,.03,.92));B['hand'+s]=('fore'+s,(x*.285,.03,.92),(x*.295,.05,.82))
    B['leg'+s]=('hips',(x*.095,0,.95),(x*.105,.01,.52));B['shin'+s]=('leg'+s,(x*.105,.01,.52),(x*.11,-.02,.09));B['foot'+s]=('shin'+s,(x*.11,-.02,.09),(x*.12,.14,.03));B['coat'+s]=('hips',(x*.16,.02,1.0),(x*.24,.04,.40))
B['coatB']=('hips',(0,-.10,1.0),(0,-.22,.40));
fix=lambda p:(p-A([0,0,1.60]))*1.09+A([0,0,1.575])
for s,x in(('L',-1),('R',1)):
    for k in('eye','lid'):q=fix(A([x*.0315,.0665,1.712]));B[k+s]=('head',tuple(q),tuple(q+A([0,.01,0])))
N=list(B);PARTS=[];HEADS={'h_human','h_human2','h_human3','h_human4','h_human5','h_human6','h_dax','hair2','hair3','hair4','hair5','h_long','h_tusk','h_machine','h_cap','hair','hairb','h_warden','hood','mask','cap','conehat'}
def seg(p,k):
    a,b=A(B[k][1]),A(B[k][2]);d=b-a;t=np.clip(((p-a)@d)/(d@d),0,1);return np.linalg.norm(p-a-t[:,None]*d,axis=1)
def weights(p,bones,power=5):
    if len(bones)==1:return np.tile([N.index(bones[0]),0,0,0],(len(p),1)),np.tile([255,0,0,0],(len(p),1))
    D=np.stack([1/np.maximum(seg(p,k),.012)**power for k in bones],1);o=np.argsort(-D,1)[:,:4];
    if o.shape[1]<4:o=np.pad(o,((0,0),(0,4-o.shape[1])))
    w=np.take_along_axis(D,o,1);
    if len(bones)<4:w[:,len(bones):]=0
    w/=w.sum(1,keepdims=True);w=np.round(w*255);w[:,0]+=255-w.sum(1);return A([N.index(k) for k in bones])[o],w
def clear():
    for o in list(bpy.data.objects):bpy.data.objects.remove(o)
def add(name,slot,p,f,bones,power=5,smooth=True,nrm=None,tint=None,bone=None):
    """slot: coat, under, dark, skin, metal, glow, trim"""
    p=A(p,float);f=A(f,int);own=None if bone is None else bone(p)
    if name in HEADS or name=='dax' and (slot in('hair','metal','lens')):p=fix(p)
    if nrm is not None:
        i,w=own or weights(p,bones,power);PARTS.append((name,slot,p,A(nrm),tint,i,w,f));return
    me=bpy.data.meshes.new('t');me.from_pydata(p.tolist(),[],f.tolist());me.update()
    if smooth:n=np.empty(len(p)*3);me.vertices.foreach_get('normal',n);n=n.reshape(-1,3)
    else:
        n=np.repeat(A([q.normal[:] for q in me.polygons]),3,0);p=p[f].reshape(-1,3);f=np.arange(len(p)).reshape(-1,3)
    i,w=weights(p,bones,power);PARTS.append((name,slot,p,n,tint,i,w,f))
def tri(o):
    me=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh();me.calc_loop_triangles();p=np.empty(len(me.vertices)*3);me.vertices.foreach_get('co',p);f=np.empty(len(me.loop_triangles)*3,'i');me.loop_triangles.foreach_get('vertices',f);p=p.reshape(-1,3);M=A(o.matrix_world);return p@M[:3,:3].T+M[:3,3],f.reshape(-1,3)
def blob(name,slot,shapes,bones,voxel=.014,smooth=6,ratio=.5,disp=None,power=5):
    """union of balls (c,(rx,ry,rz)) and limbs (a,b,ra,rb), melted together"""
    clear();bm=bmesh.new()
    for q in shapes:
        if len(q)==2:
            r=bmesh.ops.create_icosphere(bm,subdivisions=3,radius=1)['verts'];[setattr(v,'co',Vector((v.co.x*q[1][0]+q[0][0],v.co.y*q[1][1]+q[0][1],v.co.z*q[1][2]+q[0][2]))) for v in r]
        else:
            a,b,ra,rb=q;a,b=Vector(a),Vector(b);d=b-a;M=Matrix.Translation((a+b)/2)@d.to_track_quat('Z','Y').to_matrix().to_4x4();bmesh.ops.create_cone(bm,cap_ends=True,segments=20,radius1=ra,radius2=rb,depth=d.length,matrix=M)
            for c,R in((a,ra),(b,rb)):bmesh.ops.create_icosphere(bm,subdivisions=2,radius=R*.995,matrix=Matrix.Translation(c))
    me=bpy.data.meshes.new('b');bm.to_mesh(me);o=bpy.data.objects.new('b',me);bpy.context.scene.collection.objects.link(o)
    m=o.modifiers.new('r','REMESH');m.mode='VOXEL';m.voxel_size=voxel;m=o.modifiers.new('s','SMOOTH');m.iterations=smooth;m.factor=.6
    if ratio<1:m=o.modifiers.new('d','DECIMATE');m.ratio=ratio
    p,f=tri(o)
    if disp:p=disp(p)
    add(name,slot,p,f,bones,power=power)
def lattice(P,flip=False):
    a,b=P.shape[:2];i=np.arange(a*b).reshape(a,b);q=np.stack([i[:-1,:-1],i[1:,:-1],i[1:,1:],i[:-1,1:]],-1).reshape(-1,4);q=q[:,::-1] if flip else q;return P.reshape(-1,3),np.concatenate([q[:,[0,1,2]],q[:,[0,2,3]]])
def shell(name,slot,prof,bones,n=56,gap=0,fold=.0,k=9,seed=0,power=4,thick=.012,cy=0,hem=0):
    """garment: prof rows of (z, rx, ry, y offset). gap = front opening angle"""
    z=A(prof,float);t=np.linspace(0,len(z)-1,len(z)*3);pr=np.stack([np.interp(t,np.arange(len(z)),z[:,c]) for c in range(4)],1);th=np.linspace(pi/2+gap/2,pi/2+2*pi-gap/2,n);P=np.zeros((len(pr),n,3))
    for i,(zz,rx,ry,oy) in enumerate(pr):
        g=i/(len(pr)-1)
        for j,a in enumerate(th):
            q=1+fold*(.25+g*1.2)*(math.sin(a*k+seed+g*1.5)+.5*math.sin(a*(k*1.7)+seed*2+g*3))+.03*mnoise.noise(Vector((math.cos(a)*3,math.sin(a)*3,zz*5+seed)));P[i,j]=(math.cos(a)*rx*q,math.sin(a)*ry*q+oy+cy,zz+hem*g*math.sin(a*3+seed)*.03)
    p,f=lattice(P);ins=P*A([1,1,1.]);c=P.mean(1,keepdims=True);d=P-c;d[...,2]=0;ins=P-d/np.maximum(np.linalg.norm(d,axis=2,keepdims=True),1e-6)*thick;p2,f2=lattice(ins,True);m=len(p);last=(len(pr)-1)*n
    rim=[[last+j,last+j+m,last+j+1] for j in range(n-1)]+[[last+j+1,last+j+m,last+j+1+m] for j in range(n-1)];add(name,slot,np.vstack([p,p2]),np.vstack([f,f2+m,rim]),bones,power=power)
def tube(name,slot,pts,rad,bones,n=14,wr=0,seed=0,power=6,cap=True):
    p=A(pts,float);t=np.linspace(0,len(p)-1,max(len(p)*6,8));c=np.stack([np.interp(t,np.arange(len(p)),p[:,k]) for k in range(3)],1)
    for _ in range(3):c[1:-1]=(c[:-2]+c[1:-1]*2+c[2:])/4
    r=np.interp(t,np.arange(len(p)),A(rad,float));T=np.gradient(c,axis=0);T/=np.linalg.norm(T,axis=1,keepdims=True);ref=A([0,1,0.]) if abs(T[:,1]).mean()<.8 else A([1,0,0.]);U=np.cross(T,ref);U/=np.linalg.norm(U,axis=1,keepdims=True);V=np.cross(T,U);a=np.linspace(0,2*pi,n+1);R=r[:,None]*(1+wr*np.sin(t*7+seed)[:,None]*(.6+.4*np.cos(a+seed))[None]);P=c[:,None]+R[...,None]*(np.cos(a)[None,:,None]*U[:,None]+np.sin(a)[None,:,None]*V[:,None]);q,f=lattice(P,True)
    if cap:
        for e,s in((0,1),(len(c)-1,0)):b=len(q);q=np.vstack([q,c[e]]);f=np.vstack([f,[[b,e*(n+1)+i,e*(n+1)+i+1] if s==0 else [b,e*(n+1)+i+1,e*(n+1)+i] for i in range(n)]])
    add(name,slot,q,f,bones,power=power)
def box(name,slot,c,s,bones,rot=(0,0,0),bev=.012):
    clear();bpy.ops.mesh.primitive_cube_add(size=1,location=c,rotation=[math.radians(x) for x in rot]);o=bpy.context.object;o.scale=s;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);m=o.modifiers.new('b','BEVEL');m.width=min(bev,min(s)*.3);m.segments=2;p,f=tri(o);add(name,slot,p,f,bones,smooth=False)
def disc(name,slot,prof,bones,c=(0,0,0),n=24,rot=None):
    a=np.linspace(0,2*pi,n+1);pr=A(prof,float);P=np.stack([pr[:,:1]*np.cos(a),pr[:,:1]*np.sin(a),np.broadcast_to(pr[:,1:],(len(pr),n+1))],-1)
    if rot is not None:P=P@A(Matrix.Rotation(math.radians(rot[0]),3,'X')@Matrix.Rotation(math.radians(rot[1]),3,'Y')).T
    p,f=lattice(P+A(c),True);add(name,slot,p,f,bones)
bpy.ops.wm.read_factory_settings(use_empty=True)
J=lambda k,e=1:B[k][e]
import sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
box_=box;src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'folk.py')).read();ns=globals();keep=box
exec(compile(src,'folk.py','exec'),ns);fbox=ns['box'];ns['box_']=keep
only=os.environ.get('ONLY')
if only!='clothes':ns['STAGE']='heads';heads()
if only!='heads':ns['STAGE']='clothes';clothes()
if only:sys.exit(0)
box=keep
SK=['chest','spine','hips','coatL','coatR','coatB','legL','legR']
top=[(1.115,.170,.146,0),(1.07,.176,.150,0)]
def skirt(n,rows,**k):shell(n,'coat',top+rows,k.pop('b'),k.pop('n',56),k.pop('gap',0),k.pop('fold',.03),k.pop('k',9),k.pop('seed',1),hem=1,thick=.007)
skirt('coat_long',[(.95,.198,.168,0),(.75,.245,.205,-.01),(.55,.275,.235,-.02),(.36,.300,.260,-.03)],b=SK,gap=.42,fold=.045)
skirt('coat_short',[(.95,.192,.164,0),(.84,.206,.178,0),(.835,.204,.176,0)],b=SK[:3]+['legL','legR'],gap=.26,fold=.018,k=8,seed=2)
skirt('robe',[(.95,.194,.168,0),(.7,.230,.205,0),(.4,.258,.238,0),(.10,.288,.268,-.01)],b=SK,fold=.05,k=11,seed=3)
shell('poncho','coat',[(1.53,.10,.09,0),(1.49,.17,.13,0),(1.42,.25,.17,0),(1.25,.31,.215,0),(1.05,.345,.25,0),(.90,.36,.27,0)],['chest','spine','armL','armR'],52,.0,.05,8,4,power=2,hem=1)
shell('collar','coat',[(1.470,.118,.100,-.010),(1.505,.094,.090,-.012),(1.560,.088,.090,-.022),(1.575,.090,.094,-.024),(1.572,.100,.104,-.024),(1.540,.114,.116,-.020),(1.505,.130,.126,-.014)],['chest','neck'],48,.80,.012,5,2,thick=.006)
shell('belt','dark',[(1.12,.172,.144,0),(1.115,.178,.151,0),(1.07,.182,.154,0),(1.065,.174,.147,0)],['spine','hips'],40,0,0);box('belt','metal',(0,.152,1.093),(.055,.02,.05),['hips'])
for x,y in((-.158,.075),(.158,.068),(.12,-.125)):box('belt','dark',(x,y,1.04),(.07,.055,.10),['hips'],(0,0,x*200),.015)
# ---- gear
shell('scarf','trim',[(1.60,.085,.085,0),(1.585,.115,.11,0),(1.53,.128,.125,0),(1.49,.12,.115,0)],['neck','chest'],40,0,.05,7,2);tube('scarf','trim',[(.06,-.10,1.54),(.09,-.17,1.40),(.10,-.18,1.18),(.11,-.20,1.0)],[.045,.055,.06,.05],['chest','spine','coatB'],10,.08,3)
box('pack','under',(0,-.245,1.30),(.33,.18,.40),['chest'],bev=.045);tube('pack','trim',[(-.20,-.25,1.55),(.20,-.25,1.55)],[.065,.065],['chest'],14,.05);box('pack','dark',(0,-.345,1.24),(.22,.05,.2),['chest'],bev=.02)
for x in(-.11,.11):tube('pack','dark',[(x,-.17,1.46),(x,-.02,1.535),(x,.12,1.42),(x,.13,1.22)],[.017]*4,['chest'],6)
tube('satchel','dark',[(-.13,.02,1.525),(0,.145,1.36),(.17,.10,1.10)],[.016]*3,['chest','spine'],6);tube('satchel','dark',[(-.13,.0,1.525),(0,-.15,1.36),(.18,-.06,1.08)],[.016]*3,['chest','spine'],6);box('satchel','under',(.225,.0,.98),(.09,.27,.22),['hips'],(0,-8,0),.03)
# the keeper's lamp: Juno wears it on the left shoulder
disc('lamp','metal',[(0,0),(.048,.002),(.05,.02),(.036,.03),(.036,.095),(.054,.10),(.03,.125),(.0,.127)],['chest'],(-.20,-.01,1.50),16);disc('lamp','glow',[(.0,.034),(.041,.035),(.041,.092),(.0,.093)],['chest'],(-.20,-.01,1.50),12)
# harpoon caster slung across the back
tube('caster','metal',[(-.20,-.215,1.10),(.17,-.225,1.60)],[.028,.026],['chest'],12);tube('caster','dark',[(-.25,-.21,1.03),(-.13,-.215,1.19)],[.045,.043],['chest'],12);disc('caster','metal',[(0,-.03),(.075,-.03),(.075,.03),(0,.03)],['chest'],(-.05,-.245,1.31),18,(90,0));tube('caster','trim',[(.17,-.225,1.60),(.21,-.226,1.655)],[.036,.004],['chest'],6)
# stun pistol in the right hand
h=A(J('handR'));box('gun','dark',h+A([-.022,.012,-.092]),(.026,.095,.040),['handR'],(14,0,0),.008);box('gun','metal',h+A([-.022,.066,-.125]),(.036,.046,.150),['handR'],bev=.008);box('gun','dark',h+A([-.022,.094,-.110]),(.018,.014,.070),['handR'],bev=.004);tube('gun','metal',[h+A([-.022,.068,-.19]),h+A([-.022,.068,-.33])],[.015,.013],['handR'],12);tube('gun','dark',[h+A([-.022,.068,-.21]),h+A([-.022,.068,-.25])],[.020,.020],['handR'],12);tube('gun','glow',[h+A([-.022,.068,-.322]),h+A([-.022,.068,-.336])],[.0165,.0165],['handR'],12)
# umbrella, held up by the right hand (rest arm hangs; the walk code raises it)
tube('umbrella','metal',[h+A([0,.02,-.02]),h+A([0,.02,-.98])],[.011,.009],['handR'],6)
a=np.linspace(0,2*pi,33);rr=np.linspace(0.01,1,8);P=np.stack([rr[:,None]*.62*np.cos(a)*(1-.05*np.abs(np.sin(a*4))*rr[:,None]),rr[:,None]*.62*np.sin(a)*(1-.05*np.abs(np.sin(a*4))*rr[:,None]),np.broadcast_to((-.98+.26*rr**2)[:,None],(8,33))],-1)+h+A([0,.02,0]);p,f=lattice(P);p2,f2=lattice(P+A([0,0,.012]),True);add('umbrella','trim',np.vstack([p,p2]),np.vstack([f,f2+len(p)]),['handR'])
# ---- heads
HB=['head'];E=lambda x,y,z,rx,ry,rz:((x,y,z),(rx,ry,rz))
def dents(D):
    def fn(p):
        q=p.copy()
        for c,r,d in D:l=np.exp(-((p-A(c))**2).sum(1)/(r*r));q+=l[:,None]*A(d)
        return q
    return fn
# rain hood
def hood(name,slot,dy=0,big=1):
    th=np.linspace(-pi*.83,pi*.83,40);v=np.linspace(0,1,14);P=np.zeros((14,40,3))
    for i,t in enumerate(v):
        for j,a in enumerate(th):
            y=-.13+t*.235;r=(.075+.055*math.sin(min(1,t*1.35)*pi/2))*big;drop=max(0,-math.cos(a));P[i,j]=(math.sin(a)*r*(1+.03*math.sin(t*20+a*3)),y+dy-.03*drop+.025*math.cos(a)*t,1.70+math.cos(a)*r*1.14-drop*.055+.012*math.sin(a*5+t*4))
    p,f=lattice(P);C=A([0,0,1.70]);q=P-(P-C)/np.linalg.norm(P-C,axis=2,keepdims=True)*.012;p2,f2=lattice(q,True);n=40;last=13*n;m=len(p);rim=[[last+j,last+j+m,last+j+1] for j in range(n-1)]+[[last+j+1,last+j+m,last+j+1+m] for j in range(n-1)];add(name,slot,np.vstack([p,p2]),np.vstack([f,f2+m,rim])[:,::-1],['head','neck'],power=2)
    blob(name,slot,[E(0,-.115,1.69,.07,.035,.085),E(0,-.09,1.56,.10,.06,.05)],['head','neck','chest'],.012,4,.5)
hood('hood','coat')
# breathing mask
blob('mask','dark',[E(0,.070,1.655,.050,.045,.046),E(0,.108,1.645,.028,.022,.026)],HB,.0075,3,.5)
for x in(-1,1):tube('mask','metal',[(x*.044,.085,1.640),(x*.062,.112,1.628)],[.023,.023],HB,14);tube('mask','dark',[(x*.045,.06,1.63),(x*.07,.02,1.57),(x*.085,-.05,1.50)],[.012]*3,['head','neck','chest'],8,.06)
# Juno's keeper cap: low flat crown, short peak, one offset round eyeglass on a strap
disc('cap','trim',[(.0,.085),(.080,.083),(.094,.070),(.093,.040),(.092,.0),(.086,-.004)],HB,(0,-.004,1.762),28);disc('cap','dark',[(.0935,.004),(.097,.006),(.097,.026),(.0935,.028)],HB,(0,-.004,1.762),28)
P=np.zeros((5,16,3))
for i in range(5):
    for j,a in enumerate(np.linspace(.35,pi-.35,16)):r=.088+i*.014*math.sin(a)**.6;P[i,j]=(math.cos(a)*r,math.sin(a)*r-.004,1.766-.0055*i*math.sin(a))
p,f=lattice(P);p2,f2=lattice(P-A([0,0,.008]),True);add('cap','dark',np.vstack([p,p2]),np.vstack([f,f2+len(p)]),HB)
disc('cap','metal',[(0,0),(.029,0),(.031,.008),(.031,.026),(.025,.030)],HB,(-.034,.084,1.712),18,(-90,0));disc('cap','lens',[(.025,.0),(.018,.005),(0,.007)],HB,(-.034,.112,1.712),16,(-90,0));tube('cap','dark',[(-.034,.09,1.712),(-.085,.02,1.72),(-.06,-.08,1.73),(.05,-.09,1.73),(.088,.0,1.72),(.05,.085,1.716),(-.0,.10,1.712)],[.007]*7,HB,6)
# wide cone rain hat
disc('conehat','trim',[(0,.155),(.03,.135),(.12,.075),(.23,.018),(.255,.0),(.23,.006),(.10,.05),(.0,.09)],HB,(0,-.01,1.755),36)
# machine people: a drum head with a slatted lamp
disc('h_machine','metal',[(0,-.085),(.060,-.08),(.078,-.06),(.080,.05),(.070,.075),(.0,.085)],HB,(0,.0,1.715),20)
for k in range(5):box('h_machine','dark',(0,.077,1.672+k*.020),(.092,.02,.011),HB,bev=.002)
box('h_machine','glow',(0,.071,1.714),(.080,.012,.085),HB,bev=.001);tube('h_machine','dark',[(0,0,1.52),(0,0,1.64)],[.045,.045],['neck','head'],12,.10)
for x in(-1,1):disc('h_machine','metal',[(0,-.012),(.028,-.012),(.028,.012),(0,.012)],HB,(x*.085,0,1.72),12,(0,90))
tube('h_machine','metal',[(.05,-.04,1.79),(.06,-.05,1.93)],[.005,.003],HB,5)
# Dax's extra: a tall wave of white hair, a brass eyepiece on its own arm, a high split collar
disc('dax','metal',[(.013,0),(.024,0),(.026,.008),(.024,.030),(.018,.034)],HB,(.033,.078,1.712),18,(-90,0));disc('dax','lens',[(.019,.0),(.013,.006),(0,.008)],HB,(.033,.108,1.712),16,(-90,0));tube('dax','metal',[(.055,.092,1.714),(.082,.045,1.722),(.086,-.01,1.720)],[.004]*3,HB,6)
shell('dax','trim',[(1.44,.165,.13,0),(1.56,.165,.15,-.02),(1.70,.20,.17,-.05)],['chest'],40,2.2,.01,5,1,thick=.016)
disc('h_warden','trim',[(0,-.10),(.080,-.095),(.090,-.03),(.088,.06),(.074,.125),(.045,.165),(0,.175)],HB,(0,.0,1.725),24);disc('h_warden','dark',[(.0905,-.035),(.096,-.03),(.096,-.012),(.0905,-.008)],HB,(0,0,1.725),24);tube('h_warden','dark',[(0,0,1.50),(0,0,1.64)],[.05,.05],['neck','head'],12,.1)
box('h_warden','glow',(0,.0915,1.735),(.016,.012,.105),HB,bev=.002);box('h_warden','dark',(0,.086,1.735),(.05,.012,.135),HB,bev=.003);tube('h_warden','metal',[(0,-.03,1.89),(0,-.10,1.86),(0,-.13,1.74)],[.012,.02,.012],HB,8)
for x in(-1,1):box('sash','trim',(x*.0,.0,0),(.01,.01,.01),['chest']) if 0 else None
tube('sash','trim',[(-.17,.05,1.45),(-.03,.155,1.32),(.13,.13,1.14)],[.034,.036,.034],['chest','spine'],8);tube('sash','trim',[(-.17,-.05,1.45),(-.03,-.155,1.32),(.13,-.14,1.14)],[.034,.036,.034],['chest','spine'],8)
H1=['hips']
for x in(-.95,.95):box('p_board','metal',(x,0,1.05),(.09,.09,2.1),H1);box('p_board','dark',(x,0,.03),(.35,.45,.06),H1)
box('p_board','dark',(0,-.03,1.45),(1.95,.06,1.1),H1);box('p_board','metal',(0,0,2.06),(2.1,.30,.07),H1);box('p_board','glow',(0,.10,2.0),(1.5,.04,.03),H1,bev=.004)
rr=random.Random(4)
for i in range(9):box('p_board','bone',(-.72+(i%5)*.36+rr.uniform(-.04,.04),.008,1.68-(i//5)*.46+rr.uniform(-.05,.05)),(.24,.008,.33),H1,(0,rr.uniform(-7,7),0),.002)
box('p_case','metal',(0,0,.22),(.72,.44,.42),H1,bev=.03);box('p_case','dark',(0,0,.23),(.74,.46,.06),H1,bev=.01);box('p_case','trim',(0,.0,.45),(.5,.3,.04),H1)
for x in(-.24,.24):box('p_case','dark',(x,.225,.24),(.06,.03,.16),H1)
box('p_case','glow',(0,.232,.32),(.16,.02,.03),H1,bev=.003)
disc('p_mark','metal',[(0,0),(.10,.0),(.11,.03),(.05,.05),(.0,.05)],H1,n=14);disc('p_mark','glow',[(0,.05),(.045,.06),(.05,.12),(0,.15)],H1,n=12)
# ---- write
blob_=bytearray();parts=[]
def put(a):
    while len(blob_)%4:blob_.append(0)
    o=len(blob_);blob_.extend(a.tobytes());return o
for nm,sl,p,n,uv,i,w,f in PARTS:
    n=n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9);parts.append(dict(k=nm,s=sl,n=len(p),i=int(f.size),p=put(np.stack([p[:,0],p[:,2],-p[:,1]],1).astype('<f4')),nr=put(np.stack([n[:,0],n[:,2],-n[:,1]],1).astype('<f4')),**({} if uv is None else dict(c=put(np.clip(uv*100,0,255).astype('u1')))),b=put(i.astype('u1')),w=put(w.astype('u1')),x=put(f.astype('<u4'))))
head=dict(name='people',bones=[dict(n=k,p=(N.index(B[k][0]) if B[k][0] else -1),h=[B[k][1][0],B[k][1][2],-B[k][1][1]]) for k in N],parts=parts);h=json.dumps(head,separators=(',',':')).encode();h+=b' '*(-len(h)%4);z=gzip.compress(len(h).to_bytes(4,'little')+h+bytes(blob_),7);open(os.path.join(ROOT,'dist','data','people.js'),'w').write('__DATA("people","%s")'%base64.b64encode(z).decode())
print('PEOPLE',len(z)//1000,'KB');T={}
for q in parts:T[q['k']]=T.get(q['k'],0)+q['i']//3
print(T)

"""Hunter, crowd and ship parts. All people share one skeleton so any coat, head and gear can be mixed. Faces +Y here."""
import bpy,bmesh,numpy as np,math,os,json,gzip,base64,random
from mathutils import Vector,noise,Matrix
from mathutils.kdtree import KDTree
ROOT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..');A=np.array;pi=math.pi
B={'hips':(None,(0,0,.98),(0,0,1.10)),'spine':('hips',(0,0,1.10),(0,.0,1.30)),'chest':('spine',(0,0,1.30),(0,-.01,1.50)),'neck':('chest',(0,-.01,1.50),(0,.0,1.60)),'head':('neck',(0,.0,1.60),(0,.02,1.82))}
for s,x in(('L',-1),('R',1)):
    B['arm'+s]=('chest',(x*.185,-.01,1.455),(x*.245,-.02,1.17));B['fore'+s]=('arm'+s,(x*.245,-.02,1.17),(x*.285,.03,.92));B['hand'+s]=('fore'+s,(x*.285,.03,.92),(x*.295,.05,.82))
    B['leg'+s]=('hips',(x*.095,0,.95),(x*.105,.01,.52));B['shin'+s]=('leg'+s,(x*.105,.01,.52),(x*.11,-.02,.09));B['foot'+s]=('shin'+s,(x*.11,-.02,.09),(x*.12,.14,.03));B['coat'+s]=('hips',(x*.16,.02,1.0),(x*.24,.04,.40))
B['coatB']=('hips',(0,-.10,1.0),(0,-.22,.40));N=list(B);PARTS=[];HEADS={'h_human','h_long','h_tusk','h_machine','h_cap','hair','hairb','h_warden','hood','mask','cap','conehat'}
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
def add(name,slot,p,f,bones,uv=None,power=5,smooth=True):
    """slot: coat, under, dark, skin, metal, glow, trim"""
    p=A(p,float);f=A(f,int)
    if name in HEADS:p=(p-A([0,0,1.60]))*1.09+A([0,0,1.575])
    me=bpy.data.meshes.new('t');me.from_pydata(p.tolist(),[],f.tolist());me.update()
    if smooth:n=np.empty(len(p)*3);me.vertices.foreach_get('normal',n);n=n.reshape(-1,3)
    else:
        n=np.repeat(A([q.normal[:] for q in me.polygons]),3,0);p=p[f].reshape(-1,3);f=np.arange(len(p)).reshape(-1,3);uv=None
    if uv is None:
        a=np.abs(n).argmax(1);uv=np.where((a==0)[:,None],p[:,[2,1]],np.where((a==1)[:,None],p[:,[2,0]],p[:,[0,1]]))
    i,w=weights(p,bones,power);PARTS.append((name,slot,p,n,uv,i,w,f))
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
            q=1+fold*(.25+g*1.2)*(math.sin(a*k+seed+g*1.5)+.5*math.sin(a*(k*1.7)+seed*2+g*3))+.03*noise.noise(Vector((math.cos(a)*3,math.sin(a)*3,zz*5+seed)));P[i,j]=(math.cos(a)*rx*q,math.sin(a)*ry*q+oy+cy,zz+hem*g*math.sin(a*3+seed)*.03)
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
# ---- body under the clothes
sh=[((0,0,1.0),(.155,.115,.12)),((0,0,1.18),(.135,.10,.14)),((0,-.005,1.36),(.17,.115,.14)),((0,0,1.47),(.14,.085,.06)),(J('neck'),(0,0,1.6),.062,.056)]
for s in'LR':
    sh+=[(J('leg'+s),J('leg'+s,2),.100,.072),(J('shin'+s),J('shin'+s,2),.074,.055),(J('arm'+s),J('arm'+s,2),.062,.047),(J('fore'+s),J('fore'+s,2),.047,.036)]
wr=lambda p:p+np.stack([np.sin(p[:,2]*60+p[:,1]*20)*.0035*(p[:,2]<.95),np.sin(p[:,2]*47+p[:,0]*30)*.004*(p[:,2]<.95),0*p[:,2]],1)
blob('body','under',sh,['hips','spine','chest','neck']+[k+s for s in'LR' for k in('leg','shin','arm','fore')],.018,5,.34,wr)
for s,x in(('L',-1),('R',1)):
    a=A(J('foot'+s));blob('boots','dark',[(tuple(a+A([0,.0,.30])),tuple(a+A([0,0,.0])),.070,.060),(tuple(a+A([0,-.015,-.045])),(.055,.07,.045)),(tuple(a+A([x*.008,.11,-.052])),(.056,.105,.040)),(tuple(a+A([0,0,.31])),(.082,.08,.03))],['shin'+s,'foot'+s],.012,3,.3)
    h=A(J('hand'+s));blob('hands','dark',[(tuple(h+A([x*.006,.012,-.045])),(.030,.044,.055)),(tuple(h+A([x*.006,.030,-.09])),(.024,.036,.045)),(tuple(h+A([-x*.02,.045,-.045])),tuple(h+A([-x*.022,.062,-.085])),.013,.010),(tuple(h+A([0,0,.05])),tuple(h),.045,.036)],['fore'+s,'hand'+s],.009,3,.45)
    # sleeves
    tube('sleeves','coat',[A(J('arm'+s))+A([-x*.075,0,.012]),A(J('arm'+s))+A([-x*.022,0,.0]),A(J('arm'+s))+A([x*.014,-.004,-.085]),J('arm'+s,2),(A(J('fore'+s))+A(J('fore'+s,2)))/2,A(J('fore'+s,2))+A([0,0,.02])],[.050,.079,.076,.062,.057,.060],['chest','arm'+s,'fore'+s],14,.05,x)
SK=['chest','spine','hips','coatL','coatR','coatB','legL','legR']
top=[(1.505,.095,.082,-.01),(1.485,.150,.105,-.01),(1.445,.195,.122,-.008),(1.37,.205,.134,-.005),(1.25,.192,.138,0),(1.08,.180,.140,0)]
shell('coat_long','coat',top+[(.95,.205,.165,0),(.75,.245,.205,-.01),(.55,.275,.235,-.02),(.36,.300,.260,-.03)],SK,54,.42,.045,9,1,hem=1)
shell('coat_short','coat',top+[(.95,.198,.160,0),(.82,.212,.178,0)],SK[:3]+['legL','legR'],44,.30,.022,8,2)
shell('robe','coat',top+[(.95,.20,.165,0),(.7,.225,.20,0),(.4,.255,.235,0),(.10,.285,.265,-.01)],SK,52,.0,.05,11,3,hem=1)
shell('poncho','coat',[(1.53,.10,.09,0),(1.49,.17,.13,0),(1.42,.25,.17,0),(1.25,.31,.215,0),(1.05,.345,.25,0),(.90,.36,.27,0)],['chest','spine','armL','armR'],52,.0,.05,8,4,power=2,hem=1)
shell('collar','coat',[(1.45,.135,.115,-.005),(1.53,.118,.112,-.012),(1.625,.128,.128,-.02)],['chest','neck'],44,1.0,.02,5,2,thick=.018)
shell('belt','dark',[(1.12,.186,.146,0),(1.115,.192,.152,0),(1.07,.194,.154,0),(1.065,.186,.146,0)],['spine','hips'],40,0,0);box('belt','metal',(0,.152,1.093),(.055,.02,.05),['hips'])
for x,y in((-.17,.07),(.17,.06),(.13,-.12)):box('belt','dark',(x,y,1.04),(.07,.055,.10),['hips'],(0,0,x*200),.015)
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
h=A(J('handR'));box('gun','dark',h+A([0,.05,-.085]),(.030,.045,.10),['handR'],(12,0,0),.008);box('gun','metal',h+A([0,.02,-.17]),(.04,.06,.16),['handR'],bev=.01);tube('gun','metal',[h+A([0,.02,-.2]),h+A([0,.02,-.36])],[.017,.015],['handR'],10);tube('gun','glow',[h+A([0,.02,-.35]),h+A([0,.02,-.365])],[.019,.019],['handR'],10)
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
skull=[E(0,-.005,1.725,.077,.096,.095),E(0,.030,1.665,.058,.068,.070),E(0,.062,1.628,.034,.030,.026),E(0,.098,1.690,.013,.022,.026),E(0,.086,1.715,.010,.016,.030),((0,-.01,1.62),(0,-.008,1.55),.054,.058),E(-.078,-.002,1.690,.010,.022,.030),E(.078,-.002,1.690,.010,.022,.030),E(0,.084,1.655,.024,.014,.008),E(0,.080,1.643,.021,.014,.008),E(0,.078,1.738,.050,.018,.012)]
face=dents([((x*.032,.10,1.712),.019,(0,-.016,0)) for x in(-1,1)]+[((x*.052,.075,1.665),.026,(-x*.006,-.006,0)) for x in(-1,1)]+[((0,.105,1.649),.012,(0,-.006,0))])
blob('h_human','skin',skull,HB,.0062,3,.34,face)
for x in(-.032,.032):disc('h_human','eye',[(0,-.012),(.009,-.008),(.0125,0),(.009,.008),(0,.012)],HB,(x,.0755,1.712),10);disc('h_human','dark',[(.0055,-.001),(.004,.0015),(0,.002)],HB,(x,.0885,1.712),8,(-90,0))
blob('hair','hair',[E(0,-.022,1.752,.084,.094,.082),E(0,-.07,1.69,.066,.045,.075),E(-.05,.03,1.79,.04,.05,.024),E(.03,.04,1.798,.05,.045,.022)],HB,.010,2,.5,lambda p:p+np.stack([.004*np.sin(p[:,1]*260+p[:,2]*90),0*p[:,0],.004*np.sin(p[:,0]*240+p[:,1]*60)],1))
blob('hairb','hair',[E(0,-.040,1.735,.080,.075,.060),E(0,-.07,1.68,.064,.045,.07)],HB,.010,2,.5,lambda p:p+np.stack([.004*np.sin(p[:,1]*260+p[:,2]*90),0*p[:,0],.004*np.sin(p[:,0]*240+p[:,1]*60)],1))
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
# long-skulled people with gill frills
blob('h_long','skin',[E(0,-.02,1.735,.070,.090,.10),E(0,-.065,1.83,.058,.080,.090),E(0,-.12,1.90,.040,.060,.058),E(0,.040,1.660,.050,.062,.062),E(0,.090,1.655,.030,.030,.022),((0,-.01,1.62),(0,-.008,1.55),.046,.056),E(-.040,.052,1.735,.022,.02,.018),E(.040,.052,1.735,.022,.02,.018)],HB,.0072,4,.34,dents([((0,.12,1.668),.012,(0,-.012,0))]))
for x in(-1,1):
    disc('h_long','dark',[(0,-.02),(.016,-.012),(.021,0),(.016,.012),(0,.02)],HB,(x*.044,.062,1.722),12)
    for k in range(3):tube('h_long','skin',[(x*.060,-.02-k*.02,1.70-k*.035),(x*.088,-.055-k*.02,1.70-k*.045),(x*.092,-.11-k*.015,1.70-k*.055)],[.013,.010,.003],HB,8)
# heavy-browed, tusked people
blob('h_tusk','skin',[E(0,-.01,1.725,.096,.105,.095),E(0,.055,1.655,.080,.070,.058),E(0,.045,1.745,.085,.060,.030),((0,-.01,1.62),(0,-.01,1.53),.082,.095),E(0,.108,1.685,.030,.022,.024),E(-.10,-.01,1.715,.015,.035,.045),E(.10,-.01,1.715,.015,.035,.045)],HB,.0075,3,.34,dents([((x*.040,.112,1.717),.018,(0,-.022,0)) for x in(-1,1)]))
for x in(-1,1):tube('h_tusk','bone',[(x*.046,.105,1.638),(x*.062,.140,1.650),(x*.066,.150,1.700)],[.012,.010,.002],HB,8);disc('h_tusk','eye',[(0,-.009),(.009,0),(0,.009)],HB,(x*.040,.092,1.716),8)
# machine people: a drum head with a slatted lamp
disc('h_machine','metal',[(0,-.085),(.060,-.08),(.078,-.06),(.080,.05),(.070,.075),(.0,.085)],HB,(0,.0,1.715),20)
for k in range(5):box('h_machine','dark',(0,.077,1.672+k*.020),(.092,.02,.011),HB,bev=.002)
box('h_machine','glow',(0,.071,1.714),(.080,.012,.085),HB,bev=.001);tube('h_machine','dark',[(0,0,1.52),(0,0,1.64)],[.045,.045],['neck','head'],12,.10)
for x in(-1,1):disc('h_machine','metal',[(0,-.012),(.028,-.012),(.028,.012),(0,.012)],HB,(x*.085,0,1.72),12,(0,90))
tube('h_machine','metal',[(.05,-.04,1.79),(.06,-.05,1.93)],[.005,.003],HB,5)
# mushroom people
blob('h_cap','skin',[E(0,.0,1.66,.062,.066,.085),((0,-.01,1.62),(0,-.008,1.54),.052,.06)],HB,.008,4,.5);disc('h_cap','trim',[(0,.10),(.06,.093),(.125,.062),(.165,.012),(.170,-.012),(.155,-.022),(.10,-.012),(.0,-.004)],HB,(0,-.005,1.745),32)
for x in(-1,1):disc('h_cap','dark',[(0,-.012),(.010,0),(0,.012)],HB,(x*.026,.058,1.690),10)
# Dax's extra: a tall wave of white hair, a brass eyepiece on its own arm, a high split collar
blob('dax','hair',[E(0,-.045,1.755,.082,.082,.070),E(.012,.015,1.815,.070,.066,.040),E(.030,.052,1.845,.046,.036,.030),E(0,-.085,1.69,.060,.040,.075),E(-.070,.005,1.700,.014,.022,.050),E(.070,.005,1.700,.014,.022,.050)],HB,.009,2,.5,lambda p:p+np.stack([.005*np.sin(p[:,1]*190+p[:,2]*70),0*p[:,0],.004*np.sin(p[:,0]*210+p[:,1]*50)],1))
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
    n=n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9);parts.append(dict(k=nm,s=sl,n=len(p),i=f.size,p=put(np.stack([p[:,0],p[:,2],-p[:,1]],1).astype('<f4')),nr=put(np.stack([n[:,0],n[:,2],-n[:,1]],1).astype('<f4')),u=put(uv.astype('<f4')),b=put(i.astype('u1')),w=put(w.astype('u1')),x=put(f.astype('<u4'))))
head=dict(name='people',bones=[dict(n=k,p=(N.index(B[k][0]) if B[k][0] else -1),h=[B[k][1][0],B[k][1][2],-B[k][1][1]]) for k in N],parts=parts);h=json.dumps(head,separators=(',',':')).encode();h+=b' '*(-len(h)%4);z=gzip.compress(len(h).to_bytes(4,'little')+h+bytes(blob_),7);open(os.path.join(ROOT,'dist','data','people.js'),'w').write('__DATA("people","%s")'%base64.b64encode(z).decode())
print('PEOPLE',len(z)//1000,'KB');T={}
for q in parts:T[q['k']]=T.get(q['k'],0)+q['i']//3
print(T)

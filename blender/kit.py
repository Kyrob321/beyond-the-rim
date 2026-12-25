"""Builds a world as arrays, bakes real bounced light into it with Cycles, and writes one compact file per world.
Units are metres, Z is up here (Y up in the game: x, z, -y)."""
import bpy, numpy as np, math, os, json, gzip, base64, random
from mathutils import noise, Vector
ROOT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')
A=np.array
# name: texture, tint, average colour for bounce light, metres per texture repeat, metalness, roughness multiplier
MAT={
 'concrete':('concrete',(1,1,1),6,0,1),'concrete_d':('concrete',(.55,.55,.58),7,0,1),'concrete_w':('concrete',(1.5,1.42,1.3),6,0,1),
 'metal':('metal',(1,1,1),4,.55,1),'metal_d':('metal',(.5,.52,.56),4,.6,.9),'metal_t':('metal',(.5,.85,.85),4,.4,1),'metal_o':('metal',(1.7,.85,.36),4,.35,1),'metal_w':('metal',(2,1.95,1.85),4,.3,1),'hull':('metal',(1.45,1.3,1.05),5,.4,1),
 'rust':('rust',(1,1,1),4,.35,1),'rust_d':('rust',(.5,.5,.55),5,.35,1),'plaster':('plaster',(1,1,1),5,0,1),'plaster_r':('plaster',(1.05,.72,.55),5,0,1),'plaster_w':('plaster',(1.25,1.25,1.22),5,0,1),
 'rock':('rock',(1,1,1),9,0,1),'rock_b':('rock',(.32,.31,.34),9,0,.8),'rock_g':('rock',(.95,1,.88),9,0,1),'rock_s':('rock',(1.9,1.65,1.3),12,0,1),'ice':('snow',(.55,.78,.92),10,.0,.35),
 'sand':('sand',(1,1,1),7,0,1),'sand_b':('sand',(.20,.19,.20),7,0,.8),'snow':('snow',(1,1,1),9,0,1),'wood':('wood',(1,1,1),2.4,0,1),'wood_l':('wood',(1.9,1.75,1.5),2.4,0,1),
 'street':('street',(1,1,1),8,0,1),'street_w':('street',(2.6,2.4,2.1),7,0,1.3),'marble':('marble',(1,1,1),8,0,1),'gold':('metal',(2.6,1.75,.75),5,1,.55),'grass':('grass',(1,1,1),6,0,1),'leaf':('grass',(.55,.8,.5),2,0,.9),'bark':('wood',(.8,.8,.72),5,0,1),
 'cloth_r':('cloth',(.75,.20,.13),3,0,1),'cloth_o':('cloth',(1,.52,.20),3,0,1),'cloth_t':('cloth',(.20,.50,.50),3,0,1),'cloth_w':('cloth',(1.25,1.15,1),3,0,1),'cloth_p':('cloth',(.42,.22,.40),3,0,1),
 'facade':('facade',(1,1,1),48,0,1),'stone_w':('snow',(1.10,.96,.84),7,0,.42),'stone_d':('snow',(.62,.52,.44),6,0,.5),'facade_g':('facade',(3,2.2,1.2),48,0,1)}
AVG={'concrete':(.30,.28,.27),'metal':(.25,.24,.24),'rust':(.26,.12,.06),'plaster':(.62,.53,.41),'rock':(.27,.23,.2),'sand':(.64,.48,.31),'snow':(.76,.82,.89),'wood':(.2,.14,.09),'street':(.1,.1,.1),'marble':(.4,.38,.34),'grass':(.21,.24,.09),'cloth':(.5,.48,.45),'facade':(.09,.09,.09)}
class World:
    def __init__(s,name,size=(200,200),cell=.5,seed=1):
        s.name=name;s.g={};s.lights=[];s.r=random.Random(seed);s.cell=cell;s.nx,s.ny=int(size[0]/cell),int(size[1]/cell);s.ox,s.oy=-size[0]/2,-size[1]/2
        s.floor=np.zeros((s.ny,s.nx));s.top=np.full((s.ny,s.nx),-99.);s.open=np.zeros((s.ny,s.nx),bool);s.pts={};s.floats=[];s.near=16;s.sun=None;s.sky=(0,0,0);s.skyp=1
    # ---- surfaces
    def raw(s,m,p,n,uv,f):
        G=s.g.setdefault(m,[[],[],[],[],0]);G[0].append(p);G[1].append(n);G[2].append(uv);G[3].append(f+G[4]);G[4]+=len(p)
    def grid(s,m,P,uv,flip=False,smooth=True):
        """P: (a,b,3) lattice"""
        a,b=P.shape[:2];du=np.gradient(P,axis=0) if a>1 else 0;dv=np.gradient(P,axis=1);n=np.cross(du,dv);l=np.linalg.norm(n,axis=2,keepdims=True);n=n/np.maximum(l,1e-9)*(-1 if flip else 1)
        i=np.arange(a*b).reshape(a,b);q=np.stack([i[:-1,:-1],i[1:,:-1],i[1:,1:],i[:-1,1:]],-1).reshape(-1,4)
        if flip:q=q[:,::-1]
        s.raw(m,P.reshape(-1,3),n.reshape(-1,3),uv.reshape(-1,2),np.concatenate([q[:,[0,1,2]],q[:,[0,2,3]]]))
    def quad(s,m,o,u,v,step=1.3,uvo=(0,0)):
        o,u,v=A(o,float),A(u,float),A(v,float);lu,lv=np.linalg.norm(u),np.linalg.norm(v)
        if lu<1e-4 or lv<1e-4:return
        a,b=max(1,math.ceil(lu/step)),max(1,math.ceil(lv/step));x,y=np.meshgrid(np.linspace(0,1,a+1),np.linspace(0,1,b+1),indexing='ij');P=o+x[...,None]*u+y[...,None]*v;s.grid(m,P,np.stack([x*lu+uvo[0],y*lv+uvo[1]],-1))
    def obox(s,m,c,size,yaw=0,step=None,skip='',tilt=0,top=None):
        """c = centre of the base"""
        c=A(c,float);w,d,h=size;ca,sa=math.cos(yaw),math.sin(yaw);X=A([ca,sa,0]);Yv=A([-sa*math.cos(tilt),ca*math.cos(tilt),math.sin(tilt)]);Z=np.cross(X,Yv);o=c-X*w/2-Yv*d/2;uo=(s.r.random()*9,s.r.random()*9)
        def st(z):return step or (1.3 if z<s.near else 5)
        def side(o1,u):
            z=0
            for lim in((s.near-c[2]),h):
                hh=min(h,max(lim,0))
                if hh>z+1e-4:s.quad(m,o1+Z*z,u,Z*(hh-z),st(c[2]+z),(uo[0],uo[1]+z));z=hh
        if 'f' not in skip:side(o,X*w)
        if 'r' not in skip:side(o+X*w,Yv*d)
        if 'b' not in skip:side(o+X*w+Yv*d,-X*w)
        if 'l' not in skip:side(o+Yv*d,-Yv*d)
        if 't' not in skip:s.quad(top or m,o+Z*h,X*w,Yv*d,st(c[2]+h),uo)
        if 'u' not in skip and c[2]>.3:s.quad(m,o+Yv*d,X*w,-Yv*d,st(c[2]),uo)
    def box(s,m,x0,y0,z0,x1,y1,z1,**k):s.obox(m,((x0+x1)/2,(y0+y1)/2,z0),(x1-x0,y1-y0,z1-z0),**k)
    def tube(s,m,pts,r,n=8,step=None,cap=True):
        """pts list of points, r number or list"""
        p=A(pts,float);r=np.broadcast_to(A(r,float),(len(p),)).copy()
        if len(p)==2:
            L=np.linalg.norm(p[1]-p[0]);k=max(1,math.ceil(L/(step or (1.6 if min(p[0,2],p[1,2])<s.near else 6))));t=np.linspace(0,1,k+1);p=p[0]+(p[1]-p[0])*t[:,None];r=r[0]+(r[1]-r[0])*t
        T=np.gradient(p,axis=0);T/=np.maximum(np.linalg.norm(T,axis=1,keepdims=True),1e-9);ref=A([0,0,1.]) if abs(T[:,2]).mean()<.85 else A([1.,0,0]);U=np.cross(T,ref);U/=np.maximum(np.linalg.norm(U,axis=1,keepdims=True),1e-9);V=np.cross(T,U)
        a=np.linspace(0,2*math.pi,n+1);P=p[:,None]+r[:,None,None]*(np.cos(a)[None,:,None]*U[:,None]+np.sin(a)[None,:,None]*V[:,None]);L=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]);uv=np.stack(np.broadcast_arrays(a[None]*max(r.max(),.12),L[:,None]),-1)
        s.grid(m,P,uv,flip=True)
        if cap:
            for e,sg in((0,-1),(-1,1)):
                if r[e]>.05:
                    c=p[e];ring=P[e,:-1];f=A([[0,i+1,(i+1)%n+1][::-1 if sg<0 else 1] for i in range(n)]);s.raw(m,np.vstack([c,ring]),np.tile(T[e]*sg,(n+1,1)),np.vstack([[0,0],(ring-c)@np.stack([U[e],V[e]],1)]),f)
    def cable(s,p,q,sag=1.5,r=.035,m='rust_d',n=4):t=np.linspace(0,1,9);p,q=A(p,float),A(q,float);P=p+(q-p)*t[:,None];P[:,2]-=sag*4*t*(1-t);s.tube(m,P,r,n,cap=False)
    def lathe(s,m,c,prof,n=20,yaw=0,sweep=2*math.pi):
        """prof: [(radius,z)...] bottom to top"""
        pr=[];
        for (r0,z0),(r1,z1) in zip(prof[:-1],prof[1:]):
            k=max(1,math.ceil(math.hypot(r1-r0,z1-z0)/1.4));pr+=[(r0+(r1-r0)*i/k,z0+(z1-z0)*i/k) for i in range(k)]
        pr=A(pr+[prof[-1]],float);a=np.linspace(0,sweep,n+1)+yaw;P=np.stack([c[0]+pr[:,:1]*np.cos(a),c[1]+pr[:,:1]*np.sin(a),np.broadcast_to(c[2]+pr[:,1:],(len(pr),n+1))],-1);L=np.concatenate([[0],np.cumsum(np.hypot(*np.diff(pr,axis=0).T))]);s.grid(m,P,np.stack(np.broadcast_arrays(a[None]*pr[:,0].max(),L[:,None]),-1),flip=True)
    def rock(s,m,c,size,seed=0,n=18,rough=.35,cut=None):
        th=np.linspace(.02,math.pi-.02,n+1);ph=np.linspace(0,2*math.pi,2*n+1);T,P=np.meshgrid(th,ph,indexing='ij');d=np.stack([np.sin(T)*np.cos(P),np.sin(T)*np.sin(P),np.cos(T)],-1);q=np.zeros(T.shape)
        for i in range(n+1):
            for j in range(2*n):v=Vector(d[i,j]*1.4)+Vector((seed*7.1,3,seed));q[i,j]=noise.noise(v)+.5*noise.noise(v*2.3)+.25*noise.noise(v*5)
            q[i,2*n]=q[i,0]
        X=d*(1+rough*q[...,None])*A(size)+A(c)
        if cut is not None:X[...,2]=np.maximum(X[...,2],cut)
        s.grid(m,X,np.stack([P*max(size[:2])*.8,-T*size[2]],-1),flip=False)
    def sheet(s,m,a,b,c,d,sag=.35,n=6,wav=.08):
        """cloth stretched between four corners, both sides"""
        a,b,c,d=(A(x,float) for x in(a,b,c,d));t=np.linspace(0,1,n+1);u,v=np.meshgrid(t,t,indexing='ij');P=(a*((1-u)*(1-v))[...,None]+b*(u*(1-v))[...,None]+c*(u*v)[...,None]+d*((1-u)*v)[...,None]);P[...,2]-=sag*16*u*(1-u)*v*(1-v)*.6+sag*.5*4*u*(1-u);P[...,2]+=wav*np.sin(u*17+s.r.random()*6);uv=np.stack([u*np.linalg.norm(b-a),v*np.linalg.norm(d-a)],-1);s.grid(m,P,uv);s.grid(m,P-A([0,0,.03]),uv,flip=True)
    def terrain(s,m,x0,y0,x1,y1,fn,step=2,uv=1):
        x=np.linspace(x0,x1,max(2,int((x1-x0)/step)+1));y=np.linspace(y0,y1,max(2,int((y1-y0)/step)+1));Xg,Yg=np.meshgrid(x,y,indexing='ij');Z=np.vectorize(fn)(Xg,Yg).astype(float);s.grid(m,np.stack([Xg,Yg,Z],-1),np.stack([Xg,Yg],-1))
    # ---- lights, signs
    def light(s,p,col,power,size=.35,halo=1.,bake=True):s.lights.append(dict(p=tuple(map(float,p)),c=tuple(col),w=float(power)*getattr(s,'day',1),s=size,h=halo,b=bake))
    def glow(s,m,*a,**k):pass
    def sign(s,p,face,w,h,k,col,power=60,off=.12,tall=False):
        """face: outward angle. k: which sign"""
        n=A([math.cos(face),math.sin(face),0]);u=A([-n[1],n[0],0]);o=A(p,float)+n*off-u*w/2;name='sign_%d_%d_%d'%tuple(int(min(1,c)*255) for c in col)
        s.quad('metal_d',A(p)+n*(off-.05)-u*(w/2+.12)-A([0,0,.12]),u*(w+.24),A([0,0,h+.24]),9)
        if tall:cx,cy,cw,ch=(k%8)/8,0,1/8,.5
        else:cx,cy,cw,ch=(k%4)/4,.5+((k//4)%2)*.25,.25,.25
        P=np.stack([o,o+u*w,o+u*w+A([0,0,h]),o+A([0,0,h])]);s.raw(name,P,np.tile(n,(4,1)),A([[cx,cy],[cx+cw,cy],[cx+cw,cy+ch],[cx,cy+ch]])*100,A([[0,1,2],[0,2,3]]))
        s.light(A(p)+n*(off+.55)+A([0,0,h/2]),col,power,max(w,h)*.3,.55)
    def bar(s,p,q,col,power=25,r=.05):s.tube('lit_%d_%d_%d'%tuple(int(min(1,c)*255) for c in col),[p,q],r,5,step=99);m=(A(p,float)+A(q,float))/2;s.light(m,col,power,.4,.5)
    def lamp(s,p,col,power,r=.16):
        s.rockball('lit_%d_%d_%d'%tuple(int(min(1,c)*255) for c in col),p,r);s.light(p,col,power,r*1.5,1)
    def rockball(s,m,c,r):s.lathe(m,(c[0],c[1],c[2]),[(r*math.sin(t),-r*math.cos(t)) for t in np.linspace(.05,math.pi-.05,6)],8)
    # ---- where you can walk
    def ij(s,x,y):return int((x-s.ox)/s.cell),int((y-s.oy)/s.cell)
    def walk(s,x0,y0,x1,y1,z=0,z1=None,axis='y'):
        i0,j0=s.ij(x0,y0);i1,j1=s.ij(x1,y1);i0,j0=max(i0,0),max(j0,0);s.open[j0:j1,i0:i1]=True
        if z1 is None:s.floor[j0:j1,i0:i1]=z
        else:
            t=np.linspace(0,1,(j1-j0) if axis=='y' else (i1-i0));s.floor[j0:j1,i0:i1]=z+(z1-z)*(t[:,None] if axis=='y' else t[None])
    def walkfn(s,fn):
        """fn(x,y) -> height or None"""
        for j in range(s.ny):
            for i in range(s.nx):
                h=fn(s.ox+(i+.5)*s.cell,s.oy+(j+.5)*s.cell)
                if h is not None:s.open[j,i]=True;s.floor[j,i]=h
    def solid(s,x0,y0,x1,y1,h=3,pad=.12):
        i0,j0=s.ij(x0-pad,y0-pad);i1,j1=s.ij(x1+pad,y1+pad);q=(slice(max(j0,0),max(j1+1,0)),slice(max(i0,0),max(i1+1,0)));s.top[q]=np.maximum(s.top[q],h);s.open[q]=False
    def round(s,x,y,r,h=3):
        for j in range(max(0,s.ij(x,y-r)[1]),min(s.ny,s.ij(x,y+r)[1]+1)):
            for i in range(max(0,s.ij(x-r,y)[0]),min(s.nx,s.ij(x+r,y)[0]+1)):
                if math.hypot(s.ox+(i+.5)*s.cell-x,s.oy+(j+.5)*s.cell-y)<r+.15:s.open[j,i]=False;s.top[j,i]=max(s.top[j,i],h)
    def mark(s,k,x,y,face=0,**e):s.pts.setdefault(k,[]).append(dict(x=x,y=y,z=float(s.floor[s.ij(x,y)[::-1]]),a=face,**e))
    # ---- props shared by many worlds
    def crate(s,x,y,z=0,k=1,yaw=0,m=None):
        m=m or s.r.choice(['metal_o','metal_t','metal','wood','rust']);s.obox(m,(x,y,z),(k,k,k*.9),yaw,step=.7);s.obox('metal_d',(x,y,z+k*.36),(k*1.04,k*1.04,k*.1),yaw,step=.7)
        if z<.5:s.round(x,y,k*.62,z+k)
    def barrel(s,x,y,z=0,m=None):s.lathe(m or s.r.choice(['rust','metal_o','metal_t','metal']),(x,y,z),[(.3,0),(.33,.06),(.31,.3),(.335,.33),(.31,.6),(.335,.63),(.3,.92),(.02,.93)],12);s.round(x,y,.35,z+1)
    def stall(s,x,y,yaw,cloth,z=0,w=3.4,d=2,col=(1,.6,.25),frame='metal_d',goods=True):
        ca,sa=math.cos(yaw),math.sin(yaw);L=lambda a,b,c:(x+a*ca-b*sa,y+a*sa+b*ca,z+c)
        for a in(-w/2,w/2):
            for b in(-d/2,d/2):s.tube(frame,[L(a,b,0),L(a,b,2.5 if b<0 else 2.9)],.045,6)
        s.sheet(cloth,L(-w/2-.3,-d/2-.7,2.4),L(w/2+.3,-d/2-.7,2.35),L(w/2+.3,d/2+.2,2.95),L(-w/2-.3,d/2+.2,2.95),.22);s.obox('wood',L(0,-d/2+.35,0),(w-.2,.7,.95),yaw,step=.7)
        if goods:
            for k in range(9):
                a=s.r.uniform(-w/2+.3,w/2-.3);p=L(a,-d/2+.35+s.r.uniform(-.2,.2),.95);q=s.r.random()
                if q<.4:s.lathe(s.r.choice(['gold','rust','metal_t','cloth_o','cloth_r']),p,[(.09,0),(.15,.1),(.13,.22),(.05,.3),(.06,.34)],8)
                elif q<.75:s.obox(s.r.choice(['wood_l','metal_o','cloth_t','rust']),p,(s.r.uniform(.15,.4),.25,s.r.uniform(.1,.3)),yaw+s.r.uniform(-.4,.4),step=1)
                else:s.rockball(s.r.choice(['cloth_o','cloth_r','grass']),A(p)+A([0,0,.1]),.1)
        s.lamp(L(s.r.uniform(-w/3,w/3),-d/2+.1,2.12),col,34,.09);R=math.hypot(w,d)/2
        for k in np.linspace(-w/2,w/2,7):q=L(k,-d/2+.35,0);s.round(q[0],q[1],.45,z+2.4)
        q=L(0,-d/2-1.1,0);s.pts.setdefault('stall',[]).append(dict(x=q[0],y=q[1],z=z,a=yaw+math.pi/2));q=L(0,d/2-.4,0);s.pts.setdefault('vendor',[]).append(dict(x=q[0],y=q[1],z=z,a=yaw-math.pi/2))
    def ship(s,x,y,z=0,yaw=0,skid=True):
        """the Long Lantern: a blunt beacon tender with a glass lamp house on top and two drum engines on outriggers"""
        s.pts['ship']=[dict(x=x,y=y,z=z,a=yaw)];ca,sa=math.cos(yaw),math.sin(yaw);L=lambda a,b,c:(x+a*ca-b*sa,y+a*sa+b*ca,z+c)
        s.tube('hull',[L(a,0,2.5) for a in(-5.6,-5.2,-4.3,-3,-1.6,0,1.6,3,4.2,5,5.5)],[.9,1.35,1.68,1.85,1.93,1.95,1.93,1.86,1.62,1.2,.7],18)
        for a in(-4.2,-2.2,-.2,1.8,3.8):s.tube('metal_d',[L(a-.11,0,2.5),L(a+.11,0,2.5)],{-4.2:1.78,3.8:1.83}.get(a,2.02),18,step=9)
        s.obox('metal',L(-.8,0,.62),(6.6,1.9,.5),yaw,step=1);s.obox('metal_o',L(-1.2,0,4.25),(4.2,1.1,.55),yaw,step=1)
        for b in(-1,1):s.obox('metal_t',L(.6,b*1.72,2.0),(3.4,.5,1.1),yaw,step=1);s.tube('metal_d',[L(-2.8,b*1.2,2.6),L(-2.8,b*3.1,2.9)],.3,8);s.tube('rust_d',[L(-1.3,b*1.3,2.2),L(-1.6,b*3,2.7)],.12,6);s.tube('hull',[L(a,b*3.4,2.9) for a in(-5,-4.7,-3.8,-2.6,-1.3,-.7,-.4)],[.62,.8,.92,.95,.88,.6,.2],14);s.tube('metal_d',[L(-3.2,b*3.4,2.9),L(-2.9,b*3.4,2.9)],1.0,14,step=9);s.tube('lit_20_42_54',[L(-5.03,b*3.4,2.9),L(-5.06,b*3.4,2.9)],.45,12,step=9);s.obox('metal_o',L(-3,b*4.42,2.2),(2.4,.12,1.4),yaw,step=1)
        s.lathe('metal_d',L(2.5,0,4.2),[(1.25,0),(1.3,.25),(1.12,.3)],16);s.lathe('lit_190_130_66',L(2.5,0,4.5),[(1.0,0),(1.0,.8)],16);s.lathe('hull',L(2.5,0,5.3),[(1.22,0),(1.26,.12),(.75,.5),(.2,.72),(.16,1.0),(.01,1.02)],16)
        for t in np.linspace(0,2*math.pi,9)[:-1]:s.tube('metal_d',[L(2.5+1.06*math.cos(t),1.06*math.sin(t),4.45),L(2.5+1.06*math.cos(t),1.06*math.sin(t),5.35)],.055,5)
        s.tube('metal',[L(5.3,0,2.4),L(5.75,0,2.4)],[.62,.5],12);s.tube('lit_170_140_105',[L(5.76,0,2.4),L(5.78,0,2.4)],.36,12,step=9);s.tube('metal_d',[L(-3.6,.4,4.6),L(-3.9,.4,6.9)],[.05,.02],5);s.tube('metal_d',[L(-3.9,-.35,4.6),L(-4,-.35,6.1)],[.05,.02],5)
        s.light(L(2.5,0,5),(1,.72,.40),70,.6,.6)
        if skid:
            for a in(-3.6,3):
                for b in(-1,1):s.tube('metal_d',[L(a,b*1.1,1.2),L(a+.2,b*1.9,.12)],.13,7);s.obox('metal_d',L(a+.2,b*1.95,0),(1.5,.5,.14),yaw,step=1)
            s.obox('metal',L(-.2,-2.3,.15),(1.7,2.3,.1),yaw,step=.8,tilt=.62);s.bar(L(-1.2,-1.98,2.9),L(.8,-1.98,2.9),(1,.72,.40),30,.04);s.light(L(4,0,.7),(1,.8,.6),18,.3,0)
            for a in np.arange(-5,5.6,1):
                for b in(-1,0,1):q=L(a,b*1.5,0);s.round(q[0],q[1],.95,4.6)
    def lite(s,d,c,p,ang=.02,glare=1.,sky=(.1,.15,.25),skyp=1):
        d=A(d,float);d/=np.linalg.norm(d);s.sun=(tuple(d),c,p,ang);s.sky=sky;s.skyp=skyp;lit=p/math.pi*d[2]*max(c)+max(sky)*skyp*.6;return dict(d=[float(d[0]),float(d[2]),float(-d[1])],c=[q*glare for q in c],i=p/glare,lit=lit,shade=lit*.35)
    # ---- bake and write
    def finish(s,samples=128,preview=None,meta=None,clamp=12):
        bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.render.engine='CYCLES';cy=sc.cycles
        try:
            pr=bpy.context.preferences.addons['cycles'].preferences;pr.compute_device_type='METAL';pr.get_devices();[setattr(d,'use',True) for d in pr.devices];cy.device='GPU'
        except Exception as e:print('CPU bake',e)
        cy.samples=samples;cy.max_bounces=5;cy.diffuse_bounces=4;cy.sample_clamp_indirect=8;cy.use_denoising=False
        W=bpy.data.worlds.new('w');sc.world=W;W.use_nodes=True;b=next(n for n in W.node_tree.nodes if n.type=='BACKGROUND');b.inputs[0].default_value=(*s.sky,1);b.inputs[1].default_value=s.skyp
        if s.sun:
            d,c,p,ang=s.sun;L=bpy.data.lights.new('sun','SUN');L.energy=p;L.color=c;L.angle=ang;o=bpy.data.objects.new('sun',L);o.rotation_euler=Vector(d).to_track_quat('Z','Y').to_euler();sc.collection.objects.link(o)
        for l in s.lights:
            if not l['b']:continue
            L=bpy.data.lights.new('l','POINT');L.energy=l['w'];L.color=l['c'];L.shadow_soft_size=l['s'];o=bpy.data.objects.new('l',L);o.location=l['p'];sc.collection.objects.link(o)
        solid=[m for m in s.g if not m.startswith(('sign','lit','water'))];P=[];F=[];MI=[];off=0;rng={}
        for k,m in enumerate(solid):
            G=s.g[m];p=np.concatenate(G[0]);f=np.concatenate(G[3]);P.append(p);F.append(f+off);MI.append(np.full(len(f),k));rng[m]=(off,off+len(p));off+=len(p)
        P=np.concatenate(P);F=np.concatenate(F);MI=np.concatenate(MI);me=bpy.data.meshes.new('w');me.vertices.add(len(P));me.vertices.foreach_set('co',P.astype('f').ravel());me.loops.add(len(F)*3);me.loops.foreach_set('vertex_index',F.astype('i').ravel());me.polygons.add(len(F));me.polygons.foreach_set('loop_start',np.arange(0,len(F)*3,3,dtype='i'))
        for m in solid:
            t=MAT[m];M=bpy.data.materials.new(m);M.use_nodes=True;nt=M.node_tree;nt.nodes.clear();d=nt.nodes.new('ShaderNodeBsdfDiffuse');d.inputs[0].default_value=(*[min(.85,(a*b)**2.0) for a,b in zip(AVG.get(t[0],(.25,.23,.22)),t[1])],1);o=nt.nodes.new('ShaderNodeOutputMaterial');nt.links.new(d.outputs[0],o.inputs[0]);me.materials.append(M)
        me.polygons.foreach_set('material_index',MI.astype('i'));me.update(calc_edges=True);me.validate();me.shade_smooth()
        at=me.color_attributes.new('L','FLOAT_COLOR','POINT');me.color_attributes.active_color=at;ob=bpy.data.objects.new('w',me);sc.collection.objects.link(ob);bpy.context.view_layer.objects.active=ob;ob.select_set(True)
        sc.render.bake.target='VERTEX_COLORS';sc.render.bake.use_clear=True;print('BAKING',s.name,len(P),'verts',len(F),'tris',len(s.lights),'lights',flush=True)
        bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'},margin=0);col=np.empty(len(P)*4,'f');me.color_attributes['L'].data.foreach_get('color',col);col=np.clip(np.nan_to_num(col.reshape(-1,4)[:,:3]),0,clamp)
        # one light smoothing pass along mesh edges removes speckle
        E=np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]);E=np.concatenate([E,E[:,::-1]])
        for _ in range(2):
            acc=np.zeros_like(col);cnt=np.zeros(len(col));np.add.at(acc,E[:,0],col[E[:,1]]);np.add.at(cnt,E[:,0],1);col=np.where(cnt[:,None]>0,col*.5+acc/np.maximum(cnt,1)[:,None]*.5,col)
        print('LIGHT mean',col.mean().round(3),'p95',np.percentile(col,95).round(3))
        # ---- pack
        groups=[];blob=bytearray();SC=.015
        def put(a):
            while len(blob)%4:blob.append(0)
            o=len(blob);blob.extend(a.tobytes());return o
        for m,G in s.g.items():
            p=np.concatenate(G[0]);n=np.concatenate(G[1]);uv=np.concatenate(G[2]);f=np.concatenate(G[3]);n=n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9)
            q=np.zeros((len(p),4),'<i2');q[:,:3]=np.clip(np.round(np.stack([p[:,0],p[:,2],-p[:,1]],1)/SC),-32767,32767);nn=np.zeros((len(p),4),'i1');nn[:,:3]=np.round(np.stack([n[:,0],n[:,2],-n[:,1]],1)*127)
            uv=uv-(np.floor(uv.min(0)/48)*48 if m in MAT else 0);l=np.zeros((len(p),4),'u1')
            if m in rng:c=col[rng[m][0]:rng[m][1]];M=np.clip(np.ceil(np.maximum(c.max(1),.004)/clamp*255),1,255);l[:,3]=M;l[:,:3]=np.clip(np.round(np.sqrt(c/(M[:,None]/255*clamp))*255),0,255)
            groups.append(dict(m=m,n=len(p),i=f.size,p=put(q),nr=put(nn),u=put(np.clip(np.round(uv*100),-32767,32767).astype('<i2')),l=put(l),x=put(f.astype('<u4'))))
        top=np.where(s.open,-99,np.where(s.top<-50,30,s.top));fl=np.where(s.open,s.floor,s.floor)
        # how bright the ground is in each cell, for lighting people
        gl=np.zeros((s.ny,s.nx,3));gc=np.zeros((s.ny,s.nx));ii=((P[:,0]-s.ox)/s.cell).astype(int);jj=((P[:,1]-s.oy)/s.cell).astype(int);ok=(ii>=0)&(ii<s.nx)&(jj>=0)&(jj<s.ny);iv,jv=ii[ok],jj[ok];near=np.abs(P[ok,2]-s.floor[jv,iv])<2.2;np.add.at(gl,(jv[near],iv[near]),col[ok][near]);np.add.at(gc,(jv[near],iv[near]),1)
        for _ in range(7):
            for ax in(0,1):gl=gl+np.roll(gl,1,ax)+np.roll(gl,-1,ax);gc=gc+np.roll(gc,1,ax)+np.roll(gc,-1,ax)
        gl=gl/np.maximum(gc,1e-6)[...,None];gl8=np.clip(np.sqrt(gl/clamp)*255,0,255).astype('u1')
        head=dict(name=s.name,sc=SC,clamp=clamp,groups=groups,mats={m:dict(t=MAT[m][0],c=MAT[m][1],s=MAT[m][2],m=MAT[m][3],r=MAT[m][4]) for m in s.g if m in MAT},grid=dict(nx=s.nx,ny=s.ny,cell=s.cell,ox=s.ox,oy=s.oy,floor=put(np.round(fl*100).astype('<i2')),top=put(np.round(top*100).astype('<i2')),light=put(gl8)),
            lights=[dict(p=[round(l['p'][0],2),round(l['p'][2],2),round(-l['p'][1],2)],c=[round(x,3) for x in l['c']],w=round(l['w'],1),h=l['h']) for l in s.lights],pts=s.pts,floats=s.floats,**(meta or {}))
        h=json.dumps(head,separators=(',',':')).encode();h+=b' '*(-len(h)%4);raw=len(h).to_bytes(4,'little')+h+bytes(blob);z=gzip.compress(raw,7);open(os.path.join(ROOT,'dist','data',s.name+'.js'),'w').write('__DATA("%s","%s")'%(s.name,base64.b64encode(z).decode()));open(os.path.join(ROOT,'assets',s.name+'.grid.json'),'w').write(json.dumps(dict(nx=s.nx,ny=s.ny,cell=s.cell,ox=s.ox,oy=s.oy,open=''.join('1' if x else '0' for x in s.open.ravel()),pts=s.pts)))
        print('WROTE',s.name,round(len(z)/1e6,2),'MB, walkable cells',int(s.open.sum()),flush=True)

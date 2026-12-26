"""Sculpting kit: shapes are distance fields, melted and carved with numpy, meshed at about a millimetre, thinned out, then given
exact normals and soft contact shade from the field itself. A field takes points (n,3) and returns distance (n)."""
import bpy,numpy as np,openvdb
A=np.array;V=lambda *a:np.array(a,'f4')
smooth=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def ell(p,c,r,rx=0,rz=0,ry=0):
    q=p-A(c,'f4')
    if rx:s,k=np.sin(rx),np.cos(rx);q=np.stack([q[:,0],q[:,1]*k+q[:,2]*s,q[:,2]*k-q[:,1]*s],1)
    if rz:s,k=np.sin(rz),np.cos(rz);q=np.stack([q[:,0]*k+q[:,1]*s,q[:,1]*k-q[:,0]*s,q[:,2]],1)
    if ry:s,k=np.sin(ry),np.cos(ry);q=np.stack([q[:,0]*k+q[:,2]*s,q[:,1],q[:,2]*k-q[:,0]*s],1)
    r=A(r,'f4');k0=np.sqrt(((q/r)**2).sum(1));k1=np.sqrt(((q/(r*r))**2).sum(1));return k0*(k0-1)/np.maximum(k1,1e-6)
def cap(p,a,b,ra,rb=None):
    rb=ra if rb is None else rb;a=A(a,'f4');d=A(b,'f4')-a;t=np.clip((p-a)@d/(d@d),0,1);return np.sqrt(((p-a-t[:,None]*d)**2).sum(1))-(ra+(rb-ra)*t)
def path(p,pts,rad):
    r=[rad]*len(pts) if np.isscalar(rad) else rad;d=None
    for i in range(len(pts)-1):e=cap(p,pts[i],pts[i+1],r[i],r[i+1]);d=e if d is None else np.minimum(d,e)
    return d
def box(p,c,h,r=.003):
    q=np.abs(p-A(c,'f4'))-(A(h,'f4')-r);return np.sqrt((np.maximum(q,0)**2).sum(1))+np.minimum(q.max(1),0)-r
def smin(a,b,k):h=np.maximum(k-np.abs(a-b),0)/k;return np.minimum(a,b)-h*h*k*.25
def smax(a,b,k):return -smin(-a,-b,k)
cut=lambda a,b,k:smax(a,-b,k)
_r=np.random.RandomState(7).rand(64,64,64).astype('f4')
def noise(x,y,z=0):
    """smooth value noise, about -1..1"""
    z=np.zeros_like(x)+z;f=[np.floor(v).astype('i8') for v in(x,y,z)];t=[(lambda u:u*u*(3-2*u))(v-g) for v,g in zip((x,y,z),f)];o=0
    for i in(0,1):
        for j in(0,1):
            for k in(0,1):o=o+_r[(f[0]+i)&63,(f[1]+j)&63,(f[2]+k)&63]*(t[0] if i else 1-t[0])*(t[1] if j else 1-t[1])*(t[2] if k else 1-t[2])
    return o*2-1
def grad(F,p,e):
    g=np.zeros_like(p)
    for k in range(3):q=p.copy();q[:,k]+=e;a=F(q);q[:,k]-=2*e;g[:,k]=(a-F(q))/(2*e)
    return g
def mesh(F,lo,hi,vox,tris):
    """returns points, triangles, normals, shade(0..1)"""
    lo=A(lo,'f4');n=np.ceil((A(hi)-lo)/vox/4).astype(int)*4+1;c=[lo[k]+np.arange(0,n[k],4)*vox for k in range(3)];C=np.stack(np.meshgrid(*c,indexing='ij'),-1).reshape(-1,3).astype('f4');d=F(C).reshape([len(q) for q in c]);G=np.repeat(np.repeat(np.repeat(d[:-1,:-1,:-1],4,0),4,1),4,2);G=np.where(G<0,-vox*3,vox*3).astype('f4')
    k=np.argwhere(np.abs(d[:-1,:-1,:-1])<vox*9);o=np.stack(np.meshgrid(*[np.arange(4)]*3,indexing='ij'),-1).reshape(-1,3);I=(k[:,None]*4+o[None]).reshape(-1,3)
    for s in range(0,len(I),800000):i=I[s:s+800000];G[i[:,0],i[:,1],i[:,2]]=np.clip(F((lo+i*vox).astype('f4')),-vox*3,vox*3)
    g=openvdb.FloatGrid(vox*3);g.copyFromArray(G);p,t,q=g.convertToPolygons(0.0,0.0);p=lo+p*vox;q=q.astype('i8');f=np.concatenate([q[:,[0,1,2]],q[:,[0,2,3]],t.astype('i8')]) if len(t) else np.concatenate([q[:,[0,1,2]],q[:,[0,2,3]]])
    for x in list(bpy.data.objects):bpy.data.objects.remove(x)
    me=bpy.data.meshes.new('s');me.from_pydata(p.tolist(),[],f.tolist());ob=bpy.data.objects.new('s',me);bpy.context.scene.collection.objects.link(ob);m=ob.modifiers.new('d','DECIMATE');m.ratio=min(1,tris/len(f));e=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh();e.calc_loop_triangles();p=np.empty(len(e.vertices)*3,'f4');e.vertices.foreach_get('co',p);p=p.reshape(-1,3);f=np.empty(len(e.loop_triangles)*3,'i4');e.loop_triangles.foreach_get('vertices',f);f=f.reshape(-1,3)
    for _ in range(3):
        g=grad(F,p,vox*.5);l=np.maximum((g*g).sum(1),.05);s=(F(p)/l)[:,None]*g;m=np.linalg.norm(s,axis=1,keepdims=True);p=p-s*np.minimum(1,vox*.6/np.maximum(m,1e-9))
    g=grad(F,p,vox*.7);n=g/np.maximum(np.linalg.norm(g,axis=1,keepdims=True),1e-6);fn=np.cross(p[f[:,1]]-p[f[:,0]],p[f[:,2]]-p[f[:,0]])
    if (fn*n[f].mean(1)).sum()<0:f=f[:,::-1]
    o=0
    for h,w in((.004,.30),(.010,.30),(.022,.25),(.045,.15)):o=o+w*np.clip((h-F(p+n*h))/h,0,1)
    return p,f,n,1-o

"""Heads, hair, clothes and hands, sculpted as fields (see sculpt.py). Run by people.py, which owns the skeleton and the file format."""
from sculpt import *
import math
EX,EY,EZ,ER=.0315,.0665,1.712,.0122;S2=(-1,1)
HP=dict(jaw=1,face=1,nose=1,nlen=0,brow=1,lip=1,chin=1,cheek=1,old=0,fat=0,open=1,slant=0,ear=1,neck=1,hol=0)
def skull(P):
    P={**HP,**P}
    def F(q):
        p=q.copy();z=p[:,2];p[:,0]/=1+(P['jaw']-1)*smooth(1.70,1.63,z)*smooth(1.555,1.60,z)+(P['face']-1)*smooth(1.76,1.70,z);x=np.abs(p[:,0]);m=np.stack([x,p[:,1],z],1);fat=P['fat']
        d=ell(p,(0,-.012,1.737),(.0745,.093,.088));d=smin(d,ell(p,(0,.028,1.756),(.060,.053,.047)),.03);d=smin(d,ell(p,(0,.026,1.672),(.0565,.054,.066)),.03)
        d=smin(d,ell(m,(.0445,.0505,1.688),(.019*P['cheek'],.021,.0135)),.022);d=smin(d,cap(m,(.050,-.006,1.650),(.020,.066,1.6145),.0145+fat*.006,.0125+fat*.004),.026);d=smin(d,ell(p,(0,.074,1.6135),(.0185*P['chin'],.0155,.0135)),.018)
        d=smin(d,ell(m,(.0350,.0430,1.6590),(.0245-.004*P['hol'],.0290,.0300)),.022)
        if fat:d=smin(d,ell(m,(.040,.045,1.648),(.024,.026,.026)),.02);d=smin(d,ell(p,(0,.045,1.603),(.042,.036,.018)),.02)
        d=smin(d,cap(m,(.010,.0800,1.7275),(.046,.0640,1.7285),.0078*P['brow'],.0060),.014)
        d=smin(d,cap(p,(0,.0795,1.722),(0,.1010,1.688-P['nlen']),.0056,.0070*P['nose']),.013);d=smin(d,ell(p,(0,.1030,1.6835-P['nlen']),(.0088*P['nose'],.0088,.0076)),.008);d=smin(d,ell(m,(.0112*P['nose'],.0915,1.6810-P['nlen']),(.0058*P['nose'],.0088,.0066)),.006)
        d=smin(d,ell(p,(0,.0665,1.6535),(.028,.0235,.021)),.018)
        L=P['lip'];d=smin(d,ell(m,(.0065,.0868,1.6570),(.0145,.0062,.0040*L),ry=.12),.004);d=smin(d,ell(p,(0,.0862,1.6478),(.0155,.0068,.0050*L)),.004)
        d=cut(d,path(m,[(0,.0945,1.6528),(.010,.0920,1.6530),(.0235,.0800,1.6518)],[.0011,.0011,.0014]),.0028);d=cut(d,cap(p,(0,.0945,1.6690),(0,.0935,1.6615),.0016,.0022),.004);d=cut(d,ell(p,(0,.0850,1.6370),(.016,.006,.0045)),.008)
        d=cut(d,ell(m,(.0062*P['nose'],.0955,1.6735-P['nlen']),(.0034,.0052,.0030)),.002)
        c=.0014+P['old']*.0018;d=cut(d,path(m,[(.0165,.0880,1.6830),(.0270,.0790,1.6640),(.0300,.0730,1.6480)],c),.010);d=cut(d,ell(m,(.0680,.0400,1.6560),(.012,.022,.020)),.003+.014*P['hol'])
        # sockets, then lids stretched over the eyeball, then the opening between them
        d=cut(d,ell(m,(EX+.001,.0860,1.7115),(.0170,.0170,.0108)),.013);e=np.sqrt((x-EX)**2+(p[:,1]-EY)**2+(z-EZ)**2);d=smin(d,e-(ER+.0021),.0055)
        if P['old']:d=cut(d,path(m,[(.018,.0790,1.7010),(.030,.0790,1.6965),(.043,.0700,1.7000)],.0012),.007)
        u=np.clip((x-EX)/.0148,-1.2,1.2);zu=EZ-.0002+P['slant']*(x-EX)+(.0050*P['open'])*(1-np.abs(u)**2.4);zl=EZ-.0004+P['slant']*(x-EX)-.0040*(1-np.abs(u)**2.2);a=np.maximum(np.maximum(z-zu,zl-z),EY+.002-p[:,1]);d=cut(d,a,.0010)
        d=cut(d,path(m,[(.0185,.0765,1.7160),(.0310,.0800,1.7212),(.0440,.0700,1.7170)],.0006),.0022)
        # ears
        E=ell(m,(.0775,-.010,1.7010),(.0062,.0180*P['ear'],.0290*P['ear']),rz=-.35,rx=-.12);E=cut(E,ell(m,(.0835,-.006,1.7030),(.0060,.0105,.0175),rz=-.35),.004);E=smin(E,cap(m,(.0765,.004,1.6920),(.0760,.004,1.7020),.0035),.004);d=smin(d,E,.006)
        N=P['neck'];n=cap(p,(0,-.020,1.640),(0,-.014,1.500),.0475*N,.0560*N);n=smin(n,cap(m,(.044,-.022,1.650),(.012,.028,1.515),.0105*N,.0085),.018);n=smin(n,ell(p,(0,.030,1.5720),(.010,.013,.013)),.018);d=smin(d,n,.022)
        if P['old']:
            o=P['old'];y=p[:,1];d=d+o*.0009*np.sin((z-1.745)*560+3*np.sin(x*50))*smooth(1.738,1.748,z)*smooth(1.782,1.768,z)*smooth(.05,.07,y)+o*.0007*np.sin((z-EZ+.6*(x-.045))*900)*np.exp(-(((x-.054)/.008)**2+((z-1.708)/.012)**2))
        return d+.00035*noise(q[:,0]*170,q[:,1]*170,z*170)
    F.P=P;return F
def skintint(P):
    P={**HP,**P}
    def T(p,n):
        x,y,z=np.abs(p[:,0]),p[:,1],p[:,2];c=np.ones((len(p),3));mix=lambda m,k:c.__imul__(1+(A(k)-1)*m[:,None])
        mix(np.exp(-(((x-.040)/.017)**2+((z-1.676)/.014)**2))*(y>.03),(1.12,.90,.86));mix(np.exp(-((x/.012)**2+((z-1.684)/.012)**2))*(y>.085),(1.16,.90,.86))
        u=np.clip(x/.0235,0,1);mix(smooth(1.0,.82,x/.0235)*smooth(.0052,.0036,np.abs(z-1.6523)+.004*u*u)*(y>.075),(1.02,.62,.60))
        mix(np.exp(-(((x-EX)/.019)**2+((z-1.709)/.011)**2))*(y>.05),(.74,.66,.68));r=np.sqrt((x-EX)**2+(y-EY)**2+(z-EZ)**2);mix(smooth(ER+.0020,ER+.0006,r)*(y>EY),(.35,.26,.24))
        if P.get('stub'):mix(smooth(1.672,1.655,z-.35*np.maximum(0,x-.035))*smooth(1.555,1.60,z)*(y>-.015)*(1-smooth(.0060,.0040,np.abs(z-1.6523))*(x<.022)),(1-.42*P['stub'],1-.34*P['stub'],1-.28*P['stub']))
        c*=(1+.10*noise(p[:,0]*60,y*60,z*60)+.07*noise(p[:,0]*220,y*220,z*220))[:,None]
        if P['old']:mix(smooth(.35,.75,noise(p[:,0]*120+9,y*120,z*120)),(.80,.74,.70))
        return c
    return T
# finished pieces are kept in blender/__pycache__/sculpt and reused until the code that made them changes
import hashlib,os
HERE=os.path.dirname(os.path.abspath(__file__));_t=open(HERE+'/folk.py').read();_a,_b=_t.split('# ---- clothes\n');_k=open(HERE+'/sculpt.py').read();KEY=dict(heads=_k+_a,clothes=_k+_b+repr(B));NTH={};KEEP=HERE+'/__pycache__/sculpt/';os.makedirs(KEEP,exist_ok=True)
def sculpt(name,slot,F,lo,hi,vox,tris,bones,tint=None,shade=.75,**k):
    q=(STAGE,name,slot);NTH[q]=NTH.get(q,0)+1;h=KEEP+hashlib.sha1((KEY[STAGE]+repr((q,NTH[q],lo,hi,vox,tris,shade))).encode()).hexdigest()[:16]+'.npz'
    if os.path.exists(h):z=np.load(h);p,f,n,o,c=[z[x] for x in'pfnoc']
    else:
        p,f,n,o=mesh(F,lo,hi,vox,tris);c=np.ones((len(p),3)) if tint is None else tint(p,n);np.savez(h,p=p,f=f,n=n,o=o,c=c)
    c=c*(1-shade+shade*o)[:,None];add(name,slot,p,f,bones,nrm=n,tint=c,**k);return p
# ---- hair grows from the skull: a height for the hairline all the way round, then clumps combed away from the crown
LINE=([0,.45,.80,1.05,1.28,1.42,1.62,1.95,2.4,3.15],[1.787,1.789,1.772,1.745,1.700,1.706,1.716,1.690,1.660,1.648])
def hairF(H,thick=.012,line=LINE,up=0,rough=1,part=0,extra=None,top=0):
    def F(p):
        x,y,z=p[:,0],p[:,1]+.012,p[:,2];a=np.arctan2(np.abs(x),y);h=np.interp(a,*line)+up+.0035*noise(x*160,p[:,1]*160,3);ph=np.arctan2(x-part*.03,y-.03);r=np.sqrt((x-part*.03)**2+(y-.03)**2+(z-1.80)**2*1.4)
        s=noise(ph*7,r*22,1)*.0038+noise(ph*17+r*30,r*26,5)*.0030+noise(ph*46,r*30,9)*.0014;t=(thick+top*smooth(1.76,1.81,z)*smooth(-.06,.04,y))*(.35+.65*smooth(h,h+.028,z))+s*rough*smooth(h-.004,h+.012,z)
        if part:t=t-.007*np.exp(-((x-part*.03)/.004)**2)*smooth(-.03,.05,y)*(z>1.77)
        d=smax(H(p)-t,(h-z)*.8,.004)
        if extra is not None:d=extra(p,d)
        return d
    return F
def hairT(p,n):
    ph=np.arctan2(p[:,0],p[:,1]-.02);r=np.linalg.norm(p-A([0,.02,1.80]),axis=1);return np.repeat((1+.42*noise(ph*24,r*20,2)+.25*noise(ph*60,r*30,4))[:,None],3,1)
def strands(p):ph=np.arctan2(p[:,0],p[:,1]+.02);return noise(ph*8,p[:,2]*14,1)*.0045+noise(ph*22,p[:,2]*18,5)*.0030+noise(ph*52,p[:,2]*22,8)*.0014
def brows(H,w=1):
    def F(p):
        m=np.stack([np.abs(p[:,0]),p[:,1],p[:,2]],1);r=path(m[:,[0,2]],[(.0115,1.7265),(.0260,1.7318),(.0470,1.7262)],[.0036*w,.0034*w,.0012]);return smax(H(p)-.0011-.0011*noise(p[:,0]*420+p[:,2]*500,p[:,2]*160),r,.0012)+(p[:,1]<.03)*.01
    return F
def beard(H,t=.010,cheek=1.668,tash=1):
    def F(p):
        x,y,z=np.abs(p[:,0]),p[:,1],p[:,2];top=np.interp(x,[0,.012,.026,.040,.062,.078],[1.6655,1.6660,1.6560,1.6620,1.690,1.715])-(1.668-cheek);mouth=ell(np.stack([x,z],1),(0,1.6515),(.0215,.0062));low=1.585-z;g=np.maximum(np.maximum(z-top,low),-y-.004);g=smax(g,-mouth,.003)
        if not tash:g=smax(g,(z-1.644)*(x<.028)-.01*(x>=.028),.003)
        k=t*(.35+.65*smooth(1.665,1.62,z));d=smax(H(p)-k-(noise(p[:,0]*150,y*150,z*30)*.0030+noise(p[:,0]*330,y*330,z*60)*.0016),g*.8,.005);return smin(d,smax(ell(p,(0,.066,1.600),(.026,.022,.018+t))+noise(p[:,0]*190,y*190,z*30)*.003,g*.8,.004),.012) if t>.008 else d
    return F
def eyes(name,iris=.0060):
    a=np.linspace(0,2*np.pi,25);R=A([0,.0021,.0024,.0040,iris-.0006,iris,iris+.0005,.0085,.0108,.0121]);th=np.arcsin(np.minimum(1,R/ER));P=np.stack([np.sin(th)[:,None]*np.cos(a),np.broadcast_to(np.cos(th)[:,None],(10,25)),np.sin(th)[:,None]*np.sin(a)],-1)*ER
    for s,b in zip(S2,('eyeL','eyeR')):
        O=A([s*EX,EY,EZ])
        for lo,hi,sl in((0,2,'pupil'),(2,6,'iris'),(6,10,'eye')):
            q=P[lo:hi].reshape(-1,3);p,f=lattice(P[lo:hi]);n=q/ER;t=np.ones((len(q),3));r=np.repeat(R[lo:hi],25)
            if sl=='iris':t*=(np.interp(r,[.0024,.0040,iris-.0006,iris],[.75,1.45,.95,.22])*(1+.25*np.sin(np.tile(a,hi-lo)*13)))[:,None]
            if sl=='eye':t*=np.stack([np.interp(r,[iris,.0075,.0121],[.62,1,.80]),np.interp(r,[iris,.0075,.0121],[.60,.98,.62]),np.interp(r,[iris,.0075,.0121],[.60,.95,.58])],1)
            t*=(1-.55*smooth(.0010,.0052,q[:,2]))[:,None];w=np.cross(p[f[:,1]]-p[f[:,0]],p[f[:,2]]-p[f[:,0]]);f=f[:,::-1] if (w*n[f[:,0]]).sum()<0 else f;add(name,sl,q+O,f,[b],nrm=n,tint=t)
        # an upper lid that waits inside the brow and swings down to blink
        e=np.radians(np.linspace(27,104,9));z=np.linspace(-1.2,1.2,13);L=np.stack([np.cos(e)[:,None]*np.sin(z),np.cos(e)[:,None]*np.cos(z),np.broadcast_to(np.sin(e)[:,None],(9,13))],-1);q,f=lattice(L*(ER+.0009));n=L.reshape(-1,3);w=np.cross(q[f[:,1]]-q[f[:,0]],q[f[:,2]]-q[f[:,0]]);f=f[:,::-1] if (w*n[f[:,0]]).sum()<0 else f;add(name,'skin',q+O,f,['lid'+b[3]],nrm=n,tint=np.tile([.80,.70,.70],(len(q),1)))
LO,HI=(-.105,-.125,1.495),(.105,.125,1.835)
def head(name,P,hairs=None):
    H=skull(P);sculpt(name,'skin',H,LO,HI,.0013,8200,['head','neck'],skintint(P),bone=neckw);sculpt(name,'hair',brows(H,P.get('bw',1)),(-.06,.04,1.715),(.06,.10,1.740),.0011,700,['head'],hairT,.3);eyes(name)
    if P.get('beard'):sculpt(name,'hair',beard(H,*P['beard']),(-.10,-.03,1.555),(.10,.125,1.73),.0016,2600,['head'],hairT,.8)
    return H
def neckw(p):
    t=smooth(1.625,1.565,p[:,2]);i=np.tile([N.index('head'),N.index('neck'),0,0],(len(p),1));w=np.zeros((len(p),4));w[:,1]=np.round(t*255);w[:,0]=255-w[:,1];return i,w
FACES={'h_human':dict(hol=.4,jaw=.97,old=.45,brow=1.05,lip=.9,stub=.0,cheek=1.05,open=.88,neck=.95),
 'h_human2':dict(jaw=.90,face=.97,nose=.86,lip=1.25,brow=.70,chin=.85,open=1.05,slant=.10,neck=.86,ear=.9,bw=.75,cheek=1.05),
 'h_human3':dict(jaw=1.14,face=1.04,nose=1.28,brow=1.35,chin=1.25,lip=.95,fat=.75,open=.82,neck=1.16,bw=1.3,beard=(.011,1.662,1)),
 'h_human4':dict(hol=1,jaw=.94,old=1.25,nose=1.12,nlen=.004,brow=1.15,lip=.62,chin=1.0,cheek=1.12,open=.76,slant=-.10,ear=1.12,neck=.90,stub=.5),
 'h_human5':dict(jaw=1.05,nose=1.12,lip=1.30,brow=1.1,chin=1.12,open=.95,stub=.9,neck=1.05,slant=.04,bw=1.1),
 'h_human6':dict(jaw=.97,face=1.03,old=.7,nose=1.0,lip=1.0,brow=.85,fat=.5,open=.90,chin=.9,neck=.95,bw=.8),
 'h_dax':dict(hol=.6,jaw=1.02,old=.6,nose=.92,nlen=.003,lip=.8,brow=1.0,chin=1.15,cheek=1.12,open=.80,slant=.06,bw=.8)}
def heads():
    for k,P in FACES.items():head(k,P)
    H=skull(dict(cheek=1.05));hx=dict(tint=hairT,shade=.85)
    sculpt('hair','hair',hairF(H,.011,top=.010),LO,(.105,.125,1.86),.0016,5200,['head'],**hx)
    sculpt('hairb','hair',hairF(H,.007),LO,HI,.0016,2600,['head'],**hx)
    def back(p,d):return smin(d,smax(ell(p,(0,-.072,1.655),(.070,.036,.085))+strands(p),1.555+.006*noise(p[:,0]*140,p[:,1]*140)-p[:,2],.004),.02)
    sculpt('hair2','hair',hairF(H,.013,top=.012,extra=back),(-.11,-.135,1.53),(.11,.125,1.865),.0017,6200,['head'],**hx)
    def bob(p,d):
        x,y,z=np.abs(p[:,0]),p[:,1],p[:,2];c=ell(p,(0,-.018,1.700),(.0905,.102,.128))+strands(p);c=smax(c,1.618+.012*smooth(-.06,.06,y)+.004*noise(p[:,0]*150,y*150)-z,.004);c=cut(c,box(p,(0,.100,1.690),(.052,.075,.092),.03),.012);return smin(d,c,.010)
    sculpt('hair3','hair',hairF(H,.013,part=1,extra=bob),(-.115,-.135,1.59),(.115,.125,1.86),.0017,6400,['head'],**hx)
    def bun(p,d):
        q=p-A([0,-.098,1.782]);a=np.arctan2(q[:,2],q[:,0]);return smin(d,ell(p,(0,-.098,1.782),(.034,.030,.033))+.0035*np.sin(a*5+np.linalg.norm(q,axis=1)*190)+.002*noise(a*8,q[:,1]*90),.007)
    sculpt('hair4','hair',hairF(H,.0065,rough=.65,extra=bun),(-.105,-.145,1.62),(.105,.125,1.85),.0016,5200,['head'],**hx)
    B=([0,.6,1.0,1.28,1.45,1.62,1.95,2.4,3.15],[1.90,1.90,1.86,1.745,1.735,1.745,1.750,1.755,1.758]);
    def fringe(p,d):return smax(d,p[:,2]-1.752-.006*noise(p[:,0]*120,p[:,1]*120),.006)
    sculpt('hair5','hair',hairF(H,.011,extra=fringe),LO,HI,.0016,3600,['head'],**hx)
    def quiff(p,d):
        q=path(p,[(.0,-.055,1.800),(.004,.010,1.832),(.014,.055,1.832),(.026,.078,1.812)],[.040,.034,.026,.012])+noise(p[:,0]*230,p[:,1]*26,p[:,2]*60)*.0045;return smin(d,q,.018)
    sculpt('dax','hair',hairF(H,.011,extra=quiff),LO,(.105,.125,1.885),.0016,6000,['head'],**hx)
    # gill-necks: a long swept skull, big wet eyes, slit nose, three frills either side
    def L(q):
        p=q;x=np.abs(p[:,0]);m=np.stack([x,p[:,1],p[:,2]],1);z=p[:,2]
        d=ell(p,(0,-.010,1.735),(.066,.086,.085));d=smin(d,cap(p,(0,-.040,1.775),(0,-.130,1.900),.062,.036),.05);d=smin(d,ell(p,(0,.034,1.662),(.046,.058,.050)),.03);d=smin(d,ell(p,(0,.078,1.655),(.027,.024,.019)),.02);d=smin(d,cap(p,(0,.070,1.745),(0,.090,1.675),.012,.010),.02)
        d=smin(d,cap(m,(.020,.074,1.750),(.056,.040,1.752),.0100,.008),.014);d=cut(d,ell(m,(.041,.066,1.724),(.020,.018,.017)),.010);d=cut(d,path(m,[(0,.1010,1.6500),(.016,.0930,1.6490),(.032,.0720,1.6550)],.0013),.005);d=cut(d,cap(m,(.0045,.0990,1.676),(.0080,.0940,1.690),.0014),.003)
        for k in range(5):d=cut(d,path(p,[(-.040,-.030-k*.021,1.838+k*.013),(0,-.022-k*.021,1.850+k*.014),(.040,-.030-k*.021,1.838+k*.013)],.0016),.008)
        n=cap(p,(0,-.016,1.640),(0,-.012,1.500),.043,.052)
        for k in range(3):n=cut(n,path(m,[(.020,.032,1.590-k*.018),(.044,.012,1.594-k*.018),(.052,-.015,1.600-k*.018)],.0018),.005)
        d=smin(d,n,.025)
        for k in range(3):
            a,b,c=A([.056,-.010-k*.016,1.690-k*.024]),A([.092,-.050-k*.016,1.700-k*.030]),A([.112,-.108-k*.012,1.690-k*.036]);f=np.minimum(cap(m,a,b,.0060,.0042),cap(m,b,c,.0042,.0015))
            d=smin(d,f,.010);w=np.clip((m-a)@(c-a)/((c-a)@(c-a)),0,1);d=smin(d,smax(np.abs((m-a-w[:,None]*(c-a))@A([.62,-.45,.0]))-.0013,smax(cap(m,a+A([0,0,-.012]),c+A([-.01,.02,-.010]),.013,.006),-10+0*x,.002),.002),.006)
        return d+.0006*noise(p[:,0]*150,p[:,1]*150,z*150)
    def LT(p,n):
        s=smooth(.05,.35,noise(p[:,0]*55,p[:,1]*55,p[:,2]*55))*smooth(1.70,1.78,p[:,2]);c=np.ones((len(p),3))*(1-.42*s)[:,None]*(1+.10*noise(p[:,0]*240,p[:,1]*240,p[:,2]*240))[:,None];f=smooth(.070,.105,np.abs(p[:,0]));return c*(1+f[:,None]*A([.9,.10,.05]))*(1+smooth(.055,.095,p[:,1])[:,None]*A([.22,.12,.08]))
    sculpt('h_long','skin',L,(-.125,-.185,1.495),(.125,.125,1.955),.0017,8600,['head','neck'],LT,bone=neckw)
    def LE(p):m=np.stack([np.abs(p[:,0]),p[:,1],p[:,2]],1);return ell(m,(.0405,.0520,1.7235),(.0165,.0165,.0145),ry=.35)
    sculpt('h_long','wet',LE,(-.065,.03,1.70),(.065,.075,1.745),.0022,900,['head'],None,.7)
    # Orrim: heavy brow, broad flat nose, lower tusks. Same eye spacing as humans so blinking works
    TP=dict(jaw=1.38,face=1.22,nose=1.9,nlen=-.002,brow=2.0,lip=1.5,chin=1.75,cheek=1.5,old=1.0,fat=.9,open=.72,slant=-.12,ear=1.35,neck=1.42,stub=0);TB=skull(TP)
    def TF(p):
        m=np.stack([np.abs(p[:,0]),p[:,1],p[:,2]],1);d=smin(TB(p),cap(m,(.0,.0870,1.7360),(.052,.0660,1.7380),.0125,.009),.016);d=smin(d,cap(m,(.032,.0760,1.6350),(.030,.088,1.6480),.0110,.0085),.012)
        d=d-.0035*np.abs(np.sin(p[:,1]*62))**.7*np.exp(-(p[:,0]/.016)**2)*(p[:,2]>1.775)
        return d+.0010*noise(p[:,0]*95,p[:,1]*95,p[:,2]*95)
    st=skintint({**TP});sculpt('h_tusk','skin',TF,(-.135,-.125,1.495),(.135,.135,1.850),.0016,9000,['head','neck'],lambda p,n:st(p,n)*(1-.35*smooth(.1,.5,noise(p[:,0]*42,p[:,1]*42,p[:,2]*42))[:,None]),bone=neckw);eyes('h_tusk',.0058)
    def TK(p):m=np.stack([np.abs(p[:,0]),p[:,1],p[:,2]],1);return path(m,[(.030,.086,1.642),(.036,.108,1.652),(.043,.114,1.676),(.045,.108,1.700)],[.0095,.0085,.0055,.0012])+.0004*np.sin(p[:,2]*1400)
    sculpt('h_tusk','bone',TK,(-.06,.06,1.625),(.06,.13,1.71),.0016,1200,['head'],lambda p,n:np.repeat(np.interp(p[:,2],[1.64,1.66,1.70],[.55,.95,1.1])[:,None],3,1),.6)
    # Mosk: a soft lined face under a wide cap with gills beneath
    MB=skull(dict(jaw=.92,face=.98,nose=1.15,nlen=-.006,brow=.6,lip=.75,chin=.75,old=.9,fat=.9,open=.86,slant=-.14,ear=.01,neck=.95));mt=skintint(dict(old=.6))
    def CF(p):
        r=np.hypot(p[:,0],p[:,1]+.004);a=np.arctan2(p[:,1]+.004,p[:,0]);R=.158*(1+.05*noise(np.cos(a)*2+5,np.sin(a)*2)+.02*np.sin(a*7));t=np.clip(r/R,0,1.2);top=1.772+.088*np.sqrt(np.maximum(0,1-(t*.98)**2))-.010*t*t-.012*smooth(.8,1.05,t);bot=1.768-.022*t**2+.012*(1-t)-.0035*np.abs(np.sin(a*36))*smooth(.30,.5,t)*smooth(1.0,.9,t);return smax(np.maximum((p[:,2]-top)*.75,(bot-p[:,2])*.75),r-R,.012)+.0012*noise(p[:,0]*60,p[:,1]*60,p[:,2]*60)
    sculpt('h_cap','skin',MB,LO,(.105,.125,1.80),.0014,6500,['head','neck'],mt,bone=neckw);eyes('h_cap',.0068)
    def CT(p,n):
        s=smooth(.18,.34,noise(p[:,0]*38,p[:,1]*38,3))*(n[:,2]>.15);g=(n[:,2]<-.2);return np.where(g[:,None],A([1.25,1.15,1.0]),1)*(1+s[:,None]*A([1.1,1.0,.9]))*(1+.18*noise(p[:,0]*130,p[:,1]*130,p[:,2]*130))[:,None]
    sculpt('h_cap','trim',CF,(-.185,-.185,1.725),(.185,.185,1.875),.0024,6500,['head'],CT,.8)
# ---- clothes
def limb(s):x=-1 if s=='L' else 1;return x,A(B['arm'+s][1]),A(B['arm'+s][2]),A(B['fore'+s][2]),A(B['hand'+s][2])
TOP=A([(1.00,.166,.140,.0),(1.10,.156,.134,.0),(1.25,.158,.135,.0),(1.34,.164,.134,-.004),(1.40,.172,.128,-.008),(1.44,.166,.120,-.010),(1.475,.140,.104,-.012),(1.505,.098,.084,-.012),(1.53,.080,.074,-.012)])
def column(p,T=TOP,g=0):
    rx,ry,oy=[np.interp(p[:,2],T[:,0],T[:,k]) for k in(1,2,3)];rx,ry=rx+g,ry+g;q=np.abs(p[:,0]/rx)**2.25+np.abs((p[:,1]-oy)/ry)**2.25;return (q**(1/2.25)-1)*np.minimum(rx,ry)
def arms(p,r=(.062,.049,.046,.044),drop=0):
    d=None
    for s in'LR':
        x,a,b,c,_=limb(s);sh=a+A([-x*.012,0,-.010]);t=np.clip((p-b)@(c-b)/((c-b)@(c-b)),-.4,1.2);u=np.clip((p-a)@(b-a)/((b-a)@(b-a)),-.3,1.3);e=np.minimum(cap(p,sh,b,r[0],r[1]),cap(p,b,c+(c-b)*.03,r[2],r[3]))
        ph=np.arctan2(p[:,1]-(a[1]+b[1])/2,p[:,0]-b[0]);w=np.exp(-((u-1)/.33)**2);fold=.0050*w*np.sin(p[:,2]*150+ph*1.6+2*noise(p[:,2]*30,ph*1.3,2))+.0032*np.exp(-((t-.75)/.3)**2)*np.sin(p[:,2]*210-ph*1.4+3*noise(p[:,2]*30,ph,7))+.0028*noise(p[:,0]*28,p[:,1]*28,p[:,2]*46)
        if drop:e=smin(e,cap(p,c+A([0,-.012,-.005]),c+A([0,-.020,-.01-drop]),r[3],r[3]*1.05),.02)
        e=smax(e+fold,-((p-(c+(c-b)*(.05+drop*.2)))@(b-c))/np.linalg.norm(b-c),.004);d=e if d is None else np.minimum(d,e)
    return d
def topw(p):
    dT,dA=column(p),np.minimum(*[np.minimum(cap(p,limb(s)[1]+A([(1 if s=='L' else -1)*.0,0,-.01]),limb(s)[2],.062,.049),cap(p,limb(s)[2],limb(s)[3],.045)) for s in'LR']);t=np.where(p[:,2]<1.35,smooth(-.004,.004,dT-dA),smooth(-.022,.026,dT-dA))
    z=p[:,2];side=np.where(p[:,0]<0,N.index('armL'),N.index('armR'));fo=np.where(p[:,0]<0,N.index('foreL'),N.index('foreR'));f=smooth(1.215,1.125,z)*t;up=smooth(1.22,1.38,z);w=np.stack([(t-f),f,(1-t)*up,(1-t)*(1-up)],1);lo=np.where(z>1.13,N.index('spine'),N.index('hips'));i=np.stack([side,fo,np.full(len(p),N.index('chest')),lo],1);o=np.argsort(-w,1);w=np.take_along_axis(w,o,1);i=np.take_along_axis(i,o,1);w=np.round(w/w.sum(1,keepdims=True)*255);w[:,0]+=255-w.sum(1);return i,w
def groove(d,g,w=.0011,k=.002):return d+(.0022+w)*np.exp(-(g/(.0034+w))**2)
def coat_top(name,g=0,arm=(.062,.049,.046,.044),drop=0,V=1.345,lap=1,over=.020,style='leather',wrap=0,tris=9500):
    def F(p):
        x,y,z=p[:,0],p[:,1],p[:,2];T=column(p,g=g);m=np.stack([np.abs(x),y,z],1);T=smin(T,cap(m,(.055,-.012,1.487),(.150,-.012,1.452),.040+g,.050+g),.035)
        T=T+.0036*noise(x*13+z*8,y*13,z*24)*smooth(1.42,1.25,z)+.0034*np.sin(z*125+x*22+3*noise(x*12,y*12,z*18))*smooth(1.24,1.12,z)
        T=smax(T,1.045-z,.006);ax=arms(p,arm,drop);kk=.004+.028*smooth(1.345,1.40,z);h=np.maximum(kk-np.abs(T-ax),0)/kk;d=np.minimum(T,ax)-h*h*kk*.25;on=T<ax-.004;f=y>0
        # the front: one side laps over the other, folded lapels, seams, pocket flaps
        if wrap:line=x+(z-1.10)*.36-.055
        else:line=x-over
        d=d-.0040*smooth(.0018,-.0018,line)*f*on
        vv=np.abs(x-over*.4)-np.maximum(0,(z-V))*.42
        if lap:
            lp=np.maximum(np.maximum(np.abs(np.abs(x-over*.4)-np.maximum(0,z-V)*.42-.021)-.021*smooth(V-.01,V+.05,z)*(1+.5*smooth(1.40,1.43,z)*smooth(1.455,1.43,z)),V-z),z-1.50);d=np.where(f&on,smin(d,np.maximum(lp,d-.0055),.0025),d)
        d=np.where(f&on,smax(d,-np.maximum(vv,.012-(T+.024)),.003),d)
        d=np.where(on,groove(d,np.where(y<0,x,9.),.0009),d);d=np.where(on&(np.abs(x)>.045),groove(d,z-1.405-.05*np.abs(x),.0009),d)
        for s in'LR':X,a,b,c,_=limb(s);ax=(b-a)/np.linalg.norm(b-a);d=np.where(np.abs(x-a[0])<.09,groove(d,(p-a)@ax+.010+.35*(X*(a[0]-x)),.0010),d);cu=(p-(c-(c-b)*.16))@((c-b)/np.linalg.norm(c-b));d=np.where((cu>-.004)&(X*x>.16),d-.0028*smooth(-.002,.002,cu),d)
        if style!='robe':
            for X in S2:
                fl=np.maximum(np.maximum(np.abs(x-X*.092)-.034,np.abs(z-1.335-.006*np.cos((x-X*.092)*80))-.018),-y);d=np.where(on,smin(d,np.maximum(fl,d-.0042),.0015),d)
        return d
    def T(p,n):
        x,y,z=p[:,0],p[:,1],p[:,2];c=np.ones((len(p),3))*(1+.10*noise(x*20,y*20,z*20))[:,None];vv=np.abs(x-over*.4)-np.maximum(0,(z-V))*.42;inner=(vv<.0005)&(y>0)&(z>V)&(column(p,g=g)<-.006);c[inner]*=A([.30,.29,.28]) if style!='robe' else A([.45,.43,.40]);e=smooth(1.10,.95,1)*0
        sm=np.where((y<0)&(np.abs(x)<.03),np.abs(x),1);sm=np.minimum(sm,np.where(np.abs(x)>.045,np.abs(z-1.405-.05*np.abs(x)),1));c*=(1-.35*np.exp(-(sm/.003)**2))[:,None]
        w=np.zeros(len(p))
        for s in'LR':_,a,b,q,_2=limb(s);w=np.maximum(w,np.exp(-(((p-b)**2).sum(1))/.055**2)*(y<0));w=np.maximum(w,np.exp(-(((p-q)**2).sum(1))/.030**2))
        return c*(1+.45*w*(.5+.5*noise(x*90,y*90,z*90)))[:,None]
    H=F;p=sculpt(name,'coat' if style!='robe' else 'coat',F,(-.40,-.21,.80),(.40,.21,1.545),.0032,tris,['chest'],T,.85,bone=topw)
    if style!='robe':
        for i in range(3):
            z=1.135+i*.068;ys=np.linspace(.09,.18,400);P=np.stack([np.full(400,over-.013),ys,np.full(400,z)],1);y=ys[np.argmax(F(P.astype('f4'))>0)];disc(name,'metal',[(0,.0045),(.0060,.0042),(.0085,.0025),(.0085,-.002)],['spine' if z<1.25 else 'chest'],(over-.013,y,z),12,(-90,0))
def clothes():
    coat_top('coat_long');coat_top('coat_short',g=-.004,arm=(.060,.048,.045,.043),V=1.40,over=.030,tris=9000);coat_top('robe',g=.006,arm=(.063,.052,.055,.064),drop=.055,V=1.36,lap=0,wrap=1,over=0,style='robe')
    # shirt and trousers
    def body(p):
        m=np.stack([np.abs(p[:,0]),p[:,1],p[:,2]],1);z=p[:,2];h=ell(p,(0,-.006,1.000),(.158,.118,.125));l=smin(cap(m,(.090,-.004,.93),(.107,.012,.52),.088,.064),cap(m,(.105,.012,.52),(.110,-.018,.12),.064,.038),.02);a=np.arctan2(p[:,1],m[:,0]-.105)
        l=l+.0060*np.exp(-((z-.52)/.10)**2)*np.sin(z*115+a*1.3+2*noise(z*22,a,3))+.0055*np.exp(-((z-.33)/.09)**2)*np.sin(z*150-a+2*noise(z*25,a,8))+.0040*np.exp(-((z-.86)/.08)**2)*np.sin(z*95+m[:,0]*50)+.003*noise(p[:,0]*22,p[:,1]*22,z*30);d=smin(h,l,.03);d=groove(d,np.where(np.abs(p[:,1])<.05,p[:,1],9.),.0010);t=column(p,g=-.030);return smax(smin(d,smax(smax(t,z-1.47,.02),1.02-z,.02),.03),.10-z,.004)
    def bw(p):
        z=p[:,2];L=p[:,0]<0;t=smooth(1.00,.86,z);k=smooth(.57,.47,z);I=lambda a:np.where(L,N.index(a+'L'),N.index(a+'R'));u=smooth(1.05,1.2,z);w=np.stack([t*(1-k),t*k,(1-t)*(1-u),(1-t)*u],1);i=np.stack([I('leg'),I('shin'),np.full(len(p),N.index('hips')),np.full(len(p),N.index('spine'))],1);o=np.argsort(-w,1);w=np.take_along_axis(w,o,1);i=np.take_along_axis(i,o,1);w=np.round(w*255);w[:,0]+=255-w.sum(1);return i,w
    sculpt('body','under',body,(-.20,-.15,.09),(.20,.15,1.48),.0045,6500,['hips'],lambda p,n:np.repeat((1-.35*smooth(.45,.15,p[:,2]))[:,None]*(1+.12*noise(p[:,0]*25,p[:,1]*25,p[:,2]*25))[:,None],3,1),.8,bone=bw)
    shell('body','under',[(1.470,.092,.086,-.010),(1.500,.074,.072,-.012),(1.545,.0645,.066,-.012),(1.548,.060,.062,-.012)],['chest','neck'],28,.10,.012,5,3,thick=.004)
    # boots
    def boot(p):
        x=np.abs(p[:,0])-.112;y,z=p[:,1],p[:,2];q=np.stack([x,y,z],1);sh=cap(q,(-.004,-.012,.33),(0,-.022,.09),.066,.050)
        sh=sh+.0034*np.sin(z*150+np.arctan2(y,x)*1.2)*np.exp(-((z-.13)/.05)**2);f=smin(ell(q,(0,-.018,.048),(.041,.052,.050)),smin(ell(q,(.002,.055,.040),(.046,.085,.038)),ell(q,(.003,.105,.036),(.043,.050,.032)),.03),.03);d=smin(sh,f,.035);d=smax(d,z-.335,.006);d=smin(d,np.maximum(np.abs(z-.322)-.013,sh-.0065),.004)
        for h in(.215,.105):d=np.where(np.abs(z-h-.12*y)<.02,smin(d,np.maximum(np.abs(z-h-.12*y)-.010,d-.0040),.002),d)
        sole=np.maximum(np.maximum(np.abs(z-.013)-.013,smin(ell(q[:,:2],(0,-.020),(.045,.056)),ell(q[:,:2],(.003,.072),(.051,.092)),.04)),-(np.maximum(np.abs(y-.012)-.016,z-.012)));return smin(smax(d,.018-z,.003),sole,.003)
    def bt(p):
        z,y=p[:,2],p[:,1];L=p[:,0]<0;t=smooth(.125,.075,z)*1.;w=np.zeros((len(p),4));w[:,0]=np.round((1-t)*255);w[:,1]=255-w[:,0];return np.stack([np.where(L,N.index('shinL'),N.index('shinR')),np.where(L,N.index('footL'),N.index('footR')),0*z,0*z],1).astype(int),w
    sculpt('boots','dark',boot,(-.20,-.10,-.004),(.20,.18,.345),.0030,5600,['hips'],lambda p,n:np.repeat((1+.9*smooth(.06,.13,p[:,1])*smooth(.0,.5,noise(p[:,0]*70,p[:,1]*70,p[:,2]*70))-.25*(p[:,2]<.026))[:,None],3,1),.8,bone=bt)
    for x in S2:
        for h in(.215,.105):box_('boots','metal',(x*.176 if h>.2 else x*.170,-.018,h-.002),(.010,.020,.024),['shin'+('L' if x<0 else 'R')],bev=.003)
    # gloves with real fingers, loosely curled
    def hand(p):
        x=np.abs(p[:,0]);m=np.stack([x-.289,p[:,1]-.036,p[:,2]-.905],1);d=smin(cap(m,(-.002,-.002,.030),(0,.002,-.020),.0290,.0250),ell(m,(.001,.004,-.052),(.0165,.0375,.040)),.02)
        for k,(y,l) in enumerate(((.032,.92),(.0115,1.0),(-.009,.95),(-.0275,.78))):
            a=A([.003,y,-.080]);b=a+A([-.004,.003,-.036])*l;c=b+A([-.017,.002,-.021])*l;e=c+A([-.017,0,-.004])*l;d=smin(d,path(m,[a,b,c,e],[.0098,.0092,.0084,.0072]),.0045)
        d=smin(d,path(m,[(-.006,.026,-.030),(-.020,.045,-.052),(-.025,.047,-.080)],[.0130,.0105,.0085]),.008);d=smin(d,np.maximum(np.abs(m[:,2]-.030)-.022,cap(m,(-.002,-.002,.06),(-.002,-.002,.0),.036,.031)),.003);d=groove(d,m[:,2]-.008,.0012);return smax(d,m[:,2]-.055,.004)
    def hw(p):
        t=smooth(.925,.895,p[:,2]);L=p[:,0]<0;w=np.zeros((len(p),4));w[:,0]=np.round(t*255);w[:,1]=255-w[:,0];return np.stack([np.where(L,N.index('handL'),N.index('handR')),np.where(L,N.index('foreL'),N.index('foreR')),0*t,0*t],1).astype(int),w
    sculpt('hands','dark',hand,(-.35,-.02,.765),(.35,.11,.97),.0020,6400,['hips'],lambda p,n:np.repeat((1.15+.5*smooth(.1,.6,noise(p[:,0]*90,p[:,1]*90,p[:,2]*90)))[:,None],3,1),.85,bone=hw)

"""Tileable PBR textures made from numbers. Each writes NAME_c.jpg (color) and NAME_n.jpg (normal x, normal y, roughness)."""
import bpy, numpy as np, os
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','assets','tex'); R=np.random.default_rng(7); N=1024
fy=np.fft.fftfreq(N)[:,None]*N; fx=np.fft.fftfreq(N)[None,:]*N
def fbm(beta=1.8,lo=1,hi=400,sx=1,sy=1,seed=None):
    r=np.random.default_rng(seed) if seed is not None else R
    k=np.sqrt((fx*sx)**2+(fy*sy)**2); k[0,0]=1; a=k**-beta; a[(k<lo)|(k>hi)]=0; a[0,0]=0
    n=np.real(np.fft.ifft2(np.fft.fft2(r.standard_normal((N,N)))*a)); return (n-n.mean())/n.std()
S=lambda x,a,b:np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1))
mix=lambda a,b,t:a+(b-a)*(t[...,None] if np.ndim(a)>1 or np.ndim(b)>=1 else t)
Y,X=np.mgrid[0:N,0:N]/N
def vor(n,seed=1,jx=1):
    r=np.random.default_rng(seed); p=r.random((n,2)); d1=np.full((N,N),9.);d2=d1.copy();i1=np.zeros((N,N),int)
    for i,(a,b) in enumerate(p):
        dx=np.abs(X-a);dx=np.minimum(dx,1-dx)*jx;dy=np.abs(Y-b);dy=np.minimum(dy,1-dy);d=np.sqrt(dx*dx+dy*dy);m=d<d1;d2=np.where(m,d1,np.minimum(d2,d));i1=np.where(m,i,i1);d1=np.where(m,d,d1)
    return d1,d2-d1,i1
def grid(nx,ny,w,stagger=0):
    y=Y*ny;row=np.floor(y);x=X*nx+(row%2)*stagger;cx=np.abs(x-np.floor(x)-.5)*2;cy=np.abs(y-row-.5)*2
    e=np.minimum((1-cx)/nx,(1-cy)/ny)/2; cid=(np.floor(x)%nx+row*nx).astype(int); return S(e,0,w),cid
def rnd(ids,seed=3): return np.random.default_rng(seed).random(ids.max()+1)[ids]
def save(name,col,h,rough,strength,size=512):
    gx=(np.roll(h,-1,1)-np.roll(h,1,1))*strength; gy=(np.roll(h,-1,0)-np.roll(h,1,0))*strength; l=np.sqrt(gx*gx+gy*gy+1)
    nm=np.stack([-gx/l*.5+.5,-gy/l*.5+.5,np.clip(rough,0.02,1)],-1)
    for suf,a in(('c',np.clip(col,0,1)),('n',nm)):
        k=N//size
        if k>1: a=a.reshape(size,k,size,k,3).mean((1,3))
        im=bpy.data.images.new(name+suf,size,size,float_buffer=False); im.colorspace_settings.name='Non-Color'; im.pixels.foreach_set(np.dstack([a,np.ones((size,size))]).astype('f').ravel())
        im.file_format='JPEG'; im.filepath_raw=os.path.join(OUT,f'{name}_{suf}.jpg'); bpy.context.scene.render.image_settings.quality=88; im.save()
c=lambda *a:np.array(a,float)
big,med,fin=fbm(2.2,1,40,seed=1),fbm(1.5,4,200,seed=2),fbm(.7,40,500,seed=3); streak=fbm(1.6,1,300,sx=1,sy=9,seed=4); grime=S(big+.6*streak+.3*med,.2,1.7)
# concrete: form seams, leaks, pits
g,i=grid(2,2,.006); pits=S(fin,1.9,2.8); col=mix(c(.40,.385,.365),c(.27,.26,.25),S(big+.5*med,-.6,1.4)); col=mix(col,c(.10,.09,.08),grime*.8); col=mix(col,c(.34,.19,.09),S(streak+big*.4,1.5,2.7)*.6); col=col*(.55+.45*g)[...,None]*(1+.05*fin)[...,None]*(.9+.2*rnd(i))[...,None]
save('concrete',col,g*3+med*.25+fin*.12-pits*1.2,.82-grime*.3+.05*med,1.1,1024)
# painted metal panels, chipped to rust
g,i=grid(3,4,.004,.33); chip=S(med+.5*big+.7*(1-g),1.0,1.45); col=mix(c(.33,.34,.34)*1.0,c(.24,.25,.26),S(big,-1,1)); col=col*(.82+.36*rnd(i,5))[...,None]; col=mix(col,c(.09,.08,.075),grime*.65); col=mix(col,mix(c(.30,.13,.05),c(.13,.06,.035),S(fin,-1,1)),chip); riv=np.zeros((N,N))
for ax in(.06,.94):
    x=(X*3+(np.floor(Y*4)%2)*.33);x=x-np.floor(x);y=Y*4*4;y=y-np.floor(y);riv=np.maximum(riv,1-S(np.hypot((x-ax)/3,(y-.5)/16),.003,.0055))
save('metal',col*(.5+.5*g)[...,None],g*2.4+riv*1.6-chip*.5+fin*.05,.42+chip*.45+grime*.15+.05*med,1.3,1024)
# deep rust
t=S(big+med*.7+streak*.4,-1.5,1.7); col=mix(c(.12,.055,.035),c(.42,.19,.07),t); col=mix(col,c(.20,.19,.18),S(fbm(1.8,3,80,seed=9),1.2,1.9)); save('rust',col*(1+.12*fin)[...,None],med*.5+fin*.35,.86-.1*t,1)
# lime plaster, worn to block at the edges
d,e,k=vor(60,5); crack=1-S(e,0,.006); worn=S(big+.35*med,1.0,1.25); b,i=grid(4,8,.007,.5); col=mix(c(.74,.66,.54),c(.60,.50,.38),S(big+.4*med,-1,1.5)); col=mix(col,c(.36,.27,.19)*1.05,grime*.45); wc=c(.50,.38,.26)*(.8+.4*rnd(i))[...,None]*(.55+.45*b)[...,None]; col=mix(col,wc,worn); col=col*(1-.45*crack*S(big,-.2,.8)*(1-worn))[...,None]*(1+.03*fin)[...,None]
save('plaster',col,med*.25+fin*.08-worn*1.6+b*worn*2-crack*.6,.9+.04*med,1.2,1024)
# rock strata
st=np.sin((Y*22+big*.55)*6.283/1)*.5+.5; st=np.sin((np.round(22)*Y+big*.5)*6.283)*.5+.5; rid=1-np.abs(med)/2; col=mix(c(.36,.30,.25),c(.20,.17,.15),S(big+med*.5,-1.2,1.2)); col=mix(col,c(.45,.37,.29),st*.35); save('rock',col*(.72+.28*np.clip(rid,0,1))[...,None]*(1+.07*fin)[...,None],med*1.5+st*.7+fin*.2+big,.88+.05*med,1.3,1024)
# sand
rip=np.sin((Y*26+big*.8+.3*med)*6.283); col=mix(c(.72,.55,.36),c(.58,.42,.27),S(big+.3*rip+.2*med,-1.2,1.4)); save('sand',col*(1+.07*fin)[...,None],rip*.45*S(big,-1,1)+med*.25+fin*.15,.95+0*med,.9)
# snow
col=mix(c(.86,.90,.95),c(.66,.74,.83),S(med+.6*big,-.4,2.2)); save('snow',col*(1+.025*fin)[...,None],big*1.3+med*.45+fin*.05,.62+.1*med-.2*S(fin,1.8,2.6),.8)
# wood planks
b,i=grid(6,1,.004); gr=fbm(1.3,2,400,sx=.16,sy=2.2,seed=12); gr=fbm(1.2,3,500,sx=1,sy=14,seed=12); col=mix(c(.31,.215,.135),c(.14,.092,.06),S(gr+.3*big,-1.3,1.5)); col=col*(.7+.6*rnd(i,8))[...,None]; col=mix(col,c(.30,.29,.26),S(big,.5,2)*.5); save('wood',col*(.35+.65*b)[...,None],b*2.2+gr*.35,.78+.08*gr,1.1)
# street: worn paving with puddles in the low parts
b,i=grid(6,6,.0045,.5); low=S(big+.25*med,.0,.55); d,e,k=vor(90,3); cr=1-S(e,0,.0045); col=mix(c(.17,.165,.165),c(.10,.10,.105),S(big+med*.6,-1,1)); col=col*(.72+.5*rnd(i,4))[...,None]*(.45+.55*b)[...,None]*(1-.45*cr)[...,None]; col=mix(col,c(.045,.046,.052),low*.75)
save('street',col*(1+.10*fin*(1-low))[...,None],(b*2+med*.5+fin*.25-cr)*(1-low*.93),.62-low*.58+.08*med*(1-low),1.1,1024)
# marble tile
b,i=grid(4,4,.0022); vein=np.exp(-np.abs(fbm(1.7,2,200,seed=20))*9); v2=np.exp(-np.abs(fbm(1.6,4,300,seed=21))*14); dk=rnd((np.floor(X*4)+np.floor(Y*4)).astype(int)%2,2); chk=((np.floor(X*4)+np.floor(Y*4))%2); col=mix(c(.72,.67,.58),c(.10,.115,.12),chk); col=mix(col,c(.62,.45,.22),np.clip(vein*.6+v2*.3,0,1)*.75); save('marble',col*(.5+.5*b)[...,None],b*1.2,.10+.12*S(med,.2,2)+(1-b)*.5,1,1024)
# cloth weave
w=np.sin(X*6.283*150)*np.sin(Y*6.283*150); fold=fbm(2,1,14,sx=1,sy=.25,seed=31); col=mix(c(.62,.60,.56),c(.40,.38,.35),S(big+med*.5,-1,1.6)); save('cloth',col*(1+.12*w)[...,None],w*.35+fold*2.2+med*.2,.93+0*med,.9)
# leather for coats and gear
d,e,k=vor(1500,9); g=S(e,0,.007); col=mix(c(.36,.33,.31),c(.22,.20,.19),S(big+med*.6,-1,1.4)); col=mix(col,c(.55,.48,.40),S(med+big*.6,1.4,2.4)*.5); save('leather',col*(.75+.25*g)[...,None],g*.6+med*.6+fold*1.2,.50+.16*S(big,-1,1)-.1*S(med,1,2),1)
# grass and moss ground
bl=fbm(.6,30,480,sx=1,sy=.35,seed=41); t=S(big+med*.5,-1.3,1.5); col=mix(c(.13,.18,.065),c(.29,.30,.11),t); col=mix(col,c(.26,.20,.12),S(fbm(1.8,3,60,seed=42),1.0,2)); save('grass',col*(1+.24*bl)[...,None],bl*.8+med*.6,.95+0*med,1)
# distant tower faces: windows in the dark. Red channel of _e says how lit each one is.
b,i=grid(16,32,.0052); r=rnd(i,77); band=rnd((np.floor(Y*32)).astype(int),6); lit=(r>.80)*(.35+.65*rnd(i,78))+(band>.93)*.6; win=(b>.5); col=mix(c(.17,.17,.18),c(.05,.055,.06),win*1.); col=mix(col,c(.07,.06,.055),grime*.6); save('facade',col,(1-win)*1.2+med*.1,.75-win*.5,1.1)
hue=rnd(i,80)[...,None]; ec=np.where(hue>.78,c(.45,.85,1),np.where(hue>.12,c(1,.62,.28),c(1,.25,.2)))*(np.clip(lit,0,1)*win*(.75+.25*np.clip(1+med*.4,0,1.5)))[...,None]
def saveraw(name,a,w,h):
    im=bpy.data.images.new(name,w,h); im.colorspace_settings.name='Non-Color'; im.pixels.foreach_set(np.dstack([np.clip(a,0,1),np.ones((h,w))]).astype('f').ravel()); im.file_format='JPEG'; im.filepath_raw=os.path.join(OUT,name+'.jpg'); im.save()
saveraw('facade_e',ec.reshape(512,2,512,2,3).mean((1,3)),512,512)
# sign sheet: an invented script. 8 columns x 4 rows; top 2 rows are tall signs' letters, all white on black.
A=np.zeros((1024,1024)); r=np.random.default_rng(12)
def stroke(p,q,w):
    global A; p=np.array(p,float);q=np.array(q,float); x0,x1=int(max(0,min(p[0],q[0])-w-3)),int(min(1024,max(p[0],q[0])+w+3)); y0,y1=int(max(0,min(p[1],q[1])-w-3)),int(min(1024,max(p[1],q[1])+w+3)); yy,xx=np.mgrid[y0:y1,x0:x1]; d=q-p; L=max((d@d),1e-6); t=np.clip(((xx-p[0])*d[0]+(yy-p[1])*d[1])/L,0,1); D=np.hypot(xx-p[0]-t*d[0],yy-p[1]-t*d[1]); A[y0:y1,x0:x1]=np.maximum(A[y0:y1,x0:x1],1-S(D,w-1.5,w+1.5))
def glyph(cx,cy,s,w):
    P=[(cx+a*s,cy+b*s) for a in(-.38,0,.38) for b in(-.42,0,.42)]; n=r.integers(3,6); cur=r.integers(9)
    for _ in range(n):
        nx=r.integers(9)
        if nx!=cur: stroke(P[cur],P[nx],w)
        cur=nx
    if r.random()<.5: a=np.linspace(0,6.283*r.choice([.5,1]),14); [stroke((cx+np.cos(a[j])*s*.3,cy+np.sin(a[j])*s*.3),(cx+np.cos(a[j+1])*s*.3,cy+np.sin(a[j+1])*s*.3),w) for j in range(13)]
for k in range(8):                       # 8 vertical signs, 128x512, four letters each
    for j in range(4): glyph(k*128+64,64+j*122+8,96,6 if k%2 else 8)
    if k%3==0: [stroke(a,b,3) for a,b in(((k*128+8,8),(k*128+120,8)),((k*128+120,8),(k*128+120,504)),((k*128+120,504),(k*128+8,504)),((k*128+8,504),(k*128+8,8)))]
for k in range(8):                       # 8 wide signs, 256x256 cells: letters over a bar
    x0,y0=(k%4)*256,512+(k//4)*256
    for j in range(3): glyph(x0+52+j*76,y0+150,70,6)
    stroke((x0+24,y0+72),(x0+232,y0+72),4); [stroke((x0+30+j*22,y0+44),(x0+30+j*22+r.integers(3,14),y0+44),4) for j in range(9)]
saveraw('signs',np.repeat(A[...,None],3,2),1024,1024)
print('TEXTURES DONE')

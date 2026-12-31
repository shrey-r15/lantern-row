"""A swirling galaxy seen from below: millions of points carried along a turbulent spiral flow on a sheet overhead, so it sweeps up from the horizon in true perspective."""
import bpy, numpy as np, time, sys
t0=time.time(); g=np.random.default_rng(21); W,H=5200,2600; AZ,EL=np.radians(80),np.radians(80)      # +-80 deg across, 0-80 deg up
def field(n,p,seed):
    r=np.random.default_rng(seed); f=np.fft.rfft2(r.standard_normal((n,n))); k=np.hypot(np.fft.fftfreq(n)[:,None],np.fft.rfftfreq(n)[None])*n; k[0,0]=1; f*=k**-p; f[0,0]=0; f*=np.exp(-(k/90)**2); a=np.fft.irfft2(f,(n,n)); return a/a.std()
n=1024; L=14.; pot=field(n,2.35,5); vy,vx=np.gradient(pot); s=np.hypot(vx,vy).std(); vx,vy=vy/s,-vx/s; dens=field(n,1.7,8)
def samp(a,x,y): u,v=(x/L%1)*n,(y/L%1)*n; i,j=u.astype(int)%n,v.astype(int)%n; fu,fv=u%1,v%1; i1,j1=(i+1)%n,(j+1)%n; return (a[j,i]*(1-fu)+a[j,i1]*fu)*(1-fv)+(a[j1,i]*(1-fu)+a[j1,i1]*fu)*fv
C=np.array([.25,4.2]); hue={'teal':(.12,.85,.68),'blue':(.12,.32,1.),'violet':(.42,.16,1.),'magenta':(1.,.14,.52),'orange':(1.,.42,.1),'gold':(1.,.68,.3),'ice':(.6,.8,1.)}
names=list(hue); HU=np.array([hue[k] for k in names])
R,T=460,30; steps=230
# thirteen streams leave the core and spiral outwards over the visitor's head, each its own colour, each a bundle of fine ribbons
K=[('teal',-2.75,1.5),('teal',-2.45,1.),('orange',-1.35,1.7),('gold',-1.1,1.),('orange',-.75,1.1),('magenta',2.75,1.2),('blue',2.3,1.5),('violet',-.15,1.5),('teal',.25,.9),('magenta',.75,1.2),('blue',1.2,1.4),('ice',-1.9,.8),('violet',1.75,1.3)]
arm=g.integers(0,len(K),R); th=np.array([K[a][1] for a in arm])+g.standard_normal(R)*.085; rad=.22+g.exponential(.16,R); X=C[0]+rad*np.cos(th); Y=C[1]+rad*np.sin(th)
col=np.array([hue[K[a][0]] for a in arm]); other=HU[g.integers(0,len(HU),R)]; q=g.random(R)[:,None]<.16; col=np.clip(np.where(q,other,col)*g.uniform(.8,1.2,(R,3)),0,1.3); lum=g.lognormal(0,.95,R)*np.array([K[a][2] for a in arm]); late=g.uniform(0,.35,R)
w=g.lognormal(-4.1,.7,R); x=(X[:,None]+g.standard_normal((R,T))*w[:,None]).ravel(); y=(Y[:,None]+g.standard_normal((R,T))*w[:,None]).ravel(); rid=np.repeat(np.arange(R),T)
img=np.zeros((H*W,3),'f'); big=[]
def splat(x,y,z,c,f):
    d=np.hypot(x,y); az=np.arctan2(x,y); el=np.arctan2(z,d); u=(az/AZ*.5+.5)*W; v=el/EL*H; ok=(u>=1)&(u<W-2)&(v>=0)&(v<H-2)&(y>-3); u,v,c,f=u[ok],v[ok],c[ok],f[ok]*np.exp(-d[ok]*.05); i,j=u.astype(int),v.astype(int); fu,fv=u-i,v-j
    for di,dj,q in((0,0,(1-fu)*(1-fv)),(1,0,fu*(1-fv)),(0,1,(1-fu)*fv),(1,1,fu*fv)):
        k=(j+dj)*W+i+di
        for e in range(3): img[:,e]+=np.bincount(k,(f*q*c[:,e]),H*W)
    return u,v,c,f
ph=g.uniform(0,1,R)
for st in range(steps):
    dx,dy=x-C[0],y-C[1]; r=np.hypot(dx,dy)+.05; tw=.95/(1+r*.55); sx,sy=dx/r-dy/r*tw,dy/r+dx/r*tw; nx,ny=samp(vx,x,y),samp(vy,x,y); h=.0085*(1+r*.75); x=x+(sx+nx*.34)*h; y=y+(sy+ny*.34)*h
    env=np.repeat(np.sin(np.pi*np.clip((st/steps-late[rid])/(1-late[rid]),0,1))**.8*np.clip(r/.9,.05,2.6)**1.25,2); tau=.010+.018*r; m=2; X2=np.repeat(x,m)+g.standard_normal(x.size*m)*np.repeat(tau,m)*g.exponential(.7,x.size*m); Y2=np.repeat(y,m)+g.standard_normal(x.size*m)*np.repeat(tau,m)*g.exponential(.7,x.size*m)
    clump=np.clip(.55+.5*samp(dens,X2*1.9,Y2*1.9),.03,3); z=1+.05*samp(dens,X2*.7+3,Y2*.7)+g.standard_normal(X2.size)*.012; f=(g.pareto(1.7,X2.size)+.15); f=np.minimum(f,60)*np.repeat(lum[rid],m)*env*clump**1.4; c=np.repeat(col[rid],m,0)
    u,v,c,f=splat(X2,Y2,z,c,f); b=np.nonzero(f>14)[0]; b=b[g.random(b.size)<.22]; big.append(np.c_[u[b],v[b],c[b],f[b]])
print('NEB points',steps*x.size*2,'big',sum(map(len,big)),round(time.time()-t0,1)); img=img.reshape(H,W,3)
def blur(a,s):
    q=max(1,int(s/3)); h,w=a.shape[0]//q*q,a.shape[1]//q*q; b=a[:h,:w].reshape(h//q,q,w//q,q,3).mean((1,3)); s=s/q; P=int(4*s)+2; b=np.pad(b,((P,P),(P,P),(0,0))); fy=np.exp(-2*(np.pi*np.fft.fftfreq(b.shape[0])*s)**2)[:,None,None]; fx=np.exp(-2*(np.pi*np.fft.rfftfreq(b.shape[1])*s)**2)[None,:,None]
    o=np.fft.irfft(np.fft.ifft(np.fft.fft(np.fft.rfft(b,axis=1)*fx,axis=0)*fy,axis=0),b.shape[1],axis=1)[P:-P,P:-P]; yy=(np.arange(H)+.5)/q-.5; xx=(np.arange(W)+.5)/q-.5; i=np.clip(yy.astype(int),0,o.shape[0]-2); j=np.clip(xx.astype(int),0,o.shape[1]-2); fy=np.clip(yy-i,0,1)[:,None,None]; fx=np.clip(xx-j,0,1)[None,:,None]; return ((o[i][:,j]*(1-fx)+o[i][:,j+1]*fx)*(1-fy)+(o[i+1][:,j]*(1-fx)+o[i+1][:,j+1]*fx)*fy).astype('f')
soft=np.minimum(img,np.percentile(img,99.7)*3); k=1/ np.percentile(img.sum(2),97); out=img*k*.6+blur(soft,3)*k*.5+blur(soft,12)*k*.42+blur(soft,50)*k*.24+blur(soft,170)*k*.09; print('NEB blurred',round(time.time()-t0,1))
# sparkling stars of every size, coloured by the gas around them, and a far field of faint ones
S=np.concatenate(big); l=out.sum(2,keepdims=True)/3; out=out/(1+l*.8); mx=out.mean(2,keepdims=True); out=np.maximum(mx+(out-mx)*1.35,0); S=S[g.permutation(len(S))[:14000]]; m=5000; far=np.c_[g.uniform(8,W-8,m),H*(1-np.sqrt(g.random(m))*.97),np.clip(HU[g.choice([1,6,5,2],m)]*.5+.5,0,1),np.minimum(g.pareto(1.5,m)*2.2,60)]; S=np.r_[S,far]
for u,v,cr,cg,cb,f in S:
    s=.7+.36*np.log1p(f/12)*g.uniform(.6,1.5); r=int(s*4)+1; i,j=int(u),int(v)
    if i<r or j<r or i>=W-r-1 or j>=H-r-1: continue
    q=np.arange(-r,r+1); d=((q-(u-i))[None]**2+(q-(v-j))[:,None]**2); a=np.exp(-d/(2*s*s))*min(.16+f*.03,2.6); c=np.array([cr,cg,cb])*.85+.15; out[j-r:j+r+1,i-r:i+r+1]+=(a[...,None]*c).astype('f')
v=np.linspace(0,1,H)[:,None,None]; u=np.linspace(-1,1,W)[None,:,None]
out*=1-.55*np.exp(-(v/.012)**2); out+=np.array([.16,.045,.62])*(1.0*np.exp(-(v/.035))*np.exp(-(u/.42)**2)+.09*np.exp(-v/.11)*np.exp(-(u/.75)**2)); out+=np.array([.0008,.0010,.0032])
np.save('sky.npy',out.astype('f2')); im=bpy.data.images.new('s',W,H,float_buffer=True); a=np.ones((H,W,4),'f'); a[...,:3]=out; im.pixels.foreach_set(a.ravel()); im.file_format='OPEN_EXR'; im.filepath_raw=__import__('os').getcwd()+'/sky.exr'; im.save()
b=1-np.exp(-out[::2,::2]*1.25); b=np.where(b<.0031,b*12.92,1.055*b**(1/2.4)-.055); p=bpy.data.images.new('p',W//2,H//2); a=np.ones((H//2,W//2,4),'f'); a[...,:3]=b; p.pixels.foreach_set(a.ravel()); p.file_format='JPEG'; p.save(filepath='sky.jpg'); print('NEB done',round(time.time()-t0,1))

"""Adds a crescent moon, comet, bright star, lit clouds and afterglow to the nebula."""
import bpy, numpy as np, time
t0=time.time(); o=np.load('sky.npy').astype('f'); H,W,_=o.shape; deg=W/160.; az=((np.arange(W)+.5)/deg-80.).astype('f')[None]; el=((np.arange(H)+.5)/deg).astype('f')[:,None]; rng=np.random.default_rng(4)
m=o.mean(2,keepdims=True); o=np.maximum(m+(o-m)*1.4,0); m=o.mean(2,keepdims=True); o=o*(np.minimum(m,1.6)/.55)**.36*.62        # deeper blacks, richer colour
sm=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def field(n,p,seed,cut=240):
    r=np.random.default_rng(seed); f=np.fft.rfft2(r.standard_normal((n,n))); k=np.hypot(np.fft.fftfreq(n)[:,None],np.fft.rfftfreq(n)[None])*n; k[0,0]=1; f*=k**-p*np.exp(-(k/cut)**2); f[0,0]=0; a=np.fft.irfft2(f,(n,n)); return (a/a.std()).astype('f')
N=2048; fa,fb=field(N,1.75,31),field(N,1.5,12)
def samp(a,x,y): u,v=x%1*N,y%1*N; i,j=u.astype(int)%N,v.astype(int)%N; fu,fv=(u%1).astype('f'),(v%1).astype('f'); i1,j1=(i+1)%N,(j+1)%N; return (a[j,i]*(1-fu)+a[j,i1]*fu)*(1-fv)+(a[j1,i]*(1-fu)+a[j1,i1]*fu)*fv
sun=13.; near=np.exp(-((az-sun)/24)**2)
# afterglow along the horizon, pushing back the violet
o*=(1-.97*np.exp(-((az-sun)/27)**2)*np.exp(-(el/9.)**2))[...,None]
g=lambda c,s,wa,we:np.array(c,'f')*(s*np.exp(-((az-sun)/wa)**2)*np.exp(-(el/we)**1.15))[...,None]
o+=g((1.,.36,.012),1.7,8,1.2)+g((1.,.17,.004),1.0,20,2.5)+g((1.,.09,.085),.30,30,5.5)+g((.42,.1,.8),.09,54,9)
print('NEB glow',round(time.time()-t0,1))
# clouds on a sheet lower than the stars: they shrink and flatten towards the horizon, and catch the glow from below
def clouds(o,scale,seedx,cover,lo,hi,op,stretch):
    d=1/np.tan(np.radians(el+3.2)); x=np.tan(np.radians(az*.8))*.9*d**.72*scale*stretch+seedx; y=d*scale*.8+seedx*2.3; x=np.broadcast_to(x,(H,W)); y=np.broadcast_to(y,(H,W)); n=samp(fa,x,y)*.62+samp(fb,x*2.7+.3,y*2.7)*.27+samp(fb,x*7.1,y*7.1+.4)*.11
    x2=x-(az-sun)*.00035*scale*6; y2=y+.018*scale*3; n2=samp(fa,x2,y2)*.62+samp(fb,x2*2.7+.3,y2*2.7)*.27+samp(fb,x2*7.1,y2*7.1+.4)*.11
    mask=sm(el,lo,lo+3)*(1-sm(el,hi*.55,hi))*np.clip(.3+.95*sm(np.abs(az-2),9,34)+.45*near*np.exp(-(el/7)**2),0,1.15); a=sm(n+(mask-1)*1.5,cover,cover+1.15)*np.minimum(mask*1.3,1); edge=1-sm(a,.25,1.); lit=np.clip((n-n2)*3.4+.10+.5*edge+.12*samp(fb,x*5.3+.7,y*5.3),0,1)**1.3
    warm=near*np.exp(-el/13.); c=np.array([.15,.035,.26],'f')*.2+lit[...,None]*(np.array([1.,.36,.15],'f')*(1.75*warm+.05)[...,None]+np.array([.86,.24,.5],'f')*(.62*np.exp(-el/19)*np.exp(-((az-sun)/58)**2)+.05)[...,None]); a=(a*op)[...,None]; return o*(1-a)+c*a
o=clouds(o,.11,.17,.15,1.2,31,.9,.75); o=clouds(o,.2,.63,.62,2.5,24,.85,1.); print('NEB clouds',round(time.time()-t0,1))
def local(a0,e0,r):
    j0,j1=max(0,int((e0-r)*deg)),min(H,int((e0+r)*deg)); i0,i1=int((a0+80-r/np.cos(np.radians(e0)))*deg),int((a0+80+r/np.cos(np.radians(e0)))*deg); s=(slice(j0,j1),slice(max(i0,0),min(i1,W))); return s,(az[:,s[1]]-a0)*np.cos(np.radians(el[s[0]])),el[s[0]]-e0
# crescent moon, its bright edge turned to the glow
s,x,y=local(-26.5,30.5,16); R=1.75; r=np.hypot(x,y); disc=sm(-r,-R,-R+.06); L=np.array([.80,-.60]); zc=np.sqrt(np.clip(1-(r/R)**2,0,1)); nl=(x*L[0]+y*L[1])/R*.87-zc*.5; tex=.82+.16*np.clip(samp(fa,x*.05+.4,y*.05+.1),-2,2)*.6; lit=sm(nl,.0,.2)*(.75+.5*np.clip(nl,0,1))*tex
c=np.array([1.,.965,.9],'f')*(lit*2.5)[...,None]+np.array([.05,.06,.11],'f')*(.05*tex)[...,None]; q=o[s]; q=q*(1-disc[...,None])+c*disc[...,None]; q+=np.array([.62,.72,1.],'f')*(((.11*np.exp(-np.hypot(x-.9,y+.7)/1.2))+.022*np.exp(-r/3.6))*(1-sm(r,8,15.5)))[...,None]; o[s]=q
# comet: glowing head, a broad dust tail that curves, and a thin blue one
s,x,y=local(21.,24.,25); th=np.radians(47); t=x*np.cos(th)+y*np.sin(th); c_=-x*np.sin(th)+y*np.cos(th); T=np.clip(t,0,None); cv=c_-.0065*T**2; w=.17+.085*T
streak=1+.34*samp(fb,np.broadcast_to(cv/w*.055+.2,t.shape),np.broadcast_to(T*.0032+.5,t.shape))+.1*samp(fb,np.broadcast_to(cv/w*.2,t.shape),np.broadcast_to(T*.02,t.shape)); dust=(.6*np.exp(-(cv/w)**2)+.55*np.exp(-(cv/w/.42)**2))*np.exp(-T/6.2)*sm(t,-.22,.35)*np.clip(streak,.2,2)*(1-sm(T,9,23)); ion=np.exp(-((c_+.055*T)/(.06+.018*T))**2)*np.exp(-T/11)*sm(t,-.1,.3)*(1-sm(T,16,25)); r=np.hypot(x,y)
o[s]+=np.array([.86,.92,1.],'f')*(1.1*dust)[...,None]+np.array([.35,.62,1.],'f')*(.5*ion+.55*np.exp(-r/1.2)+.07*np.exp(-r/3.5))[...,None]+np.array([1.,.98,.94],'f')*(6*np.exp(-(r/.3)**2)+2.*np.exp(-r/.5))[...,None]
# one bright star
s,x,y=local(-6.5,40.,8); r=np.hypot(x,y); sp=lambda a,l,k:k*np.exp(-np.abs(x*np.cos(a)+y*np.sin(a))/l)*np.exp(-((-x*np.sin(a)+y*np.cos(a))/.032)**2)
o[s]+=np.array([.82,.91,1.],'f')*(4*np.exp(-(r/.12)**2)+.75*np.exp(-r/.24)+(.12*np.exp(-r/1.1))*(1-sm(r,4,7.8))+sp(np.pi/2,.85,1.5)+sp(0,.85,1.5)+sp(np.pi/4,.36,.7)+sp(-np.pi/4,.36,.7))[...,None]
# the website and the bake both read this: fourth roots in 8 bits, 12 the brightest
import os
W2,H2=4096,2048; im=bpy.data.images.new('s',W,H,float_buffer=True); a=np.ones((H,W,4),'f'); a[...,:3]=o; im.pixels.foreach_set(a.ravel()); im.scale(W2,H2); a=np.empty(W2*H2*4,'f'); im.pixels.foreach_get(a); a=a.reshape(H2,W2,4); a[...,:3]=np.clip((np.clip(a[...,:3],0,12)/12)**.25+(rng.random((H2,W2,3))-.5)/255,0,1)
p=bpy.data.images.new('p',W2,H2); p.colorspace_settings.name='Non-Color'; p.pixels.foreach_set(a.ravel()); p.file_format='WEBP'; p.save(filepath=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','world','nebula.webp'),quality=90); print('NEB done',round(time.time()-t0,1))

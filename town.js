// Draws the town that blender/bake.py wrote into world/, one folder for each zone (street, square, quay and four shops): real Cycles light, scanned surfaces, reflections and Blender's own colour table.
import * as T from 'three';
import {EffectComposer} from './lib/postprocessing/EffectComposer.js';
import {RenderPass} from './lib/postprocessing/RenderPass.js';
import {ShaderPass} from './lib/postprocessing/ShaderPass.js';
import {UnrealBloomPass} from './lib/postprocessing/UnrealBloomPass.js';
import {Reflector} from './lib/objects/Reflector.js';

const NOISE=`
float h3(vec3 p){p=fract(p*.3183099+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
uniform sampler3D cells;float n3(vec3 p){vec3 i=floor(p),f=p-i;return texture(cells,(i+f*f*(3.-2.*f)+.5)/64.).r;}
float fbm(vec3 p){float s=0.,a=.5;for(int i=0;i<4;i++){s+=a*n3(p);p=p*2.03+9.1;a*=.5;}return s*1.066;}
vec3 g3(vec3 p){return vec3(h3(p),h3(p+31.7),h3(p+57.3))*2.-1.;}
float gn(vec3 p){vec3 i=floor(p),f=fract(p),u=f*f*f*(f*(f*6.-15.)+10.);
#define GC(a,b,c) dot(g3(i+vec3(a,b,c)),f-vec3(a,b,c))
return mix(mix(mix(GC(0,0,0),GC(1,0,0),u.x),mix(GC(0,1,0),GC(1,1,0),u.x),u.y),mix(mix(GC(0,0,1),GC(1,0,1),u.x),mix(GC(0,1,1),GC(1,1,1),u.x),u.y),u.z);}
float gbm(vec3 p,float r){float s=0.,a=1.,t=0.;for(int i=0;i<6;i++){s+=a*gn(p);t+=a;p=p*2.+3.7;a*=r;}return .5+.5*s/t;}
float ramp(float x,float a,float A,float b,float B){return mix(A,B,clamp((x-a)/(b-a),0.,1.));}`;
// h3 for whole numbers, ready made: the graphics chip blends it, which is far quicker than working out eight corners for each octave
const cells=()=>{const n=64,d=new Uint16Array(n**3),R=Math.fround,fr=x=>R(x-Math.floor(x)),c=Float32Array.from({length:n},(_,i)=>R(fr(R(R((i+16)%n-16)*R(.3183099)+R(.1)))*17));
 for(let z=0;z<n;z++)for(let y=0;y<n;y++)for(let x=0;x<n;x++)d[x+n*(y+n*z)]=T.DataUtils.toHalfFloat(fr(R(R(R(c[x]*c[y])*c[z])*R(R(c[x]+c[y])+c[z]))));
 return Object.assign(new T.Data3DTexture(d,n,n,n),{format:T.RedFormat,type:T.HalfFloatType,minFilter:T.LinearFilter,magFilter:T.LinearFilter,wrapS:T.RepeatWrapping,wrapT:T.RepeatWrapping,wrapR:T.RepeatWrapping,needsUpdate:true})};
// Moving things (the boat, the people) are lit where they were baked: their shader sees them, and the camera, as if they had stayed put.
const STILL='#ifdef MOVE\nuniform vec3 eye;\n#define cameraPosition eye\n#endif\n';
const VERT=`
uniform vec4 uvT;varying vec3 w,ng;varying vec2 u;
#ifdef ATLAS
attribute vec2 l;varying vec2 lu;
#endif
#ifdef EXTRA
attribute vec4 x;varying vec3 ex;
#endif
#ifdef MOVE
uniform mat4 rest;
#endif
void main(){vec4 p=modelMatrix*vec4(position,1.);w=p.xyz;ng=normal;u=uv*uvT.zw+uvT.xy;
#ifdef MOVE
w=(rest*vec4(position,1.)).xyz;
#endif
#ifdef ATLAS
lu=l;
#endif
#ifdef EXTRA
ex=x.rgb;
#endif
gl_Position=projectionMatrix*viewMatrix*p;}`;
// Everything lit: surface first, then baked light, then what shines on it.
const LIT=STILL+`uniform vec3 haze;
varying vec3 w,ng;varying vec2 u;uniform vec3 tint;uniform float size,time;uniform vec2 roughR,sv;uniform float nor,stain,base,wet,metal;
uniform sampler2D map,normalMap,roughMap,env,light;uniform vec3 boxA,boxB,probe;uniform vec4 lp[NL];uniform vec4 lc[NL];uniform vec4 ld[NL];uniform vec4 moon;
#ifdef ATLAS
varying vec2 lu;
#endif
#ifdef EXTRA
varying vec3 ex;
#endif
#ifdef GROUND
uniform sampler2D mirror;uniform mat4 mirrorM;
#endif
${NOISE}
vec3 bump(vec3 N,vec2 uv,vec3 m){vec3 a=dFdx(w),b=dFdy(w);vec2 s=dFdx(uv),t=dFdy(uv);vec3 p=cross(b,N),q=cross(N,a);vec3 X=p*s.x+q*t.x,Y=p*s.y+q*t.y;float d=max(dot(X,X),dot(Y,Y));if(d<1e-20)return N;return normalize((X*m.x+Y*m.y)*inversesqrt(d)+N*m.z);}
vec3 look(vec3 r,float lod){vec3 a=(boxA-w)/r,b=(boxB-w)/r,f=max(a,b);float k=max(min(min(f.x,f.y),f.z),0.);vec3 d=normalize(w+r*k-probe);
 return textureLod(env,vec2(.5+atan(d.x,-d.z)*.1591549,asin(clamp(d.y,-1.,1.))*.3183099+.5),lod).rgb;}
void main(){
 vec3 N=normalize(ng),V=normalize(cameraPosition-w);
#ifdef TWOSIDED
 if(!gl_FrontFacing)N=-N;
#endif
 vec3 G=N,A=vec3(.5);float ro=.6,me=metal,shine=1.;vec3 P=vec3(w.x,-w.z,w.y);
#ifdef SCAN
 vec2 q=u/size;A=texture2D(map,q).rgb;A=mix(vec3(max(A.r,max(A.g,A.b))),A,sv.x)*sv.y*tint;
 A*=ramp(fbm(P*.55),.3,1.-stain,.7,1.);if(base>0.)A*=ramp(P.z-fbm(P*2.2)*1.6,0.,1.-base,.9,1.);
 ro=mix(roughR.x,roughR.y,texture2D(roughMap,q).g);if(wet>0.)ro*=ramp(fbm(P*.7),.35,1.-wet,.62,1.);
 vec3 m=texture2D(normalMap,q).xyz*2.-1.;m.xy*=nor;N=bump(N,q,m);
#endif
#ifdef PAINT
 A=tint*ramp(fbm(P*3.5),.3,1.-stain,.7,1.);ro=roughR.x+(fbm(P*9.)-.5)*.3;
#endif
#ifdef MODEL
 A=tint;ro=roughR.x;
#ifdef MAP
 vec4 tx=texture2D(map,u);A*=tx.rgb;
#ifdef MASK
 if(tx.a<.5)discard;
#endif
#endif
#ifdef ARM
 vec3 am=texture2D(roughMap,u).rgb;ro*=am.g;me*=am.b;
#endif
#ifdef NOR
 N=bump(N,u,texture2D(normalMap,u).xyz*2.-1.);
#endif
#endif
#ifdef SIGN
 float ink=texture2D(map,u).a;if(ink<.01)discard;
#endif
#ifdef POSTER
 A=texture2D(map,u).rgb*ramp(fbm(P*3.),.3,.86,.7,1.);ro=.75;
#endif
#ifdef PRINT
 A=texture2D(map,u).rgb;ro=roughR.x;
#endif
#ifdef BOOKS
 vec2 f=(fract(u)-.02)/.96,sd=floor(u);float r0=h3(vec3(sd,1.7)),r1=h3(vec3(sd,5.3)),r2=h3(vec3(sd,9.1)),aa=fwidth(f.y)*.7;
 #define BAND(p,h) smoothstep(h+aa,h-aa*.2,abs(f.y-p))
 float bd=max(max(BAND(.07,.012),BAND(.1,.005)),max(max(BAND(.3,.008),BAND(.62,.008)),max(BAND(.88,.005),BAND(.92,.012))));
 float ins=step(abs(f.y-.74),.075)*step(abs(f.x-.5),.4),tx=ins*smoothstep(.5,.58,n3(vec3(u.x*16.,u.y*46.,2.)))*(1.-smoothstep(.01,.05,aa))+ins*.3*smoothstep(.01,.05,aa);
 A=ex*ex*ramp(fbm(P*38.),.25,.55,.75,1.);A=mix(A,mix(vec3(.09,.012,.01),vec3(.012,.02,.03),r1),ins*step(.55,r0));float gold=max(bd,tx)*step(.25,r2);A=mix(A,vec3(.8,.5,.16),gold);me=gold*.8;ro=mix(.55,.32,gold);
#endif
#ifdef MARBLE
 vec3 q=P*vec3(1,1,.55);q+=vec3(gbm(P*2.2,.5),gbm(P*2.2+17.,.5),gbm(P*2.2+43.,.5))*.9;float v=abs(gbm(q*2.6,.55)-.5);A=mix(mix(vec3(.5,.46,.40),vec3(.68,.64,.57),fbm(P*1.8)),vec3(.17,.14,.12),v<.035?mix(1.,.25,v/.035):ramp(v,.035,.25,.11,0.));ro=.22+.2*fbm(P*7.);
#endif
#ifdef CURTAIN
 A=mix(vec3(.5,.14,.08),vec3(.6,.46,.28),fbm(P*1.1));ro=.95;shine=0.;
#endif
#ifdef WALLPAPER
 A=mix(vec3(.42,.27,.14),vec3(.52,.37,.2),.5+.5*sin(u.x*44.+3.*fbm(P*4.)));ro=.9;
#endif
 float pud=0.;
#ifdef GROUND
 pud=smoothstep(.62,.69,fbm(vec3(P.xy*.55,3.)))*PUDDLE;N=normalize(mix(N,G,pud*.93));ro=mix(max(ro,.12),.03,pud);A*=mix(1.,.45,pud);
#endif
 ro=clamp(ro,.03,1.);
#ifndef GROUND
 {vec3 a=dFdx(N),b=dFdy(N);ro=pow(min(1.,ro*ro*ro*ro+min(.5*(dot(a,a)+dot(b,b)),.18)),.25);} // rougher where bumps are finer than a pixel, so highlights don't sparkle
#endif
#ifdef VERTEX
 vec3 L=ex;
#endif
#ifdef ATLAS
 vec3 L=texture2D(light,lu).rgb;
#endif
 L*=L;L*=L*LMAX;float ll=dot(L,vec3(.3,.6,.1));
 // the lamps again, only to shape bumps and highlights; the baked light decides how much gets through
 float sg=.012,sb=.012,k=(ro+1.)*(ro+1.)/8.,a2=max(ro*ro*ro*ro,2e-5),nv=max(dot(N,V),.02);vec3 F0=mix(vec3(.04),A,me),sp=vec3(0.);
 for(int i=0;i<NL;i++){vec3 d=lp[i].xyz-w;float r=dot(d,d);vec3 l=d*inversesqrt(r);float e=lp[i].w/(r+.02);if(e<.003)continue;if(ld[i].w>-1.)e*=smoothstep(ld[i].w,ld[i].w+.9*(1.-ld[i].w),dot(-l,ld[i].xyz));float g=max(dot(G,l),0.),b=max(dot(N,l),0.);sg+=e*g*lc[i].w;sb+=e*b;if(e*b<.0005)continue;
  vec3 h=normalize(l+V);float nh=max(dot(N,h),0.),q=nh*nh*(a2-1.)+1.;sp+=lc[i].rgb*(e*b*min(a2/(12.566*q*q)/((b*(1.-k)+k)*(nv*(1.-k)+k)),60.))*(F0+(1.-F0)*pow(1.-max(dot(h,V),0.),5.));}
 sp*=clamp(ll/(sg*.32+.02),0.,1.);
 vec3 ml=vec3(.52,.68,1.),mb;float mo;{vec3 l=moon.xyz;
#ifdef GROUND
 l=normalize(mix(l,vec3(.1836,.5262,-.8294),smoothstep(-52.,-42.5,w.z))); // the street's moon, fading into the square's
#endif
 float g=max(dot(G,l),0.),b=max(dot(N,l),0.);mo=smoothstep(.2,.85,(L.b-L.r*.37)*1.235/(.477*g+.012))*moon.w;L=max(L-ml*mo*.477*g,L*.08);mb=ml*mo*.477*b;vec3 h=normalize(l+V);float nh=max(dot(N,h),0.),q=nh*nh*(a2-1.)+1.;sp+=ml*mo*1.5*b*min(a2/(12.566*q*q)/((b*(1.-k)+k)*(nv*(1.-k)+k)),40.)*(F0+(1.-F0)*pow(1.-max(dot(h,V),0.),5.));}
 L=L*clamp(sb/sg,.12,2.4)+mb;
 vec3 c=A*(1.-me)*L+sp*shine;
 // surroundings
 vec2 ab;{vec4 r=ro*vec4(-1,-.0275,-.572,.022)+vec4(1,.0425,1.04,-.04);float a=min(r.x*r.x,exp2(-9.28*nv))*r.x+r.y;ab=vec2(-1.04,1.04)*a+r.zw;}
 vec3 spec=(F0*ab.x+ab.y)*shine;vec3 rf=reflect(-V,N);
#ifdef GROUND
 vec4 mu=mirrorM*vec4(w,1.);vec2 off=(N-G).xz*vec2(.10,-.10)*(1.-pud*.7);vec2 mv=mu.xy/mu.w+off/(1.+.25*mu.w);
 vec3 e=vec3(0.);float lod=pud>.5?.0:1.4+ro*4.;for(int i=-1;i<=1;i++)e+=textureLod(mirror,clamp(mv+vec2(0.,float(i)*.012*(1.-pud)),.002,.998),lod).rgb;c+=e/3.*spec;
#else
 c+=look(rf,ro*7.)*spec*clamp(.18+ll*3.,0.,1.);
#endif

#ifndef HILL
 float dist=distance(w,cameraPosition);c=mix(c,haze,clamp((dist-6.)/260.,0.,1.)*.55);
#endif
 gl_FragColor=vec4(min(c,vec3(60.)),1.);
#ifdef SIGN
 gl_FragColor.a=ink;
#endif
}`;
// Things that make their own light, and glass.
const GLOW=STILL+`uniform vec3 haze;varying vec3 w,ng;varying vec2 u;uniform vec3 tint;uniform float time;${NOISE}
void main(){vec3 c=tint;float a=1.;vec3 P=vec3(w.x,-w.z,w.y);
#ifdef EMBERS
 float n=fbm(P*14.+vec3(0.,0.,-time*.12));c=(n<.6?mix(vec3(0.),vec3(1.,.16,.02),smoothstep(.42,.6,n)):mix(vec3(1.,.16,.02),vec3(1.,.5,.12),smoothstep(.6,.75,n)))*7.*(.8+.3*sin(time*2.3+n*20.))+vec3(.012,.006,.003);
#endif
#ifdef FIRE
 vec3 V=normalize(cameraPosition-w);float f=abs(dot(normalize(ng),V)),v=u.y;c=mix(mix(vec3(1.,.5,.14),vec3(1.,.28,.04),smoothstep(0.,.5,v)),vec3(.8,.08,.01),smoothstep(.5,1.,v))*4.5;
 a=smoothstep(.1,.85,f)*mix(.85,0.,smoothstep(.1,1.,v))*(.55+.75*n3(vec3(P.xy*14.,P.z*9.-time*4.5)));c*=a;
#endif
#ifdef STAINED
 vec2 g=u*5.5,i=floor(g),f=fract(g);float d1=9.,d2=9.;vec2 id;for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++){vec2 o=vec2(x,y),h=vec2(h3(vec3(i+o,1.)),h3(vec3(i+o,7.)));float d=length(o+h-f);if(d<d1){d2=d1;d1=d;id=i+o;}else if(d<d2)d2=d;}float r=h3(vec3(id,3.));
 c=r<.3?vec3(1.,.5,.16):r<.5?vec3(.9,.2,.06):r<.68?vec3(1.,.62,.26):r<.82?vec3(.12,.28,.6):vec3(1.,.5,.18);c*=mix(.06,1.,smoothstep(.02,.07,d2-d1))*(.7+1.5*fbm(P*.8));
#endif
 float dist=distance(w,cameraPosition);c=mix(c,haze*a,clamp((dist-6.)/260.,0.,1.)*.55);gl_FragColor=vec4(c,a);}`;
const GLASS=STILL+`varying vec3 w,ng;uniform float time;uniform vec4 lp[NL],lc[NL];uniform sampler2D env;uniform vec3 boxA,boxB,probe;${NOISE}
void main(){vec3 N=normalize(ng),V=normalize(cameraPosition-w);if(dot(N,V)<0.)N=-N;vec3 P=w*2.6;
#ifdef WATER
 vec3 Q=vec3(w.xz*9.,0.),R=vec3(w.xz*21.,3.);Q.z+=time*1.3;R.z-=time*2.1;N=normalize(N+(vec3(n3(Q),.5,n3(Q+7.))-.5)*.3+(vec3(n3(R),.5,n3(R+7.))-.5)*.16);
#else
 N=normalize(N+(vec3(n3(P),n3(P+5.),n3(P+9.))-.5)*.05);
#endif

 float f=.04+.96*pow(1.-max(dot(N,V),0.),5.);vec3 r=reflect(-V,N),a=(boxA-w)/r,b=(boxB-w)/r,m=max(a,b);vec3 d=normalize(w+r*max(min(min(m.x,m.y),m.z),0.)-probe);
 gl_FragColor=vec4(textureLod(env,vec2(.5+atan(d.x,-d.z)*.1591549,asin(clamp(d.y,-1.,1.))*.3183099+.5),.6).rgb*f*1.6,f+.05*(1.-f));for(int i=0;i<NL;i++)gl_FragColor.rgb+=lc[i].rgb*.05/(.05+dot(w-lp[i].xyz,w-lp[i].xyz)*9.)*step(distance(w,lp[i].xyz),.4)*.8;}`;
// Still water: the mirror, bent by slow ripples, stronger towards the horizon.
const LAKE=`varying vec3 w;uniform sampler2D mirror;uniform mat4 mirrorM;uniform float time;uniform vec4 boat;uniform float way;${NOISE}
void main(){vec3 V=cameraPosition-w;float d=length(V);V/=d;float e=.35,far=1./(1.+d*.02);vec2 p=w.xz*vec2(1.,1.7),t=vec2(time*.16,time*.11);
 #define WAVE(q) (n3(vec3(q*.9+t,time*.12))+.45*n3(vec3(q*2.3-t*1.7,time*.2))+.2*n3(vec3(q*5.1+t*2.,time*.35)))
 float h=WAVE(p);vec2 g=vec2(WAVE(p+vec2(e,0.))-h,WAVE(p+vec2(0.,e))-h)*far;
 {vec2 q=w.xz-boat.xy;float a=-dot(q,boat.zw),b=dot(q,vec2(-boat.w,boat.z)),k=abs(b)-a*.32-.35;g+=vec2(-boat.w,boat.z)*sign(b)*sin(k*7.-time*3.)*exp(-k*k*2.2)*smoothstep(-1.,.6,a)*exp(-max(a,0.)*.11)*way*.5;} // the wake behind the boat
 vec4 m=mirrorM*vec4(w,1.);vec2 u=m.xy/m.w+g*vec2(.035,.06);
 float f=.035+.965*pow(1.-clamp(V.y+g.y*.25,0.,1.),5.);vec3 c=(textureLod(mirror,clamp(u,.002,.998),1.).rgb*.6+textureLod(mirror,clamp(u+g*.02,.002,.998),2.6).rgb*.4)*min(1.,f*1.25+.10)+vec3(.0016,.002,.006);gl_FragColor=vec4(c,1.);}`;
const SKY=`varying vec3 w;uniform sampler2D map,galaxy;uniform vec3 dir;uniform float dawn,time;${NOISE}
void main(){vec3 d=normalize(w-cameraPosition);vec2 q=vec2(.5+atan(d.x,-d.z)*.1591549,((asin(clamp(d.y,-1.,1.))*.3183099+.5)*2048.-1000.)/1048.);vec3 c=textureLod(map,vec2(q.x,clamp(q.y,.002,.998)),0.).rgb;c*=c;c*=c*LMAX/4.;
 c=mix(vec3(.03,.05,.09),c,.45);vec3 X=normalize(cross(vec3(0,1,0),dir)),Y=cross(dir,X);vec2 m=vec2(dot(d,X),dot(d,Y))/.01444;float r=length(m);vec3 s=vec3(m,sqrt(max(0.,1.-r*r)));
 if(dot(d,dir)>0.)c=mix(c,mix(vec3(.42,.46,.54),vec3(1.,.97,.9),smoothstep(.36,.6,fbm(s*1.6+2.)))*2.6,smoothstep(1.03,.96,r)*(1.-dawn));
 c=mix(c,c*.3+vec3(.030,.010,.055)*exp(-max(asin(clamp(d.y,-1.,1.))*57.29578,0.)/22.),dawn);
 if(d.z>-.2){float az=atan(-d.x,d.z)*57.29578, // the galaxy hangs over the lake, behind the start of the street
  el=asin(clamp(d.y,-1.,1.))*57.29578;vec2 g=vec2(az/160.+.5,el/80.);vec3 q=textureLod(galaxy,clamp(g,.001,.999),0.).rgb;q*=q;q*=q*7.8;
  float l=0.;for(int i=0;i<4;i++){vec2 o=vec2(i<2?float(i*2-1):0.,i<2?0.:float(i*2-5))*vec2(5./4096.,5./2048.);vec3 n=textureLod(galaxy,g+o,0.).rgb;n*=n;n*=n*7.8;l+=dot(n,vec3(.25));}l=dot(q,vec3(1.))-l;float k=h3(vec3(floor(g*vec2(520.,260.)),4.));q*=1.+.55*sin(time*(1.2+2.6*k)+k*40.)*smoothstep(.25,1.4,l)*step(el,75.); // stars twinkle, gas does not
  c=mix(c,q,smoothstep(80.,50.,abs(az))*smoothstep(80.,60.,el));}gl_FragColor=vec4(c,1.);}`;

// small local servers drop a file now and then, so ask again before giving up
const retry=f=>async(...a)=>{for(let i=0;;i++)try{return await f(...a)}catch(e){if(i===4)throw e;await new Promise(r=>setTimeout(r,150*2**i))}};
const bytes=retry(async(u,got)=>{const r=await fetch(u);if(!r.ok)throw Error(u);const n=+r.headers.get('content-length')||0,rd=r.body.getReader(),out=[];for(;;){const{done,value}=await rd.read();if(done)break;out.push(value);got(value.length,n)}
 const b=new Blob(out),h=new Uint8Array(await b.slice(0,2).arrayBuffer());return h[0]===31&&h[1]===139?new Response(b.stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer():b.arrayBuffer()});
// shapes are stored as steps from one number to the next, low bytes first, which packs smaller (see steps() in bake.py)
const unpack=(bin,C,off,n,k)=>{const z=C.BYTES_PER_ELEMENT,N=n*k,s=new Uint8Array(bin,off,N*z),out=new C(N);for(let c=0;c<k;c++)for(let i=0,v=0,j=c,q=c*n;i<n;i++,j+=k,q++){let d=s[q];if(z>1)d|=s[q+N]<<8;if(z>2)d|=s[q+2*N]<<16|s[q+3*N]<<24;out[j]=v=(v+d)|0}return out};
const picture=retry((u,srgb,o={})=>new Promise((y,n)=>new T.TextureLoader().load('./world/'+u,t=>{Object.assign(t,{colorSpace:srgb?T.SRGBColorSpace:T.NoColorSpace,...o});y(t)},undefined,()=>n(Error(u)))));

/* ---------- shopfronts: new gilt letters and paint for a shop its reader has renamed ---------- */
function signs(G,material){const golds=G.children.filter(m=>m.name==='gilt'&&m.material.uniforms?.map&&'VERTEX'in m.material.defines).map(m=>({g:m.geometry,m,ix:m.geometry.index.array.slice()})),made={},PAINT={history:'oxblood',land:'green',ai:'navy',projects:'plum'};
 // the modelled letters of a shop: over the window, and on the two faces of the hanging board. a runs along the front, b in from the street, y up
 const places=({side,y:at,w})=>{const p=(a,b,y)=>new T.Vector3(side*(4+b),y,side*a-at),A=new T.Vector3(0,0,side),B=new T.Vector3(side,0,0),neg=v=>v.clone().negate();
  return[{has:(a,b,y)=>b>-.11&&b<-.055&&y>3.2&&y<3.6&&a>.45&&a<w-.45,on:p(w/2,0,0),run:A,out:neg(B),mid:3.443,wide:w-1.15,cap:.206,up:1,space:.2,deep:[-.064,-.0875,5],at:(d,y)=>p(w/2,d,y)},
   ...[1,-1].map(f=>({has:(a,b,y)=>Math.abs(a-(w-.1)-f*.036)<.008&&b>-1.28&&b<-.34&&y>3.78&&y<4.32,on:p(0,-.81,0),run:f>0?B:neg(B),out:f>0?A:neg(A),mid:4.18,wide:.8,cap:.115,deep:[f*.033,f*.039,3],at:(d,y)=>p(w-.1+d,-.81,y)}))]};
 const scan=(P,{side,y:at})=>{const v=new T.Vector3,got={tris:[],light:[]};for(const q of golds){const pos=q.g.attributes.position,nor=q.g.attributes.normal,x=q.g.attributes.x;for(let i=0;i<q.ix.length;i+=3){v.fromBufferAttribute(pos,q.ix[i]).applyMatrix4(q.m.matrixWorld);if(!P.has(side*(v.z+at),v.x*side-4,v.y))continue;got.tris.push([q,i]);
   for(let j=0;j<3;j++){const k=q.ix[i+j];v.fromBufferAttribute(nor,k);if(v.dot(P.out)<.9)continue;v.fromBufferAttribute(pos,k).applyMatrix4(q.m.matrixWorld);got.light.push([v.clone().sub(P.on).dot(P.run),x.getX(k),x.getY(k),x.getZ(k)])}}}return got};
 function letters(P,old,text,ink){const cap=P.cap,PX=P.up?640:1000,c=document.createElement('canvas'),g=c.getContext('2d'),say=P.up?text.toUpperCase():text;let size=100;const font=()=>{g.font=`400 ${size}px "Libre Baskerville",Baskerville,serif`;try{g.letterSpacing=(P.space||0)*size*.55+'px'}catch{}g.textBaseline='alphabetic'};
  font();size*=cap*PX/g.measureText('H').actualBoundingBoxAscent;font();const room=P.wide*PX,long=g.measureText(say).width;if(long>room){size*=room/long;font()}const h=g.measureText('H').actualBoundingBoxAscent,extra=(P.space||0)*size*.55,W=Math.ceil(g.measureText(say).width-extra),pad=Math.ceil(size*.45);c.width=W+2*pad;c.height=Math.ceil(h+2*pad);font();g.fillStyle='#fff';g.fillText(say,pad,pad+h);
  const map=new T.CanvasTexture(c);map.anisotropy=8;const w=c.width/PX,tall=c.height/PX,N=24,[d0,d1,n]=P.deep,pos=[],nor=[],uv=[],x=[],ix=[];
  // the light that fell on the old letters, read off along the board
  const light=s=>{let near=1e9,r=[.5,.45,.4];for(let q=0;q<2;q++){let k=0,t=[0,0,0];for(const[a,...l]of old.light){const d=Math.abs(a-s);if(!q)near=Math.min(near,d);else if(d<near+.12){k++;l.forEach((v,i)=>t[i]+=v)}}if(q&&k)r=t.map(v=>v/k)}return r},lit=Array.from({length:N+1},(_,i)=>light((i/N-.5)*w));
  // thin layers, back to front, give the letters their thickness
  for(let k=0;k<n;k++){const d=d0+(d1-d0)*k/(n-1),dim=k===n-1?1:.8;for(let i=0;i<=N;i++)for(const v of[0,1]){const q=P.at(d,P.mid+(v-.5)*tall).addScaledVector(P.run,(i/N-.5)*w);pos.push(q.x,q.y,q.z);nor.push(P.out.x,P.out.y,P.out.z);uv.push(i/N,v);x.push(...lit[i].map(l=>l*dim),1)}for(let i=0;i<N;i++){const a=k*(N+1)*2+i*2;ix.push(a,a+2,a+1,a+1,a+2,a+3)}}
  const e=new T.BufferGeometry();for(const[name,a,s]of[['position',pos,3],['normal',nor,3],['uv',uv,2],['x',x,4]])e.setAttribute(name,new T.Float32BufferAttribute(a,s));e.setIndex(ix);
  return material({m:'gilt',kind:2,x:0,uv:[0,0,1,1]}).then(m=>{m.uniforms.map.value=map;m.defines.SIGN=1;if(ink){m.uniforms.tint.value.set(.012,.009,.007);m.uniforms.metal.value=0}m.transparent=true;m.depthWrite=false;const o=new T.Mesh(e,m);o.renderOrder=1;return o})}
 return{/** Paints a shopfront and letters its boards; name null brings back the modelled letters. at is the shop's place in the street, ink asks for dark letters. */
  async sign(id,at,name,paint,ink){const M=made[id]??={places:places(at).map(P=>({P,old:scan(P,at)})),mine:[],turn:0},turn=++M.turn;for(const m of G.children)if(m.name===PAINT[id]&&m.material.uniforms?.tint){m.userData.tint??=m.material.uniforms.tint.value.toArray();m.material.uniforms.tint.value.set(...(paint||m.userData.tint))}
   const fresh=name==null?[]:await Promise.all(M.places.map(({P,old})=>letters(P,old,name,ink)));if(turn!==M.turn)return;for(const o of M.mine){G.remove(o);o.geometry.dispose();o.material.uniforms.map.value.dispose();o.material.dispose()}M.mine=fresh;if(fresh.length)G.add(...fresh);
   for(const{old}of M.places)for(const[q,i]of old.tris){const a=q.g.index.array;for(let j=0;j<3;j++)a[i+j]=name==null?q.ix[i+j]:q.ix[i]}for(const q of golds)q.g.index.needsUpdate=true}}}

export const ZONES=['street','square','quay','history','land','ai','projects'];
export async function load(R,say){
 const S=new T.Scene(),V3=(...a)=>new T.Vector3(...a);let done=0;const tick=n=>{done+=n;say(done)};
 const flat={generateMipmaps:false,minFilter:T.LinearFilter},time={value:0};
 const wrap={wrapS:T.RepeatWrapping,wrapT:T.RepeatWrapping,anisotropy:8},cache={};const tex=(f,srgb)=>cache[f]??=picture('tex/'+f,srgb,wrap);
 // panoramas are stored like the light, as fourth roots, with 60 the brightest
 const half=Uint16Array.from({length:256},(_,i)=>T.DataUtils.toHalfFloat((i/255)**4*60)),pano=async n=>{const im=(await picture(n+'/env.webp',0)).image,c=document.createElement('canvas'),g=c.getContext('2d',{willReadFrequently:true});c.width=im.width;c.height=im.height;g.scale(1,-1);g.drawImage(im,0,-im.height);
  const t=new T.DataTexture(Uint16Array.from(g.getImageData(0,0,c.width,c.height).data,v=>half[v]),c.width,c.height,T.RGBAFormat,T.HalfFloatType);return Object.assign(t,{minFilter:T.LinearMipmapLinearFilter,magFilter:T.LinearFilter,generateMipmaps:true,wrapS:T.RepeatWrapping,needsUpdate:true})};
 const [sky,lut,galaxy]=await Promise.all([picture('sky.webp',0,{...flat,wrapS:T.RepeatWrapping}),picture('lut.png',0,flat),picture('nebula.webp',0,flat)]),dawn={value:0},grain={value:cells()};
 const NL=16,moonDir=V3(.05234,.33459,-.99863).normalize();
 const glassy=new T.Mesh(new T.PlaneGeometry(1,1)),ref=new Reflector(glassy.geometry,{textureWidth:1024,textureHeight:640,multisample:4});ref.rotation.x=-Math.PI/2;const rt=ref.getRenderTarget();Object.assign(rt.texture,{generateMipmaps:true,minFilter:T.LinearMipmapLinearFilter});
 const mirrorM={value:new T.Matrix4()},unref=new T.Matrix4(),posters={},zones={},parts={},boat={value:new T.Vector4(0,0,0,1)},way={value:0},haze={value:V3()};
 // depth first, so each pixel is shaded once
 const early=new T.ShaderMaterial({vertexShader:'void main(){vec4 p=modelMatrix*vec4(position,1.);gl_Position=projectionMatrix*viewMatrix*p;}',fragmentShader:'void main(){gl_FragColor=vec4(0.);}',colorWrite:false});
 const blank=new T.DataTexture(new Uint8Array([255,255,255,255]),1,1);blank.needsUpdate=true;
 async function zone(z){
 const [info,bin,l0,l1,env]=await Promise.all([bytes(`./world/${z}/info.json`,()=>{}).then(b=>JSON.parse(new TextDecoder().decode(b))),bytes(`./world/${z}/mesh.bin.gz`,tick),picture(z+'/light0.webp',0,flat),picture(z+'/light1.webp',0,flat),pano(z)]),{mats}=info,G=new T.Group(),outside=/street|square|quay/.test(z),lamps=info.lights;
 while(lamps.length<NL)lamps.push({p:[0,-99,0],d:[0,-1,0],c:[0,0,0],e:0,cone:0});posters[z]=[];
 const P={env:{value:env},boxA:{value:V3(...info.boxA)},boxB:{value:V3(...info.boxB)},probe:{value:V3(...info.probe)},lp:{value:lamps.map(l=>new T.Vector4(...l.p,l.e/12.566))},lc:{value:lamps.map(l=>new T.Vector4(...l.c,1))},ld:{value:lamps.map(l=>new T.Vector4(...l.d,l.kind==='SPOT'?Math.cos(l.cone/2):-2))},moon:{value:new T.Vector4(...info.sun,outside?1:0)}};
 lamps.forEach((l,i)=>{if(l.e&&l.c[2]<.2)fires.push([l.e/12.566,P.lp.value[i],P.lc.value[i],i])});
 async function material(o){const m=mats[o.m]||{kind:'paint',c:[.1,.1,.1],rough:.6,metal:0,wear:0},D={NL,LMAX:info.lmax.toFixed(1)},U={time,haze,cells:grain,uvT:{value:new T.Vector4(...o.uv)},tint:{value:V3(...(m.tint||m.c||[1,1,1]))}};
  const lit=o.kind<3;if(o.part){D.MOVE=1;U.rest={value:new T.Matrix4()};U.eye={value:V3()}}
  if(o.m==='lake')return new T.ShaderMaterial({uniforms:{time,boat,way,cells:grain,mirror:{value:rt.texture},mirrorM},vertexShader:VERT.replace('uniform vec4 uvT;','const vec4 uvT=vec4(0.,0.,1.,1.);'),fragmentShader:LAKE});
  if(!lit){if(o.m==='glass'||o.m==='water')return new T.ShaderMaterial({uniforms:{...U,...P},defines:o.m==='water'?{...D,WATER:1}:D,vertexShader:VERT,fragmentShader:GLASS,transparent:true,depthWrite:false,side:T.DoubleSide,blending:T.CustomBlending,blendSrc:T.OneFactor,blendDst:T.OneMinusSrcAlphaFactor});
   if(m.kind==='glow')U.tint.value.multiplyScalar(/^room_/.test(o.m)?4:m.k);if(m.kind==='clockface')U.tint.value=V3(1,.74,.42).multiplyScalar(1.15);const fire=m.kind==='fire';D[m.kind.toUpperCase()]=1;return new T.ShaderMaterial({uniforms:U,defines:D,vertexShader:VERT,fragmentShader:GLOW,...(fire?{transparent:true,depthWrite:false,side:T.DoubleSide,blending:T.CustomBlending,blendSrc:T.OneFactor,blendDst:T.OneMinusSrcAlphaFactor}:{side:o.m==='shade'?T.DoubleSide:T.FrontSide})})}
  Object.assign(U,P,{light:{value:o.kind===1?l1:l0},size:{value:m.size||1},roughR:{value:new T.Vector2(...(Array.isArray(m.rough)?m.rough:[m.rough??.6,1]))},sv:{value:new T.Vector2(...(m.hue||[1,1]))},nor:{value:m.nor||0},stain:{value:m.stain??m.wear??0},base:{value:m.base||0},wet:{value:m.wet||0},metal:{value:m.metal||0},map:{value:blank},normalMap:{value:blank},roughMap:{value:blank}});
  D[o.kind===2?'VERTEX':'ATLAS']=1;if(o.x!==undefined)D.EXTRA=1;
  if(o.m==='hill')D.HILL=1;
  const slot=/^poster(\d)$/.exec(o.m);if(slot){D.POSTER=1;posters[z][slot[1]]=U.map}
  else if(['rug','rug_blue','globe','estate'].includes(m.kind)){D.PRINT=1;U.map.value=await tex(m.kind+'.jpg',1);U.roughR.value.x={globe:.28,estate:.75}[m.kind]||.95}
  else D[m.kind.toUpperCase()]=1;
  if(m.kind==='scan')[U.map.value,U.normalMap.value,U.roughMap.value]=await Promise.all([tex(m.diff,1),tex(m.nor_,0),tex(m.rough_,0)]);
  if(m.kind==='model'){if(m.diff){D.MAP=1;U.map.value=await tex(m.diff,1)}if(m.nor){D.NOR=1;U.normalMap.value=await tex(m.nor,0)}if(m.arm){D.ARM=1;U.roughMap.value=await tex(m.arm,0)}if(m.mask)D.MASK=1}
  if(['setts','fans','flags'].includes(o.m)){D.GROUND=1;D.PUDDLE=o.m==='flags'?'.55':'1.';U.mirror={value:rt.texture};U.mirrorM=mirrorM}
  const two=m.kind==='model'||['curtain','iron','brass'].includes(o.m);if(two)D.TWOSIDED=1;return new T.ShaderMaterial({uniforms:U,defines:D,vertexShader:VERT,fragmentShader:LIT,side:two?T.DoubleSide:T.FrontSide})}
 await Promise.all(info.meshes.map(async o=>{const g=new T.BufferGeometry(),n=o.n;
  const put=(name,C,off,stride,size)=>g.setAttribute(name,new T.InterleavedBufferAttribute(new T.InterleavedBuffer(unpack(bin,C,off,n,stride),stride),size,0,true));
  put('position',Uint16Array,o.p,4,3);put('normal',Int8Array,o.nr,4,3);put('uv',Uint16Array,o.u,2,2);if(o.l!==undefined)put('l',Uint16Array,o.l,2,2);if(o.x!==undefined)put('x',Uint8Array,o.x,4,4);
  g.setIndex(new T.BufferAttribute(unpack(bin,o.big?Uint32Array:Uint16Array,o.i,o.tris*3,1),1));g.boundingSphere=new T.Sphere(V3(.5,.5,.5),.87);
  const m=new T.Mesh(g,await material(o));m.position.set(...o.lo);m.scale.setScalar(o.ext);m.name=o.m;m.updateMatrixWorld();m.matrixAutoUpdate=false;if(!m.material.transparent&&m.material.side===T.FrontSide){const d=new T.Mesh(g,early);d.position.copy(m.position);d.scale.copy(m.scale);d.updateMatrixWorld();d.matrixAutoUpdate=false;d.renderOrder=-2;G.add(d)}if(m.material.transparent)m.renderOrder=o.m==='fire'?2:1;G.add(m);
  if(o.part){const U=m.material.uniforms,back=new T.Matrix4(),rest=m.matrix.clone(),twins=G.children.filter(c=>c.geometry===g);U.rest.value.copy(rest);m.onBeforeRender=(r,s,c)=>{U.eye.value.setFromMatrixPosition(c.matrixWorld).applyMatrix4(back);m.material.uniformsNeedUpdate=true};(parts[o.part]??=[]).push(M=>{back.copy(M).invert();for(const t of twins)t.matrix.multiplyMatrices(M,rest)})}}));G.userData.at=V3(...info.boxA).add(V3(...info.boxB)).multiplyScalar(.5);if(z==='street')Object.assign(shopfronts,signs(G,material));return G}
 const fires=[],show=(z,G)=>{zones[z]=G;S.add(G)},shopfronts={},first=ZONES.slice(0,2);await Promise.all(first.map(async z=>show(z,await zone(z))));
 const dome=new T.Mesh(new T.SphereGeometry(700,48,24),new T.ShaderMaterial({uniforms:{map:{value:sky},dir:{value:moonDir},galaxy:{value:galaxy},dawn,time,cells:grain},defines:{LMAX:'12.'},vertexShader:'varying vec3 w;void main(){vec4 p=modelMatrix*vec4(position,1.);w=p.xyz;gl_Position=projectionMatrix*viewMatrix*p;}',fragmentShader:SKY,side:T.BackSide,depthWrite:false}));dome.frustumCulled=false;dome.renderOrder=0;S.add(dome);

 const cam=new T.PerspectiveCamera(50,1,.06,1500);cam.rotation.order='YXZ';R.toneMapping=T.NoToneMapping;
 const comp=new EffectComposer(R,new T.WebGLRenderTarget(4,4,{type:T.HalfFloatType,samples:4}));comp.addPass(new RenderPass(S,cam));const bloom=new UnrealBloomPass(new T.Vector2(4,4),.26,.6,1.1);comp.addPass(bloom);
 // Blender's AgX view, measured as a 48-step cube
 const grade=new ShaderPass({uniforms:{tDiffuse:{value:null},lut:{value:lut},time,gain:{value:1}},vertexShader:'varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}',fragmentShader:`varying vec2 u;uniform sampler2D tDiffuse,lut;uniform float time,gain;vec3 at(vec2 rg,float b){return texture2D(lut,vec2((b*48.+rg.x*47.+.5)/2304.,(rg.y*47.+.5)/48.)).rgb;}
 void main(){vec3 c=clamp((log2(max(texture2D(tDiffuse,u).rgb*gain,vec3(1e-6)))+11.)/16.,0.,1.);float b=c.b*47.,i=min(floor(b),46.);vec3 o=mix(at(c.rg,i),at(c.rg,i+1.),b-i);o+=(fract(sin(dot(gl_FragCoord.xy+fract(time)*61.,vec2(12.99,78.23)))*43758.5)-.5)/200.;gl_FragColor=vec4(o,1.);}`});comp.addPass(grade);
 // the rest of the town follows while the visitor looks round: made ready off to the side, then shown whole
 const queue=ZONES.slice(2),later={};let hurry=()=>{};const pause=()=>new Promise(r=>setTimeout(r));
 for(const z of queue)later[z]=new Promise((y,n)=>later[z+'!']=[y,n]);
 async function rest(){while(queue.length){const z=queue.shift();try{const G=await zone(z),seen=new Set;for(const m of G.children)for(const u of Object.values(m.material.uniforms||{}))if(u.value?.isTexture&&u.value!==rt.texture&&!seen.has(u.value)){seen.add(u.value);R.initTexture(u.value);await pause()}
   R.setRenderTarget(comp.renderTarget1);const made=R.compileAsync(G,cam,S);R.setRenderTarget(null);await made;show(z,G);later[z+'!'][0]()}catch(e){console.error(e);later[z+'!'][1](e)}}}
 return{S,cam,posters,comp,bloom,zones,later,rest,first(z){const i=queue.indexOf(z);if(i>0)queue.unshift(...queue.splice(i,1))},...shopfronts,boat:boat.value,way,move(part,M){for(const f of parts[part]||[])f(M)},
  size(w,h,p,level){cam.aspect=w/h;cam.updateProjectionMatrix();R.setPixelRatio(p);R.setSize(w,h,false);comp.setPixelRatio(p);comp.setSize(w,h);const k=[.62,.5,.35,.25,.2][level];rt.setSize(Math.round(w*k),Math.round(h*k))},
  draw(t){time.value=t;for(const[e,p,c,i]of fires){p.w=e*(1+.13*Math.sin(t*9.1+i)+.1*Math.sin(t*15.7+i*2)+.07*Math.sin(t*23.3));c.w=e/p.w}
   // only what can be seen from here: rooms near by, and the square and the quay unless the visitor is indoors
   const p=cam.position,indoors=Math.abs(p.x)>5.2&&p.z>-41&&p.z<9.5,S1=T.MathUtils.smoothstep,mouth=S1(-p.z,38,47),lake=S1(p.z,10,16);dawn.value=S1(p.z,5,22);haze.value.set(.03,.05,.09).lerp(V3(.030,.020,.060),dawn.value);for(const z in zones){const G=zones[z],r=!/street|square|quay/.test(z);G.visible=r?p.distanceTo(G.userData.at)<27:z==='street'||!indoors}
   grade.uniforms.gain.value=1+.57*mouth;ref.position.y=(.045-.065*mouth)*(1-lake)-.82*lake;dome.position.set(p.x,0,p.z);dome.updateMatrixWorld();cam.updateMatrixWorld();if(!indoors||Math.abs(p.x)<6.5){ref.updateMatrixWorld();unref.copy(ref.matrixWorld).invert();ref.onBeforeRender(R,S,cam);mirrorM.value.multiplyMatrices(ref.material.uniforms.textureMatrix.value,unref)}comp.render()}}}

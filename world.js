import * as T from 'three';
import {load} from './town.js';
import {SHOPS,LOOKS,original} from './shops.js';
import {ui,openShop,folders,restore} from './notes.js';
import {PEOPLE,chat} from './people.js';

const $=i=>document.getElementById(i),view=$('view'),calm=matchMedia('(prefers-reduced-motion:reduce)').matches;
// The street runs from z=10 to z=-42 and the square on to z=-74. Behind the start, the quay runs to z=30 and its jetty to z=47, with the lake beyond. Shops sit left (side -1) or right (1) of it; w wide, d deep.
const START={x:1.6,z:3.4,yaw:.1456,pitch:.075},PLACES={fountain:{x:-7.4,z:-47.2,yaw:-.5,pitch:.14},quay:{x:.3,z:22,yaw:Math.PI-.02,pitch:.2},boat:{x:-.35,z:34.2,yaw:1.75,pitch:-.3}};
const AT={history:{side:-1,y:5,w:9,d:9.2},land:{side:-1,y:20,w:8.5,d:8.5},ai:{side:1,y:18.5,w:8.5,d:8.5},projects:{side:1,y:33,w:8.5,d:8.5}};
// a shop's own measurements, a metres along its front and b in from the street, to the town's and back
const spot=(id,a,b)=>{const{side,y}=AT[id];return[side*(4+b),side*a-y]},within=(x,z)=>Object.keys(AT).find(id=>{const{side,y,w,d}=AT[id],a=side*(z+y),b=x*side-4;return a>0&&a<w&&b>.5&&b<d});
const facing=(id,[a,b],[c,d],pitch=-.03)=>{const[x,z]=spot(id,a,b),[u,v]=spot(id,c,d);return{x,z,yaw:Math.atan2(x-u,z-v),pitch}};
try{sessionStorage.removeItem('lost')}catch{}
let R;try{R=new T.WebGLRenderer({canvas:view,powerPreference:'high-performance'})}catch{}
const addDir=(s,f)=>{const b=document.createElement('button'),name=()=>{b.textContent=s.name;b.style.setProperty('--c',s.color)};name();b.onclick=f;$('dir').append(b);labels.push(name)},labels=[];
const plain=why=>{$('say').textContent=why+' Every note still opens from All notes.';for(const s of SHOPS)addDir(s,()=>openShop(s.id));ui.onchange=()=>labels.forEach(f=>f());$('dot').hidden=true;restore(self.claude?.hot?.data)};
if(!R)plain('This browser can’t draw 3D.');else build().catch(e=>{console.error(e);$('dir').replaceChildren();plain('The town could not be loaded.')});

async function build(){
const fonts=Promise.race([Promise.all(['400','700'].map(w=>document.fonts.load(w+' 60px "Libre Baskerville"'))),new Promise(r=>setTimeout(r,2500))]).catch(()=>{});
let opening=true;const W=await load(R,n=>{if(opening)$('say').textContent=`Lighting the lamps… ${(n/1e6).toFixed(0)} MB`}),{cam}=W;opening=false;await fonts;

/* ---------- posters: four frames on each back wall, two topics to a frame when there are more than four ---------- */
const targets=[],PAPER='#d3c0a2',INK='#302925',TONES={history:['#bc5943','#3c6569','#bc8e45'],land:['#6d7f45','#b9803a','#476a72'],ai:['#2d6a88','#3f4c82','#b4743c'],projects:['#96456a','#3c6569','#bc8e45'],science:['#3f7a6a','#3c5f8a','#b0793a'],words:['#7c4a3a','#4a5c86','#8a7a3c'],maths:['#3a5f86','#8a4a5a','#4a7356'],arts:['#a24e63','#57508c','#b98a3c']};
// flat pictures: P polygon, r rectangle, o round, l line, cut(true) draws in the background colour
const ICONS={history:[({P,r})=>{r(-.42,.42,-.4,.02);for(const x of[-.24,-.05,.14])r(x,x+.1,.01,.1);for(const x of[-.42,.24]){r(x,x+.18,.01,.3);for(let i=0;i<3;i++)r(x+i*.07,x+i*.07+.04,.29,.36)}r(-.006,.006,.1,.5);P(.004,.36,.24,.43,.004,.5)},
 ({P,r,o})=>{r(-.36,.36,-.3,-.17);P(-.36,-.14,.36,-.14,.42,.22,.2,.02,0,.34,-.2,.02,-.42,.22);o(-.42,.27,.05);o(0,.4,.05);o(.42,.27,.05)},
 ({P,r})=>{P(-.44,-.16,-.32,-.36,.3,-.36,.46,-.12,.1,-.2,-.2,-.2);r(-.012,.012,-.2,.46);r(-.262,-.242,-.2,.3);r(.25,.27,-.2,.32);for(const[x,w,z,h]of[[0,.15,-.1,.24],[0,.11,.18,.2],[-.25,.1,-.1,.2],[.26,.1,-.1,.2],[-.25,.07,.13,.13],[.26,.07,.13,.14]])P(x-w,z,x+w,z,x+w*.8,z+h,x-w*.8,z+h);P(.3,-.08,.5,-.04,.28,.26)},
 ({P,r,o})=>{r(-.44,.44,-.4,-.05);for(const x of[-.44,-.22,0])P(x,-.06,x+.22,-.06,x+.22,.1);r(.27,.36,-.06,.35);r(.25,.38,.34,.38);o(.26,.43,.05);o(.17,.47,.07);o(.04,.49,.085)}],
 land:[({P,r,cut})=>{for(const[x,h]of[[-.44,.08],[-.14,.2],[.16,.02]]){r(x,x+.28,-.4,h);P(x-.02,h,x+.3,h,x+.14,h+.2);r(x+.2,x+.25,h,h+.2)}cut(1);for(const[x,h]of[[-.44,.08],[-.14,.2],[.16,.02]]){r(x+.11,x+.18,-.4,-.24);for(let z=-.16;z<h-.1;z+=.14)for(const q of[.05,.17])r(x+q,x+q+.06,z,z+.08)}},
  ({P,r,l,cut})=>{r(-.42,.42,-.42,.42);cut(1);l(-.42,.1,.42,.2,.025);l(-.12,-.42,-.08,.14,.025);l(.16,.17,.12,.42,.025);l(-.09,-.14,.42,-.1,.025);l(.2,-.12,.24,-.42,.025);P(-.42,-.3,-.3,-.26,-.2,-.42,-.1,-.42,-.26,-.17,-.42,-.2);P(.2,.42,.28,.42,.42,.31,.42,.39,.3,.42)},
  ({r,o,l,cut})=>{r(-.44,.44,-.42,-.38);[.14,.26,.42,.62].forEach((h,i)=>r(-.4+i*.21,-.24+i*.21,-.36,-.36+h));o(-.26,.3,.13);cut(1);o(-.26,.3,.1);cut(0);l(-.26,.22,-.26,.38,.03);l(-.32,.33,-.2,.33,.025)},
  ({P,r,o,cut})=>{P(-.46,-.4,.46,-.4,.46,-.06,.2,.08,-.1,-.04,-.46,-.02);cut(1);for(const x of[-.3,-.08,.14])P(x,-.4,x+.05,-.4,x*.6+.12,-.1,x*.6+.1,-.1);cut(0);r(-.235,-.195,-.06,.12);o(-.215,.24,.17);o(-.3,.16,.1);o(-.12,.17,.1);o(.32,.36,.08)}],
 ai:[({o,l})=>{const L=[[-.38,[-.2,.05,.3]],[0,[-.32,-.08,.16,.4]],[.38,[-.08,.18]]];for(const[a,b]of[[0,1],[1,2]])for(const y of L[a][1])for(const z of L[b][1])l(L[a][0],y,L[b][0],z,.012);for(const[x,q]of L)for(const y of q)o(x,y,.065)},
  ({P,r,o,cut})=>{P(-.44,-.18,-.44,.36,.44,.36,.44,-.18,-.1,-.18,-.28,-.4,-.26,-.18);cut(1);for(const x of[-.22,0,.22])o(x,.09,.055)},
  ({r,cut})=>{r(-.28,.28,-.28,.28);for(let i=0;i<5;i++){const x=-.22+i*.1;r(x,x+.04,-.42,.42);r(-.42,.42,x,x+.04)}cut(1);r(-.2,.2,-.2,.2);cut(0);r(-.12,.12,-.12,.12)},
  ({P,o,cut})=>{P(-.46,0,-.24,.2,0,.27,.24,.2,.46,0,.24,-.2,0,-.27,-.24,-.2);cut(1);o(0,0,.19);cut(0);o(0,0,.1);o(-.3,.4,.03);o(0,.46,.03);o(.3,.4,.03)}],
 projects:[({P,r,o,l,cut})=>{o(0,.14,.26);P(-.17,-.02,.17,-.02,.1,-.2,-.1,-.2);r(-.1,.1,-.27,-.23);r(-.1,.1,-.34,-.3);r(-.05,.05,-.4,-.36);cut(1);l(-.08,.1,-.03,-.2,.02);l(.08,.1,.03,-.2,.02);l(-.08,.1,.08,.1,.02)},
  ({P,o,cut})=>{for(let i=0;i<8;i++){const t=i*Math.PI/4,c=Math.cos(t),s=Math.sin(t)*.85,q=(a,b)=>[c*a-s*b,s*a+c*b];P(...q(.2,-.085),...q(.42,-.055),...q(.42,.055),...q(.2,.085))}o(0,0,.31);cut(1);o(0,0,.13)},
  ({P,r,l,cut})=>{r(-.4,.02,-.42,.02);P(-.45,.02,.07,.02,-.19,.24);r(.22,.27,-.42,.4);l(-.2,.38,.44,.38,.04);l(.245,.46,-.12,.39,.012);l(.245,.46,.42,.39,.012);r(-.13,-.12,.24,.38);r(.38,.44,.26,.37);cut(1);r(-.24,-.14,-.42,-.2);r(-.34,-.26,-.14,-.04);r(-.12,-.04,-.14,-.04)},
  ({P,l})=>{P(-.44,.02,.44,.38,-.12,-.08);P(-.06,-.12,.44,.38,.16,-.3);P(-.12,-.1,-.03,-.16,-.12,-.34);l(-.44,-.3,-.24,-.2,.015);l(-.36,-.42,-.18,-.3,.015)}],
 science:[({P,r,o,cut})=>{r(-.085,.085,.1,.42);r(-.13,.13,.4,.45);P(-.085,.12,.085,.12,.36,-.32,.31,-.42,-.31,-.42,-.36,-.32);cut(1);P(-.185,-.1,.185,-.1,.205,-.135,-.205,-.135);o(-.1,-.25,.045);o(.07,-.31,.06);o(.05,-.2,.028)},
  ({o,l})=>{for(let k=0;k<3;k++){const a=k*Math.PI/3,q=t=>{const x=.46*Math.cos(t),y=.17*Math.sin(t);return[x*Math.cos(a)-y*Math.sin(a),(x*Math.sin(a)+y*Math.cos(a))]};for(let i=0;i<48;i++)l(...q(i*Math.PI/24),...q((i+1.15)*Math.PI/24),.024);o(...q(.7+k*2.1),.042)}o(0,0,.085)},
  ({P,l,cut})=>{const side=k=>Array.from({length:15},(_,i)=>{const t=i/14,w=k*.27*Math.sin(Math.PI*t**.8)*(1-.25*t);return[-.27+.62*t-w*.75,-.26+.68*t+w*.75]});P(...side(1).flat(),...side(-1).reverse().flat());l(-.4,-.42,-.2,-.18,.03);cut(1);l(-.27,-.26,.27,.34,.018);for(const t of[.25,.42,.59,.74]){const x=-.27+.62*t,y=-.26+.68*t;l(x,y,x-.01,y+.17*(1.2-t),.013);l(x,y,x+.17*(1.2-t),y+.01,.013)}},
  ({r,o,l,cut})=>{o(-.02,-.04,.33);cut(1);o(-.08,-.02,.27);r(-.5,-.02,-.42,.42);cut(0);r(-.34,.34,-.42,-.34);r(-.27,.12,-.17,-.12);r(-.04,.04,-.36,-.15);l(-.21,.4,.05,-.02,.13);l(-.27,.47,-.18,.33,.19);l(.05,.0,.09,-.07,.075)}],
 words:[({P,l,cut})=>{for(const k of[1,-1])P(0,-.3,k*.22,-.22,k*.46,-.27,k*.46,.24,k*.22,.29,0,.2);cut(1);l(0,-.3,0,.2,.018);for(const k of[1,-1])for(let i=0;i<4;i++)l(k*.07,.1-i*.1,k*.38,.15-i*.1,.018)},
  ({P,r,l,cut})=>{P(.44,.46,.12,.36,-.08,.1,-.12,-.12,.08,-.06,.3,.14);l(.3,.34,-.24,-.32,.022);r(-.4,-.08,-.42,-.24);r(-.33,-.15,-.26,-.18);cut(1);l(.36,.38,-.1,-.1,.012);for(const t of[.25,.45,.65])l(-.02+t*.3,-.02+t*.3,.09+t*.3,-.0+t*.27,.014)},
  ({P,o,cut})=>{P(-.34,.38,0,.31,.34,.38,.34,-.02,.2,-.3,0,-.42,-.2,-.3,-.34,-.02);cut(1);P(-.24,.16,-.08,.12,-.09,.04,-.2,.05);P(.24,.16,.08,.12,.09,.04,.2,.05);P(-.2,-.1,0,-.16,.2,-.1,.12,-.25,0,-.29,-.12,-.25)},
  ({P,r,l,cut})=>{r(-.46,.16,-.02,.42);P(-.34,0,-.16,0,-.36,-.18);r(-.06,.46,-.32,.1);P(.2,-.3,.36,-.3,.38,-.45);cut(1);for(const z of[.31,.2,.09])l(-.38,z,.08-(z<.1?.18:0),z,.028);l(-.06,-.02,-.06,.1,.02);l(-.06,.1,.18,.1,.02);for(const z of[-.06,-.18])l(.02,z,.38-(z<-.1?.12:0),z,.028)}],
 maths:[({l,o})=>{l(-.4,-.42,-.4,.44,.03);l(-.44,-.38,.46,-.38,.03);let a=[-.36,-.3];for(let i=1;i<=30;i++){const x=-.36+i*.026,b=[x,-.3+.68*(i/30)**2.2];l(...a,...b,.036);a=b}for(let i=1;i<4;i++){l(-.44,-.38+i*.2,-.36,-.38+i*.2,.02);l(-.4+i*.21,-.42,-.4+i*.21,-.34,.02)}o(.2,.055,.045)},
  ({P,l,cut})=>{P(-.42,-.36,.44,-.36,-.42,.44);cut(1);P(-.27,-.22,.09,-.22,-.27,.12);for(let i=0;i<7;i++)l(-.34+i*.1,-.36,-.34+i*.1,-.31+(i%2?0:.02),.012)},
  ({o,l,cut})=>{l(-.01,.3,-.27,-.4,.05);l(.01,.3,.27,-.4,.05);o(0,.32,.09);l(0,.32,0,.47,.04);l(-.15,-.06,.15,-.06,.025);for(let i=0;i<10;i++){const a=-2.25+i*.135,b=a+.15;l(.44*Math.cos(a),.12+.62*Math.sin(a),.44*Math.cos(b),.12+.62*Math.sin(b),.018)}cut(1);o(0,.32,.035)},
  ({P,o,cut})=>{P(-.44,-.1,-.06,-.24,.02,.14,-.36,.28);P(.0,-.42,.36,-.4,.4,-.06,.06,-.08);cut(1);for(const[x,z]of[[-.35,.18],[-.21,.02],[-.07,-.13],[-.07,.09],[-.35,-.04]])o(x,z,.034);for(const[x,z]of[[.1,-.16],[.29,-.32],[.2,-.24]])o(x,z,.034)}],
 arts:[({P,o,l,cut})=>{const q=[];for(let i=0;i<36;i++){const t=i*Math.PI/18;q.push(.44*Math.cos(t),.38*Math.sin(t)*(1-.16*Math.cos(t+.8)))}P(...q);cut(1);o(.2,-.17,.085);for(const[x,z,k]of[[-.27,.08,.06],[-.12,.23,.055],[.09,.24,.06],[.27,.11,.05],[-.25,-.12,.05]])o(x,z,k)},
  ({P,o,l})=>{o(-.25,-.29,.115);o(.2,-.21,.115);l(-.155,-.28,-.155,.33,.035);l(.295,-.2,.295,.41,.035);P(-.172,.2,.312,.28,.312,.44,-.172,.36)},
  ({P,r,o,cut})=>{r(-.44,.44,-.4,.42);cut(1);r(-.37,.37,-.32,.34);cut(0);P(-.35,-.3,-.12,.12,.02,-.08,.14,.04,.35,-.3);o(.19,.19,.07)},
  ({P,r,l,cut})=>{r(-.3,.3,-.42,-.35);r(-.25,.25,-.35,-.29);r(-.18,.18,-.29,.24);r(-.26,.26,.24,.3);r(-.32,.32,.3,.38);cut(1);for(const x of[-.11,-.037,.037,.11])l(x,-.27,x,.22,.02)}]};
function print(g,shop,y,h,label,n,small){const w=752,m=small?26:48,top=h*(small?.56:.54);const tone=TONES[shop][n%TONES[shop].length];g.fillStyle=tone;g.fillRect(m,y+m,w-2*m,top);
 const s=Math.min(top*.92,w*.66),cx=w/2,cy=y+m+top/2+s*.03;g.fillStyle=PAPER;const P=(...a)=>{g.beginPath();for(let i=0;i<a.length;i+=2)g.lineTo(cx+a[i]*s,cy-a[i+1]*s);g.fill()},r=(a,b,c,d)=>P(a,c,b,c,b,d,a,d),o=(x,z,q)=>{g.beginPath();g.ellipse(cx+x*s,cy-z*s,q*s,q*s*.85,0,0,7);g.fill()},l=(a,b,c,d,q)=>{const k=q/2/Math.hypot(c-a,d-b),x=(b-d)*k,z=(c-a)*k;P(a+x,b+z,c+x,d+z,c-x,d-z,a-x,b-z)};ICONS[shop][n%4]({P,r,o,l,cut:c=>g.fillStyle=c?tone:PAPER});
 g.fillStyle=INK;g.textAlign='center';g.textBaseline='middle';const words=label.toUpperCase().split(/\s+/);let size=small?62:84,lines;
 for(;;size-=3){g.font=`400 ${size}px "Libre Baskerville",Baskerville,serif`;lines=[''];for(const t of words){const q=(lines.at(-1)+' '+t).trim();if(g.measureText(q).width>w-2*m-20&&lines.at(-1))lines.push(t);else lines[lines.length-1]=q}if(size<26||(lines.length<=(small?2:3)&&lines.every(l=>g.measureText(l).width<=w-2*m-10)))break}
 const mid=y+m+top+(h-m-top)*.47,shown=lines.slice(0,3);shown.forEach((l,i)=>g.fillText(l,cx,mid+(i-(shown.length-1)/2)*size*1.2));g.fillRect(cx-90,mid+shown.length*size*.6+(small?8:26),180,3)}
const sig={};
function posters(){for(const{id,name:shop,pics}of SHOPS){if(!W.zones[id])continue;const f=folders(id),k=[shop,pics,...f].join('|');if(k===sig[id])continue;sig[id]=k;const all=f.length>8?[...f.slice(0,7),null]:[...f],{side,w,d}=AT[id];while(all.length<4)all.push(null);
 for(const t of targets.filter(t=>t.userData.shop===id)){t.geometry.dispose();targets.splice(targets.indexOf(t),1)}let at=0;
 for(let s=0;s<4;s++){const two=all.length>4+s,c=document.createElement('canvas');c.width=752;c.height=1200;const g=c.getContext('2d');g.fillStyle=PAPER;g.fillRect(0,0,752,1200);
  for(let j=0;j<(two?2:1);j++){const name=all[at],h=two?600:1200,label=name||(f.length?(f.length>8?'All notes':shop):'Add notes');print(g,pics,j*h,h,label,at,two);
   const m=new T.Mesh(new T.PlaneGeometry(.94,two?.75:1.5)),[x,z]=spot(id,[1.75,2.9,w-2.9,w-1.75][s],d-.33);m.position.set(x,2.25+(two?.375-j*.75:0),z);m.rotation.y=-side*Math.PI/2;m.updateMatrixWorld();m.userData={shop:id,folder:name,label:name||(f.length?`All ${shop} notes`:'Add notes')};targets.push(m);at++}
  if(two){g.fillStyle='#17120f';g.fillRect(0,594,752,12)}
  const u=W.posters[id][s];u.value.isCanvasTexture&&u.value.dispose();u.value=Object.assign(new T.CanvasTexture(c),{colorSpace:T.SRGBColorSpace,anisotropy:8})}}dirty=true}
let dirty=true;const front={};
function fronts(){labels.forEach(f=>f());near=null;for(const s of SHOPS){const o=original(s.id),look=LOOKS[s.look],name=s.name!==o.name||look.ink?s.name:null,paint=s.look!==o.look?look.paint:null,k=JSON.stringify([name,paint]);if(k===(front[s.id]??'[null,null]'))continue;front[s.id]=k;W.sign(s.id,AT[s.id],name,paint,look.ink).then(()=>dirty=true)}}
ui.onchange=()=>{posters();fronts()};

/* ---------- picture quality steps itself down on slower machines ---------- */
let level=innerWidth<700?1:0;
function size(){const w=innerWidth,h=innerHeight;cam.fov=w<h?68:52;W.size(w,h,Math.min(devicePixelRatio,[1.75,1.25,1,.75,.55][level]),level);dirty=true}
addEventListener('resize',size);size();
// choose the quality before anyone sees it: draw a few frames at each step until one is quick enough
{const gl=R.getContext(),px=new Uint8Array(4),wait=()=>gl.readPixels(0,0,1,1,gl.RGBA,gl.UNSIGNED_BYTE,px);cam.position.set(START.x,1.62,START.z);cam.rotation.set(START.pitch,START.yaw,0);
 for(;;level++,size()){W.draw(0);wait();const t=performance.now();W.draw(0);W.draw(0);W.draw(0);wait();if(level===4||(performance.now()-t)/3<25)break}}

/* ---------- walking ---------- */
// things to walk round, [x0,x1,z0,z1] and how far out they reach (.3 is the visitor; round things are a point that reaches further)
const round=(x,z,r)=>[x,x,z,z,r+.3],FITTINGS={// [a0,a1,b0,b1] or [a,b,radius]
 history:[[0,.7,0,9.2],[8.3,9,0,9.2],[3.3,5.7,8.15,9],[3,3.75,6.65,7.35],[5.2,6,6.55,7.3],[3.9,4.4,6.85,7.35],[3.28,5.72,3.08,4.02],[1.58,2.42,1.93,2.77],[0,1.1,8.2,9],[7.75,8.3,7.9,8.4],[0,1.4,2.95,3.6],[8,8.5,1,1.5]],
 land:[[0,.75,1.4,5.7],[7.72,8.5,2.45,7.25],[3.45,5.05,7.45,8.2],[2.83,5.67,3.42,4.98],[1.55,2.05,.4],[1.3,6.55,.45],[5.67,7.33,5.4,6.95],[6.95,5.45,.2],[2.75,6.75,.36],[7.78,1.35,.25],[5.2,6.95,.27],[2.2,7.6,.14],[.95,5.95,.14],[5.35,7.75,.14]],
 ai:[[0,.86,1.3,6.7],[7.7,8.5,1.8,7.25],[3.4,5.1,7.55,8.2],[3.1,5.4,4,4.9],[1.95,6.95,.34],[1.95,6.2,.34],[5.7,7.3,5.9,7.35],[5.85,6,.36],[1.35,1.75,.43],[7.55,8.05,1.05,1.55],[5.35,7.8,.14],[7.25,7.6,.14],[3.2,7.75,.14]],
 projects:[[0,1.02,1.4,7],[1,1.35,1.95,2.25],[7.78,8.5,1.95,7.2],[3.92,4.58,7.3,8.2],[2.95,5.55,3.75,4.95],[1.9,7,.48],[7.68,7.4,.5],[3,7.5,.27],[5.6,7.55,5.95,6.8],[5.35,7.55,.33],[2.75,5.45,.21]]};
const walls=[[-20,-3.98,-5,10],[-20,-3.98,-20,-14],[-20,-3.98,-42,-28.5],[3.98,20,-10,10],[3.98,20,-24.5,-18.5],[3.98,20,-42,-33],[-30,-16.95,-80,-41],[16.95,30,-80,-41],[-30,30,-85,-73.9],[-1.75,1.75,-75,-73.35],
 [-30,-4.48,9.9,17.05],[4.48,30,9.9,17.05],[22.35,30,16,36],[-30,-22.35,16,36],[2.1,22.5,28.2,66],[-22.5,-2.1,28.2,66],[.95,2.2,29.75,66],[-2.2,-.95,29.75,66],[-2,2,47.2,66],
 [4.28,5.92,27.1,28.2],[-8.42,-6.78,27.1,28.2],...[[-6.6,20.6,.17],[6.6,20.6,.17],[-16,23,.17],[16,23,.17],[-4.4,27.75,.36],[9.2,27.7,.36],[3.55,27.8,.25],[-10.4,27.8,.25],[12,27.8,.25]].map(f=>round(...f)),...Object.values(PEOPLE).map(p=>round(p.x,p.z,.3)),
 ...Object.entries(AT).flatMap(([id,{w,d}])=>[[-.02,w/2-.85,-.14,1.05],[w/2+.85,w+.02,-.14,1.05],[w/2-.8,w/2-.48,1,2.5],[-.5,.24,0,d],[w-.24,w+.5,0,d],[0,w,d-.35,d+1],...FITTINGS[id]].map(f=>{if(f.length===3)return round(...spot(id,f[0],f[1]),f[2]);const[x,z]=spot(id,f[0],f[2]),[u,v]=spot(id,f[1],f[3]);return[Math.min(x,u),Math.max(x,u),Math.min(z,v),Math.max(z,v)]})),
 round(0,-57,4.2),round(-12,-64,1.36),round(11.6,-62,1.36),[13.57,14.23,-55.77,-54.23],[-6.97,-5.43,-71.63,-70.97],[5.63,7.17,-71.63,-70.97],...[-1.7,0,1.7].map(x=>round(x,-43.1,.13)),...[[-13.3,-53.5],[3,-49.2],[12.6,-50.5],[-8.2,-67.5],[8.2,-67.5],[-4.8,-71],[4.8,-71]].map(([x,z])=>round(x,z,.17)),
 ...[[-3.55,-6.9,.25,.55],[-3.55,-12.1,.25,.55],[-3,-8.05,.3,.3],[-3.6,-4.5,.25,.25],[-3.5,-20.95,.3,.3],[-3.65,-17.2,.25,.65],[-3.55,-26.5,.25,.55],[3.5,-4.8,.35,.35],[3.65,-2.85,.25,.65],[3.6,-23.8,.25,.25],[3.55,-16.6,.25,.55],[3.55,-26.4,.25,.55],
  [2.95,3.5,.1,.1],[-2.95,-3.2,.1,.1],[2.95,-11.2,.1,.1],[-2.95,-21,.1,.1],[2.95,-26.5,.1,.1],[-2.95,-34.5,.1,.1]].map(([x,z,a,b])=>[x-a,x+a,z-b,z+b])];
// what is still on its way: its doorway stays shut until it arrives
const shut={quay:[-4,4,9.2,10.2],...Object.fromEntries(Object.entries(AT).map(([id,{w}])=>{const[x,z]=spot(id,w/2-.85,-.14),[u,v]=spot(id,w/2+.85,1.05);return[id,[Math.min(x,u),Math.max(x,u),Math.min(z,v),Math.max(z,v)]]}))};
const me={...START,vx:0,vz:0,bob:0,y:0},key={};let trip=null,stick=null,look=null,moved=0;const touch=matchMedia('(pointer:coarse)').matches;
const clear=()=>{for(const k in key)key[k]=0;stick=null;$('stick').hidden=true};
function hit(){for(const[a,b,c,d,r=.3]of[...walls,...Object.values(shut)]){const nx=Math.max(a,Math.min(me.x,b)),nz=Math.max(c,Math.min(me.z,d)),dx=me.x-nx,dz=me.z-nz,q=dx*dx+dz*dz;
 if(q>=r*r)continue;if(q>1e-9){const l=Math.sqrt(q);me.x=nx+dx/l*r;me.z=nz+dz/l*r}else{const o=[me.x-a,b-me.x,me.z-c,d-me.z],k=o.indexOf(Math.min(...o));k===0?me.x=a-r:k===1?me.x=b+r:k===2?me.z=c-r:me.z=d+r}}}
const typing=e=>/INPUT|TEXTAREA|SELECT/.test(e.target.tagName);
addEventListener('keydown',e=>{if(ui.open||talk||typing(e)||e.metaKey||e.ctrlKey||e.altKey)return;const k=e.key.toLowerCase();if(k==='e'||(k==='enter'&&e.target===view)){e.preventDefault();return act()}if(k.startsWith('arrow')||(k===' '&&e.target===view))e.preventDefault();key[k]=1;if('wasd'.includes(k)||k.startsWith('arrow'))trip=null});
addEventListener('keyup',e=>key[e.key.toLowerCase()]=0);addEventListener('blur',clear);
view.addEventListener('pointerdown',e=>{view.focus({preventScroll:true});moved=0;if(document.pointerLockElement)return;try{view.setPointerCapture(e.pointerId)}catch{}
 if(e.pointerType!=='mouse'&&e.clientX<innerWidth*.45&&!stick){stick={id:e.pointerId,x:e.clientX,y:e.clientY,dx:0,dy:0};const s=$('stick');s.hidden=false;s.style.left=e.clientX+'px';s.style.top=e.clientY+'px';s.firstChild.style.transform='';trip=null}
 else look={id:e.pointerId,x:e.clientX,y:e.clientY}});
const turn=(dx,dy,k)=>{me.yaw-=dx*k;me.pitch=Math.max(-1.2,Math.min(1.2,me.pitch-dy*k))};
view.addEventListener('pointermove',e=>{if(document.pointerLockElement===view)return turn(e.movementX,e.movementY,.0022);
 if(stick?.id===e.pointerId){let dx=(e.clientX-stick.x)/50,dy=(e.clientY-stick.y)/50,l=Math.hypot(dx,dy);moved+=l;if(l>1){dx/=l;dy/=l}stick.dx=dx;stick.dy=dy;$('stick').firstChild.style.transform=`translate(${dx*38}px,${dy*38}px)`}
 else if(look?.id===e.pointerId){const dx=e.clientX-look.x,dy=e.clientY-look.y;moved+=Math.abs(dx)+Math.abs(dy);look.x=e.clientX;look.y=e.clientY;turn(-dx,-dy,.0042)}});
const ray=new T.Raycaster(),mid=new T.Vector2();
const pick=(x=0,y=0,far=7)=>{if(!within(me.x,me.z))return;ray.setFromCamera(mid.set(x,y),cam);ray.far=far;return ray.intersectObjects(targets)[0]?.object.userData};
view.addEventListener('pointerup',e=>{if(stick?.id===e.pointerId){stick=null;$('stick').hidden=true}if(look?.id===e.pointerId)look=null;
 if(moved>7)return;const locked=document.pointerLockElement,p=locked?pick():pick(e.clientX/innerWidth*2-1,1-e.clientY/innerHeight*2,12);if(p&&afoot)return openShop(p.shop,p.folder);
 if(e.pointerType==='mouse'&&!locked)try{view.requestPointerLock()?.catch?.(()=>{})}catch{}});
view.addEventListener('pointercancel',()=>{stick=look=null;$('stick').hidden=true});
let near=null;function act(){if(near?.act)near.act();else near&&openShop(near.shop,near.folder)}$('go').onclick=act;
ui.onopen=()=>{document.exitPointerLock?.();clear();look=null};ui.onclose=()=>{dirty=true;last=performance.now();view.focus({preventScroll:true})};
ui.at=()=>({x:afoot?me.x:-.35,z:afoot?me.z:DOCK.z,yaw:me.yaw,pitch:me.pitch});ui.to=p=>Object.assign(me,p);
// Buttons walk you there by the shortest clear way: search a 10 cm grid, then pull the path straight.
const C=.1,W0=-22.5,Z0=-75,nx=451,nz=1230,full=new Uint8Array(nx*nz),id=(x,z)=>Math.round((x-W0)/C)+nx*Math.round((z-Z0)/C),at=i=>[W0+i%nx*C,Z0+(i/nx|0)*C],free=(x,z)=>!full[id(x,z)];
for(const[a,b,c,d,r=.3]of walls)for(let k=Math.max(0,Math.floor((c-r-.1-Z0)/C));k<Math.min(nz,(d+r+.1-Z0)/C);k++)for(let i=Math.max(0,Math.floor((a-r-.1-W0)/C));i<Math.min(nx,(b+r+.1-W0)/C);i++){const x=W0+i*C,z=Z0+k*C;if(Math.hypot(x-Math.max(a,Math.min(x,b)),z-Math.max(c,Math.min(z,d)))<r+.03)full[i+nx*k]=1}
function route(ax,az,bx,bz){const from=new Int32Array(nx*nz).fill(-1),a=id(ax,az),q=[id(bx,bz)];from[q[0]]=q[0];
 for(let h=0;h<q.length&&from[a]<0;h++)for(const d of[1,-1,nx,-nx,nx+1,nx-1,1-nx,-1-nx]){const n=q[h]+d;if(n<0||n>=from.length||from[n]>-1)continue;if(n!==a&&full[n])continue;from[n]=q[h];q.push(n)}
 if(from[a]<0)return[[ax,az],[bx,bz]];const p=[[ax,az]];for(let i=from[a];i!==from[i];i=from[i])p.push(at(i));p.push([bx,bz]);
 const clear=([a,b],[c,d])=>{const n=Math.ceil(Math.hypot(c-a,d-b)/.08);for(let i=1;i<n;i++)if(!free(a+(c-a)*i/n,b+(d-b)*i/n))return false;return true},out=[p[0]];
 for(let i=0;i<p.length-1;){let j=p.length-1;while(j>i+1&&!clear(p[i],p[j]))j--;const n=Math.ceil(Math.hypot(p[j][0]-p[i][0],p[j][1]-p[i][1])/.6);for(let k=1;k<=n;k++)out.push([p[i][0]+(p[j][0]-p[i][0])*k/n,p[i][1]+(p[j][1]-p[i][1])*k/n]);i=j}return out}
let bound=0;async function go(id){const zone=AT[id]?id:id==='fountain'?null:'quay',mine=++bound;if(zone&&shut[zone]){W.first(zone);tell(`Opening ${AT[id]?'the shop':'the quay'}…`);try{await W.later[zone]}catch{return}if(mine!==bound||ui.open)return;tell(help)}
 if(!afoot){boat.x=DOCK.x;boat.z=DOCK.z;boat.yaw=DOCK.yaw;ashore();hop=null}talk?.close();const w=AT[id]?.w,end=w?facing(id,[w-1.4,1.75],[3.3,7.4]):PLACES[id];view.focus({preventScroll:true});
 if(calm){Object.assign(me,end);dirty=true;return}
 const c=new T.CatmullRomCurve3(route(me.x,me.z,end.x,end.z).map(([x,z])=>new T.Vector3(x,0,z)),false,'centripetal'),l=Math.max(c.getLength(),.5);trip={c,k:0,t:Math.max(1.2,Math.min(20,l/4.2)),end,yaw:me.yaw,pitch:me.pitch,l}}
SHOPS.forEach(s=>addDir(s,()=>go(s.id)));addDir({name:'Fountain',color:'#cfd8ff'},()=>go('fountain'));addDir({name:'Quay',color:'#c79bff'},()=>go('quay'));addDir({name:'Boat',color:'#e8836b'},()=>go('boat'));
const help=touch?'Left thumb walks, right thumb looks. Tap a poster to read.':`W A S D to walk, ${view.requestPointerLock?'mouse':'drag'} to look. Press E at a poster to read.`,afloat=touch?'Left thumb rows and steers. Come back to the jetty to get out.':'W and S to row, A and D to steer. Come back to the jetty to get out.';let told='';const tell=t=>{if(t!==told)$('say').textContent=told=t};tell(help);

/* ---------- the boat: rowed inside the ring of lantern buoys ---------- */
const DOCK={x:-2.05,z:34.2,yaw:Math.PI+.08},EDGE={z:36,r:91},boat={...DOCK,v:0,w:0,l:0,r:0,pl:0,pr:0,out:0,t:0};let afoot=true,hop=null;
const M=(...a)=>a.reduce((p,q)=>p.multiply(q),new T.Matrix4()),at3=(x,y,z)=>new T.Matrix4().makeTranslation(x,y,z),rx=a=>new T.Matrix4().makeRotationX(a),ry=a=>new T.Matrix4().makeRotationY(a),rz=a=>new T.Matrix4().makeRotationZ(a);
const HOME=M(at3(DOCK.x,-.75,DOCK.z),ry(DOCK.yaw)),AWAY=HOME.clone().invert(),hull=new T.Matrix4(),jump=()=>hop={from:cam.position.clone(),k:0};
function board(){trip=null;afoot=false;jump();me.pitch=0;me.vx=me.vz=0;tell(afloat);view.focus({preventScroll:true})}
function ashore(){afoot=true;jump();Object.assign(me,{x:-.35,z:DOCK.z,vx:0,vz:0,y:.085});boat.v=boat.w=0;tell(help)}
const nearDock=()=>Math.hypot(boat.x-DOCK.x,boat.z-DOCK.z)<3.6;
function row(dt){let f=(key.w||key.arrowup?1:0)-(key.s||key.arrowdown?1:0),r=(key.a||key.arrowleft?1:0)-(key.d||key.arrowright?1:0);if(stick){f-=stick.dy;r-=stick.dx}f=Math.max(-1,Math.min(1,f));r=Math.max(-1,Math.min(1,r));
 // each oar pulls as hard as it is asked to; the boat surges on the pull and glides between
 const ease=1-Math.exp(-dt*4);boat.l+=(Math.max(-1,Math.min(1,f-r*.8))-boat.l)*ease;boat.r+=(Math.max(-1,Math.min(1,f+r*.8))-boat.r)*ease;const pull=(p,k)=>k*Math.max(0,Math.sin(p));
 boat.pl+=dt*(1.2+1.6*Math.abs(boat.l))*(Math.abs(boat.l)>.03?1:0);boat.pr+=dt*(1.2+1.6*Math.abs(boat.r))*(Math.abs(boat.r)>.03?1:0);const L=pull(boat.pl,boat.l),Q=pull(boat.pr,boat.r);
 boat.v+=((L+Q)*2.3*(key.shift?1.35:1)-boat.v*.52)*dt;boat.w+=((Q-L)*.8-boat.w*1.15)*dt;const turned=boat.w*dt;boat.yaw+=turned;me.yaw+=turned;
 let vx=-Math.sin(boat.yaw)*boat.v,vz=-Math.cos(boat.yaw)*boat.v;const d=Math.hypot(boat.x,boat.z-EDGE.z),nx=boat.x/(d||1),nz=(boat.z-EDGE.z)/(d||1),out=vx*nx+vz*nz;if(d>EDGE.r-12&&out>0){const k=out*Math.min(1,(d-EDGE.r+12)/12);vx-=nx*k;vz-=nz*k;boat.v*=1-dt*.8}
 boat.x+=vx*dt;boat.z+=vz*dt;tell(d>EDGE.r-14?'The buoys mark the edge of the calm water. Turn back here.':afloat);
 for(const o of[-1.15,0,1.15]){const x=boat.x-Math.sin(boat.yaw)*o,z=boat.z-Math.cos(boat.yaw)*o;for(const[a,b,c,e]of[[-80,80,0,29.75],[-1.12,1.12,28,47.4]]){const px=Math.max(a,Math.min(x,b)),pz=Math.max(c,Math.min(z,e)),q=Math.hypot(x-px,z-pz),h=o?.5:.68;if(q<h&&q>1e-6){boat.x+=(x-px)/q*(h-q);boat.z+=(z-pz)/q*(h-q);boat.v*=1-dt*.5;if(o)boat.w+=Math.sign(o*((z-pz)*Math.sin(boat.yaw)-(x-px)*Math.cos(boat.yaw)))*dt*.45}else if(q<=1e-6)boat.z+=dt*2}}
 me.x=boat.x;me.z=boat.z;if(hop)me.yaw+=near0(me.yaw,boat.yaw)*(1-Math.exp(-dt*5))}
function float(dt,t){const k=1-Math.exp(-dt*2.4);boat.out+=((afoot?0:1)-boat.out)*(1-Math.exp(-dt*3));if(afoot){boat.x+=(DOCK.x-boat.x)*k;boat.z+=(DOCK.z-boat.z)*k;boat.yaw+=near0(boat.yaw,DOCK.yaw)*k;boat.v*=1-k}
 const o=boat.out,b=calm?0:1;hull.copy(M(at3(boat.x,-.75+.045*o+b*.010*Math.sin(t*1.1),boat.z),ry(boat.yaw),rz(b*.012*Math.sin(t*.9)+boat.w*.05),rx(b*.008*Math.sin(t*1.3+1)+.012*boat.v*o)));W.move('boat',M(hull,AWAY));
 for(const[n,s,p,a]of[['oarL',1,boat.pl,boat.l],['oarR',-1,boat.pr,boat.r]]){const g=Math.min(1,Math.abs(a)*1.6),dir=a<0?-1:1,sweep=1.5708-.56*Math.cos(p)*g*dir,dip=.10+.23*Math.max(0,Math.sin(p))*g;W.move(n,M(hull,at3(-s*.6,.5,-.42),ry(s*(sweep-Math.PI)*o),rx(dip*o),at3(s*.6,-.5,.42),AWAY))}
 W.boat.set(boat.x,boat.z,-Math.sin(boat.yaw),-Math.cos(boat.yaw));W.way.value=Math.min(1,Math.abs(boat.v)/1.6)}

/* ---------- the people: they breathe, look at whoever comes near and gesture while they talk ---------- */
const cast=Object.entries(PEOPLE).map(([id,p])=>({id,...p,yawTo:0,pitchTo:0,go:0}));let talk=null;
function folk(dt,t){for(const p of cast){const dx=me.x-p.x,dz=me.z-p.z,d=Math.hypot(dx,dz);if(d>45)continue;const seen=d<7,want=seen?Math.max(-1.05,Math.min(1.05,near0(p.a,Math.atan2(dx,dz)))):.35*Math.sin(t*.23+p.x),up=seen?Math.max(-.35,Math.min(.3,Math.atan2(p.y+1.6*p.k-cam.position.y,Math.max(d,.6)))):.04,k=1-Math.exp(-dt*3.2),speak=talk?.id===p.id&&talk.speaking(),b=calm?.25:1;
  p.yawTo+=(want-p.yawTo)*k;p.pitchTo+=(up-p.pitchTo)*k;p.go+=((speak?1:0)-p.go)*k;const base=M(at3(p.x,p.y,p.z),ry(p.a)),undo=base.clone().invert(),piv=(x,y,z,...r)=>M(at3(x*p.k,y*p.k,z*p.k),...r,at3(-x*p.k,-y*p.k,-z*p.k));
  const body=M(piv(0,0,0,rz(b*.007*Math.sin(t*.7+p.x)),rx(b*.006*Math.sin(t*1.5+p.z)),ry(p.yawTo*.16)));W.move(p.id,M(base,body,undo));
  W.move(p.id+'_head',M(base,body,piv(0,1.56,-.012,ry(p.yawTo*.84),rx(p.pitchTo+b*(.012*Math.sin(t*1.1)+p.go*.05*Math.sin(t*4.3))),rz(b*p.go*.035*Math.sin(t*2.1))),undo));
  W.move(p.id+'_arm',M(base,body,piv(.262,1.125,-.03,rx(b*(.02*Math.sin(t*1.2)-p.go*(.22+.16*Math.sin(t*2.7)))),ry(b*p.go*.18*Math.sin(t*1.9))),undo))}}
function meet(p){trip=null;clear();document.exitPointerLock?.();look=null;talk=chat(p.id,()=>{talk=null;last=performance.now();view.focus({preventScroll:true})})}

const near0=(a,b)=>Math.atan2(Math.sin(b-a),Math.cos(b-a));
function step(dt){
 if(talk){const p=PEOPLE[talk.id],want=Math.atan2(me.x-p.x,me.z-p.z)-(innerWidth>900?.26:0);me.yaw+=near0(me.yaw,want)*(1-Math.exp(-dt*4));me.pitch+=((innerWidth>700?-.02:-.29)-me.pitch)*(1-Math.exp(-dt*4));return}
 if(!afoot)return row(dt);
 if(trip){trip.k=Math.min(1,trip.k+dt/trip.t);const k=trip.k,s=k*k*(3-2*k),p=trip.c.getPointAt(s),q=trip.c.getPointAt(Math.min(1,s+1.4/trip.l));me.x=p.x;me.z=p.z;
  const far=Math.hypot(q.x-p.x,q.z-p.z)>.3&&trip.l>2.5,e=T.MathUtils.smoothstep(k,.68,.98),along=far?Math.atan2(p.x-q.x,p.z-q.z):trip.end.yaw,want=along+near0(along,trip.end.yaw)*e;me.yaw+=near0(me.yaw,want)*(1-Math.exp(-dt*4.5));me.pitch+=(trip.end.pitch-me.pitch)*(1-Math.exp(-dt*2));if(k===1&&Math.abs(near0(me.yaw,trip.end.yaw))<.01)trip=null;return}
 let f=(key.w||key.arrowup?1:0)-(key.s||key.arrowdown?1:0),r=(key.d?1:0)-(key.a?1:0);me.yaw+=((key.arrowleft?1:0)-(key.arrowright?1:0))*dt*1.9;if(stick){f-=stick.dy;r+=stick.dx}
 const l=Math.max(1,Math.hypot(f,r)),v=(key.shift?6:3.1)/l,s=Math.sin(me.yaw),c=Math.cos(me.yaw),k=1-Math.exp(-dt*11);
 me.vx+=((-s*f+c*r)*v-me.vx)*k;me.vz+=((-c*f-s*r)*v-me.vz)*k;me.x+=me.vx*dt;me.z+=me.vz*dt;hit();hit();if(!calm)me.bob+=Math.hypot(me.vx,me.vz)*dt*2.1}
function place(dt=1){const x=Math.abs(me.x),g=me.z>29.7?.085:me.z>9.9?.13:me.z>-42?(x>2.5?.13:0):x>15||me.z<-72||me.z>-44&&x>2.5?.13:-.02;me.y+=(g-me.y)*(1-Math.exp(-dt*14));if(afoot)cam.position.set(me.x,1.62+me.y+Math.sin(me.bob*2)*.016,me.z);else cam.position.set(0,1.14,.98).applyMatrix4(hull);if(hop){hop.k=Math.min(1,hop.k+dt/.9);cam.position.lerpVectors(hop.from,cam.position.clone(),hop.k*hop.k*(3-2*hop.k));if(hop.k===1)hop=null}cam.rotation.set(me.pitch,me.yaw,0);cam.updateMatrixWorld()}
function prompt(){let p=afoot&&pick(0,0,8);if(talk)p=null;else if(!afoot)p=nearDock()?{act:ashore,label:'Step ashore',color:'#e8836b'}:null;else if(!p){const s=cast.find(p=>Math.hypot(me.x-p.x,me.z-p.z)<2.7&&Math.abs(near0(me.yaw,Math.atan2(me.x-p.x,me.z-p.z)))<.95);if(s)p={act:()=>meet(s),label:'Talk to the '+s.name,color:'#ffb45e'};else if(Math.abs(me.x)<1.2&&Math.abs(me.z-DOCK.z)<2.2)p={act:board,label:'Row the boat',color:'#e8836b'}}if(!p&&afoot&&!talk){const id=within(me.x,me.z),s=SHOPS.find(s=>s.id===id);if(s)p={shop:s.id,label:s.name+' notes'}}
 if(p?.label===near?.label&&p?.shop===near?.shop)return;near=p||null;$('go').hidden=!p;if(p){$('go').textContent=(touch?'':'E  ')+(p.act?'':'Open ')+p.label;$('go').style.background=p.color||SHOPS.find(s=>s.id===p.shop).color}}
let last=performance.now(),sum=0,cnt=0,settle=0;const draw=t=>W.draw(t);
function frame(now){if(!self.__stop)requestAnimationFrame(frame);const raw=(now-last)/1000,dt=Math.min(.05,Math.max(0,raw));last=now;if(ui.open&&!dirty)return;dirty=false;
 step(dt);const t=calm?4:now/1000;float(dt,t);folk(dt,t);place(dt);prompt();draw(t);
 if(raw<.2&&!ui.open&&!document.hidden){sum+=raw;if(++cnt===45){const f=cnt/sum;settle++;if(settle>1&&f<34&&level<4){level++;size();settle=0}sum=cnt=0}}}
self.__w={me,boat,float,folk,row,board,ashore,cast,get afoot(){return afoot},get talk(){return talk},walls,within,full,route,place,draw,step,hit,go,W,R,targets,get near(){return near},get level(){return level},set level(v){level=v;size()}};
const h=self.claude?.hot;h?.ready?h.ready(d=>restore(d)):restore(h?.data);requestAnimationFrame(frame);
ui.onchange();for(const id of Object.keys(shut))W.later[id].then(()=>{delete shut[id];if(AT[id])posters();dirty=true},()=>tell('Part of the town did not arrive. Check your connection, then reload the page.'));W.rest()}

import {SHOPS,STARTERS,LOOKS,PICTURES,starters,saveEdits,useEdits,original,named} from './shops.js';
import {canLink,links,link,unlink,load,refresh,waiting,pics,picture,linkPictures} from './obsidian.js';
const $=i=>document.getElementById(i),KEY='lantern-row-notes';
const saved=new Map();let db=null,mode='wait',shop='land',cur=null,editing=false;
export const ui={open:false,onchange(){},onopen(){},onclose(){}};
const say=t=>$('msg').textContent=t;
export function notes(s){const m=new Map(starters().filter(n=>!links.get(n.shop)?.ok&&!(n.own&&[...saved.values()].some(x=>x.shop===n.shop&&!x.gone&&x.id!==n.id))).map(n=>[n.id,n]));for(const[k,v]of saved)m.set(k,v);for(const l of links.values())for(const n of l.notes)m.set(n.id,n);
 return[...m.values()].filter(n=>!n.gone&&(!s||n.shop===s)).sort((a,b)=>a.folder.localeCompare(b.folder,undefined,{numeric:true})||a.title.localeCompare(b.title,undefined,{numeric:true}))}
export const folders=s=>[...new Set(notes(s).map(n=>n.folder))];

// Storage: the artifact's database where there is one, otherwise this browser.
const local=()=>{try{localStorage.setItem(KEY,JSON.stringify([...saved.values()]));return true}catch{return false}};
const ready=(async()=>{
 try{db=self.claude?.use?await claude.use('db'):null}catch{}
 if(db){mode='db';db.collection('notes').onSnapshot(s=>{saved.clear();s.docs.forEach(d=>saved.set(d.id,{...d.data(),id:d.id}));fresh()},()=>say('Saved notes could not be loaded. Reload the page to try again.'))}
 else{mode='local';try{for(const n of JSON.parse(localStorage.getItem(KEY)||'[]'))saved.set(n.id,n)}catch{}fresh()}
})();
async function put(n){await ready;n={at:Date.now(),...n};delete n.own;const{id,...d}=n;if(db)await db.doc('notes/'+id).set(d);saved.set(id,n);if(!db&&!local())throw 0}
function fresh(){ui.onchange();if(ui.open){list();if(!editing)cur&&notes().some(n=>n.id===cur)?read(cur):blank()}}
const where=()=>mode==='db'?'Saved privately to your account.':'Saved in this browser only.';

const el=(t,p={},...k)=>{const e=Object.assign(document.createElement(t),p);e.append(...k);return e};
const fold=new Map();
function list(){const q=$('find').value.trim().toLowerCase(),box=$('items'),top=$('list').scrollTop;box.replaceChildren();let any=0;
 const branch=(key,cls,name,count,open,kids)=>{const d=el('details',{className:cls,open:q?true:fold.get(key)??open},el('summary',{},el('span',{textContent:name}),el('small',{textContent:count})),...kids);d.firstChild.onclick=()=>fold.set(key,!d.open);return d};
 for(const s of SHOPS){const ns=notes(s.id).filter(n=>!q||(n.title+' '+n.folder+' '+n.body).toLowerCase().includes(q));any+=ns.length;if(q&&!ns.length)continue;
  const papers=[...new Set(ns.map(n=>n.folder))].map(f=>{const mine=ns.filter(n=>n.folder===f);return branch(s.id+'/'+f,'paper',f,mine.length,!cur||mine.some(n=>n.id===cur),mine.map(n=>{const b=el('button',{textContent:n.title,onclick:()=>{if(leave())read(n.id)}});b.setAttribute('aria-current',n.id===cur);return b}))});
  const d=branch(s.id,'subject',s.name,ns.length,!shop||s.id===shop,papers.length?papers:[el('p',{className:'meta',textContent:'No notes here yet.'})]);d.style.setProperty('--a',`var(--${s.id})`);box.append(d)}
 if(!any)box.append(el('p',{className:'meta',textContent:q?'No notes match that search.':'No notes here yet. Write one or import some.'}));$('list').scrollTop=top}
let warned=false;
function leave(){if(editing&&editing.dirty&&!warned){warned=true;say('You have unsaved changes. Save them, or press again to discard.');return false}warned=false;editing=false;return true}
function blank(){cur=null;outline();$('trail').textContent='';$('page').replaceChildren(el('p',{className:'meta',textContent:'Pick a note from the list.'}))}
function html(md){md=md.replace(/^---\n[\s\S]*?\n---\n/,'').replace(/!\[\[([^\]|]+)(?:\|[^\]]*)?\]\]/g,(_,a)=>`<span data-img="${a.split('/').pop().replace(/&/g,'&amp;').replace(/"/g,'&quot;').replace(/</g,'&lt;')}"></span>`)
  .replace(/\[\[([^\]|#]+)(?:#[^\]|]*)?(?:\|([^\]]+))?\]\]/g,(_,a,b)=>`[${b||a}](#n-${encodeURIComponent(a.split('/').pop().trim())})`).replace(/==([^=\n]+)==/g,'<mark>$1</mark>');
 return DOMPurify.sanitize(marked.parse(md),{FORBID_TAGS:['style','form','iframe'],FORBID_ATTR:['style','bgcolor','color']})}
let urls=[];
function pictures(b,n){urls.forEach(URL.revokeObjectURL);urls=[];let lost=0;
 b.querySelectorAll('img:not([src^="http"]):not([src^="data:"])').forEach(i=>{const s=document.createElement('span');let f=(i.getAttribute('src')||'').split('/').pop();try{f=decodeURIComponent(f)}catch{}s.dataset.img=f;i.replaceWith(s)});
 b.querySelectorAll('[data-img]').forEach(async s=>{const f=s.dataset.img,h=picture(n.shop,f),name=`(attachment: ${f})`;if(!h){s.textContent=name;if(/\.(png|jpe?g|gif|webp|svg)$/i.test(f))lost++;return}
  s.textContent='Loading picture…';try{const u=URL.createObjectURL(await h.getFile());urls.push(u);s.replaceWith(el('img',{src:u,alt:f}))}catch{s.textContent=name}});
 if(lost&&canLink&&!waiting())b.prepend(el('div',{className:'bar lost'},el('span',{textContent:`${lost} picture${lost===1?' isn’t':'s aren’t'} in the folders you have linked. Choose the folder they are in, or your whole vault, and pictures will show in every note.`}),el('button',{type:'button',textContent:'Choose picture folder',onclick:async()=>{try{say('Looking for pictures…');const k=await linkPictures();if(cur===n.id&&!editing)read(n.id,true);say(`Found ${k} picture${k===1?'':'s'}.`)}catch(e){say(e.name==='AbortError'?'No folder was chosen.':'That folder could not be opened. Try the folder inside it.')}}})))}
// Covers: a gradient, a picture of the town or the reader's own, kept in this browser beside the notes (never written into an Obsidian file).
const covers=new Map(),GRADIENTS={meadow:'120deg,#0f5c4d,#3f9b74 45%,#e9c46a',ember:'120deg,#6d1f2f,#cf5a45 50%,#f4b66a',tide:'120deg,#16305f,#2f74c0 50%,#7fd6e0',plum:'120deg,#4a1d52,#b0447f 50%,#f3a57c',galaxy:'115deg,#120a2e,#4b2a8c 35%,#1f8fa0 65%,#e08a3c',dawn:'120deg,#27325f,#a4508b 50%,#ffb36b',mist:'120deg,#8fa7bd,#c9d6df 50%,#f3e9dc',ink:'120deg,#111a2b,#2b3f5e 60%,#56708f'},usual=id=>LOOKS[SHOPS.find(s=>s.id===id)?.look]?.cover||'meadow',TOWN=['nebula','street','square','history'];
const box=f=>new Promise((y,n)=>{const r=indexedDB.open('lantern-row-covers',1);r.onupgradeneeded=()=>r.result.createObjectStore('c');r.onerror=n;r.onsuccess=()=>{const t=r.result.transaction('c','readwrite');f(t.objectStore('c'));t.oncomplete=()=>{r.result.close();y()};t.onerror=t.onabort=n}});
box(c=>{const r=c.openCursor();r.onsuccess=()=>{const k=r.result;if(k){covers.set(k.key,k.value);k.continue()}}}).then(()=>{if(ui.open&&cur&&!editing)read(cur)}).catch(()=>{});
const paint=(e,c)=>{if(e.dataset.url)URL.revokeObjectURL(e.dataset.url);delete e.dataset.url;let u=c.town&&`./covers/${c.town}.jpg`;if(c.blob)u=e.dataset.url=URL.createObjectURL(c.blob);e.style.background=u?`url("${u}") 50% ${c.y??50}%/cover`:`linear-gradient(${GRADIENTS[c.g]||GRADIENTS.meadow})`};
async function shrink(f){const im=await createImageBitmap(f),k=Math.min(1,1800/im.width),c=el('canvas',{width:im.width*k,height:im.height*k});c.getContext('2d').drawImage(im,0,0,c.width,c.height);return new Promise((y,n)=>c.toBlob(b=>b?y(b):n(),'image/jpeg',.85))}
function cover(n){const c=covers.get(n.id)||{g:usual(n.shop)},e=el('div',{id:'cover',className:c.none?'none':''}),art=el('div',{className:'art'}),tools=el('div',{className:'tools'}),menu=el('div',{id:'covers',hidden:true});if(!c.none)paint(art,c);
 const set=async v=>{try{await box(s=>s.put(v,n.id));covers.set(n.id,v);if(cur===n.id)read(n.id,true)}catch{say('That cover could not be saved. Try again.')}},pick=el('input',{type:'file',accept:'image/*',hidden:true,onchange:async()=>{const f=pick.files[0];if(f)try{await set({blob:await shrink(f),y:50})}catch{say('That picture could not be opened. Try a JPG or PNG.')}}});
 const change=el('button',{textContent:c.none?'Add cover':'Change cover',onclick:()=>{menu.hidden=!menu.hidden;change.setAttribute('aria-expanded',!menu.hidden)}});change.setAttribute('aria-expanded',false);tools.append(change);
 if(c.blob||c.town){const move=el('button',{textContent:'Reposition',onclick:()=>{if(e.classList.toggle('move'))move.textContent='Save position';else set({...c})}});tools.append(move);let from=null;art.onpointerdown=v=>{if(!e.classList.contains('move'))return;from=[v.clientY,c.y??50];art.setPointerCapture(v.pointerId)};art.onpointermove=v=>{if(from){c.y=Math.max(0,Math.min(100,from[1]-(v.clientY-from[0])*.4));art.style.backgroundPositionY=c.y+'%'}};art.onpointerup=()=>from=null}
 const tile=(v,label)=>{const b=el('button',{className:'tile',title:label,onclick:()=>set(v)});b.setAttribute('aria-label',label+' cover');paint(b,v);return b},name=t=>t[0].toUpperCase()+t.slice(1);
 menu.append(el('h3',{textContent:'Colours'}),el('div',{className:'tiles'},...Object.keys(GRADIENTS).map(g=>tile({g},name(g)))),el('h3',{textContent:'Lantern Row'}),el('div',{className:'tiles'},...TOWN.map(t=>tile({town:t,y:t==='nebula'?22:50},t==='nebula'?'Quay':name(t)))),el('div',{className:'bar'},el('button',{textContent:'Use my own picture',onclick:()=>pick.click()}),...(c.none?[]:[el('button',{textContent:'Remove cover',onclick:()=>set({none:true})})])),pick);
 e.append(art,tools,menu);return e}
// Obsidian callouts become coloured boxes, and each main heading a section that folds
function sections(b,n){const first=b.querySelector('h1');if(first&&first.textContent.trim().toLowerCase()===n.title.trim().toLowerCase())first.remove();
 b.querySelectorAll('blockquote').forEach(q=>{const p=q.querySelector('p'),t=p?.firstChild,m=t?.nodeType===3&&/^\[!([\w-]+)\][+-]?[ \t]*([^\n]*)\n?/.exec(t.data);if(!m)return;t.data=t.data.slice(m[0].length);const k=m[1].toLowerCase();q.className='callout';q.dataset.k=/warn|caution|danger|bug|fail|error|attention/.test(k)?'warn':/tip|hint|success|check|done|important/.test(k)?'tip':/quest|help|faq|exam/.test(k)?'ask':'note';q.prepend(el('strong',{textContent:m[2]||k[0].toUpperCase()+k.slice(1)}));if(!p.textContent.trim()&&!p.children.length)p.remove()});
 b.querySelectorAll('table').forEach(t=>{const w=el('div',{className:'scroll'});t.replaceWith(w);w.append(t)});
 const tops=[...b.children].filter(e=>e.tagName==='H2');for(const h of tops){const d=el('details',{open:true,className:'part'});let k=h.nextElementSibling;h.replaceWith(d);d.append(el('summary',{},h));while(k&&!/^H[12]$/.test(k.tagName)&&!k.classList.contains('part')){const x=k.nextElementSibling;d.append(k);k=x}}}
function outline(t){const box=$('toc'),hs=t?[...t.querySelectorAll('h1,h2,h3')].slice(1):[];box.replaceChildren();if(hs.length<2)return;box.append(el('h3',{textContent:'On this page'}));
 const bs=hs.map(h=>{const b=el('button',{textContent:h.textContent,className:h.tagName,onclick:()=>{const d=h.closest('details');if(d)d.open=true;h.scrollIntoView({block:'start',behavior:matchMedia('(prefers-reduced-motion:reduce)').matches?'auto':'smooth'})}});box.append(b);return b});
 const spy=()=>{const y=$('page').getBoundingClientRect().top+90;let i=hs.findLastIndex(h=>h.getBoundingClientRect().top<y);if($('page').scrollTop+$('page').clientHeight>$('page').scrollHeight-4)i=hs.length-1;bs.forEach((b,j)=>b.setAttribute('aria-current',j===Math.max(i,0)))};$('page').onscroll=spy;spy()}
function read(id,stay){const n=notes().find(n=>n.id===id);if(!n)return blank();const y=$('page').scrollTop;cur=id;shop=n.shop;head();editing=false;$('sheet').classList.add('read');
 const words=n.body.split(/\s+/).filter(Boolean).length,t=el('article',{id:'text'},el('p',{className:'meta',textContent:[n.folder,Math.max(1,Math.round(words/220))+' min read'].join(' · ')}),el('h1',{textContent:n.title}));const b=el('div');b.innerHTML=html(n.body);sections(b,n);pictures(b,n);t.append(b);
 b.onclick=e=>{const a=e.target.closest('a[href^="#"]');if(!a)return;e.preventDefault();const h=a.getAttribute('href');if(!h.startsWith('#n-'))return;
  const w=decodeURIComponent(h.slice(3)).toLowerCase(),f=notes().find(x=>x.title.toLowerCase()===w);f?read(f.id):say('That linked note has not been imported yet.')};
 let sure=0;const del=el('button',{textContent:'Delete',onclick:async()=>{if(!sure++){del.textContent='Press again to delete';return}
  try{await put({...n,body:'',gone:true,at:Date.now()});cur=null;$('sheet').classList.remove('read');say('Deleted.');fresh()}catch{say('That could not be deleted. Try again.')}}});
 $('trail').textContent=` / ${n.folder} / ${n.title}`;t.append(el('div',{className:'bar foot'},...(n.linked?[el('span',{className:'meta',textContent:'Live from Obsidian. Edit it there.'})]:[el('button',{textContent:'Edit',onclick:()=>edit(n)}),del])));
 $('page').replaceChildren(cover(n),t);$('page').scrollTop=stay?y:0;outline(t);list()}
// buttons above the text box that put Markdown round what is selected
function writer(b){const put=(a,z='',line)=>()=>{const{selectionStart:i,selectionEnd:j,value:v}=b,at=line?v.lastIndexOf('\n',i-1)+1:i,t=line?v.slice(at,j).split('\n').map(l=>a+l).join('\n'):a+v.slice(i,j)+z;b.focus();b.setRangeText(t,at,j,'end');if(!line&&i===j)b.selectionStart=b.selectionEnd=i+a.length;b.dispatchEvent(new Event('input',{bubbles:true}))};
 return el('div',{className:'bar tools',role:'toolbar',ariaLabel:'Formatting'},...[['Section','## ','',1],['Heading','### ','',1],['Bold','**','**'],['Italic','*','*'],['Highlight','==','=='],['List','- ','',1],['Numbers','1. ','',1],['Key point','> [!tip] Key point\n> ','']].map(([t,...a])=>el('button',{type:'button',textContent:t,onclick:put(...a)})))}
function edit(n,draft){$('sheet').classList.add('read');outline();$('trail').textContent=' / '+(n.title?'Editing '+n.title:'New note');const v=draft||n;
 const f=el('form'),t=el('input',{id:'f-title',value:v.title,required:true}),d=el('input',{id:'f-folder',value:v.folder,required:true}),b=el('textarea',{id:'f-body',value:v.body}),s=el('select',{id:'f-shop'},...SHOPS.map(x=>el('option',{value:x.id,textContent:x.name})));s.value=v.shop;
 const dl=el('datalist',{id:'fl'},...folders(v.shop).map(x=>el('option',{value:x})));d.setAttribute('list','fl');
 const get=()=>({...n,title:t.value.trim(),folder:d.value.trim(),shop:s.value,body:b.value});editing={get,dirty:!!draft};f.oninput=()=>{editing.dirty=true;warned=false};
 f.append(el('label',{},'Title',t),el('label',{},'Paper or topic',d,dl),el('label',{},'Shop',s),el('label',{},'Note',writer(b),b),el('div',{className:'bar'},el('button',{className:'main',textContent:'Save note'}),el('button',{type:'button',textContent:'Cancel',onclick:()=>{if(leave())cur?read(cur):close0()}})));
 f.onsubmit=async e=>{e.preventDefault();const x=get();if(!x.title||!x.folder)return;say('Saving…');try{await put({...x,at:Date.now()});editing=false;if(shop)shop=x.shop;head();cur=x.id;say(where());ui.onchange();read(x.id)}catch{say('That did not save. Your text is still here, so try again.')}};
 $('page').replaceChildren(f);$('page').scrollTop=0}
const close0=()=>{$('sheet').classList.remove('read');blank();list()};
function head(){const s=SHOPS.find(s=>s.id===shop);$('name').textContent=s?s.name:'All notes';$('sheet').style.setProperty('--a',`var(--${s?s.id:'land'})`)}
// each shop's colour, on light paper and on dark
const dye=el('style'),colours=()=>{const v=k=>SHOPS.map(s=>`--${s.id}:${LOOKS[s.look][k]}`).join(';');dye.textContent=`#sheet{${v('light')}}#sheet[data-tone=dark]{${v('dark')}}`};document.body.append(dye);colours();
export function openShop(id,folder){shop=id;ui.open=true;editing=false;cur=null;$('find').value='';head();say('');$('sheet').hidden=false;$('sheet').classList.remove('read');
 const n=notes(id||undefined).find(n=>!folder||n.folder===folder);n&&(folder||innerWidth>700)?read(n.id):close0();ui.onopen();$('shut').focus()}
function shut(){if(!leave())return;ui.open=false;$('sheet').hidden=true;ui.onclose()}
const tone=t=>{$('sheet').dataset.tone=t;$('tone').textContent=t==='dark'?'Light':'Dark';try{localStorage.setItem('lantern-row-tone',t)}catch{}};{let t;try{t=localStorage.getItem('lantern-row-tone')}catch{}tone(t||'light')}
$('tone').onclick=()=>tone($('sheet').dataset.tone==='dark'?'light':'dark');$('menu').onclick=()=>$('menu').setAttribute('aria-expanded',!$('sheet').classList.toggle('wide'));
$('shut').onclick=shut;$('back').onclick=()=>{if(leave())close0()};$('all').onclick=()=>openShop(null);$('find').oninput=list;
$('new').onclick=()=>{if(leave()){cur=null;edit({id:'n'+Date.now().toString(36)+Math.random().toString(36).slice(2,7),shop:shop||'land',folder:folders(shop||'land')[0]||'General',title:'',body:''})}};
addEventListener('keydown',e=>{if(ui.open&&e.key==='Escape')shut()});

// Edit shops: a name, a colour and a set of poster pictures for each of the four. Notes stay where they are.
const page=(title,...k)=>{outline();cur=null;shop=null;head();list();$('trail').textContent=' / '+title;$('sheet').classList.add('read');$('page').replaceChildren(...k);$('page').scrollTop=0};
function shopsPage(){if(!leave())return;const rows=SHOPS.map(s=>{let look=s.look;const i=el('input',{value:s.name,maxLength:24,placeholder:original(s.id).name}),p=el('select',{},...Object.entries(PICTURES).map(([v,t])=>el('option',{value:v,textContent:t}))),box=el('fieldset',{}),shade=()=>box.style.setProperty('--c',LOOKS[look].chip||LOOKS[look].light);p.value=s.pics;
  const dots=Object.keys(LOOKS).map(k=>{const r=el('input',{type:'radio',name:'look-'+s.id,checked:k===look,onchange:()=>{look=k;shade()}}),d=el('span');r.setAttribute('aria-label',k);d.style.setProperty('--c',LOOKS[k].chip||LOOKS[k].light);return el('label',{title:k[0].toUpperCase()+k.slice(1)},r,d)}),looks=el('div',{className:'looks',role:'radiogroup',ariaLabel:'Colour'},...dots);shade();
  box.append(el('label',{},'Name',i),el('div',{},el('p',{textContent:'Colour',style:'margin:0 0 6px;font-weight:500'}),looks),el('label',{},'Poster pictures',p));return{id:s.id,box,get:()=>({name:i.value,look,pics:p.value})}});
 const keep=(all,t)=>{const ok=saveEdits(all);editing=false;colours();namedYet();ui.onchange();shopsPage();say(ok?t:'This browser would not save that. Check that it allows site data.')};
 const f=el('form',{oninput:()=>{editing.dirty=true;warned=false},onsubmit:e=>{e.preventDefault();keep(Object.fromEntries(rows.map(r=>[r.id,r.get()])),'Saved. The signs in the town have changed too.')}},el('div',{},el('h1',{textContent:'Edit shops',style:'font:600 30px/1.2 "Source Serif 4",Georgia,serif;margin:0 0 6px;text-shadow:none'}),el('p',{className:'meta',style:'margin:0',textContent:'Name each shop after a subject or project. The signs, shopfronts, posters and buttons follow. Your notes stay in the same shop.'})),...rows.map(r=>r.box),
  el('div',{className:'bar'},el('button',{className:'main',textContent:'Save shops'}),el('button',{type:'button',textContent:'Put the first names back',onclick:()=>keep({},'The first names are back.')})));page('Edit shops',f);editing={get:()=>null,dirty:false}}
const namedYet=()=>$('edit').classList.toggle('main',!named()&&!saved.size&&!links.size);
$('shops').onclick=shopsPage;$('edit').onclick=()=>{openShop(null);shopsPage()};

// Backup: everything kept in this browser as one file. Linked Obsidian notes stay in Obsidian, and the DeepSeek key is never included.
const EXTRA=['quiz','tone'],store=(k,v)=>{try{return v===undefined?localStorage.getItem('lantern-row-'+k):localStorage.setItem('lantern-row-'+k,v)}catch{return null}};
const asURL=b=>new Promise((y,n)=>{const r=new FileReader;r.onload=()=>y(r.result);r.onerror=n;r.readAsDataURL(b)}),day=()=>new Date().toLocaleDateString('en-CA');
async function backup(){await ready;const c=[];for(const[id,{blob,...v}]of covers)c.push({id,...v,...(blob?{url:await asURL(blob)}:{})});
 const text=JSON.stringify({app:'lantern-row',version:1,made:new Date().toISOString(),notes:[...saved.values()],shops:Object.fromEntries(SHOPS.map(({id,name,look,pics})=>[id,{name,look,pics}])),covers:c,extra:Object.fromEntries(EXTRA.map(k=>[k,store(k)]))}),name=`Lantern Row ${day()}.json`,app=self.webkit?.messageHandlers?.saveFile;
 if(app)await app.postMessage({name,text});else{const a=el('a',{href:URL.createObjectURL(new Blob([text],{type:'application/json'})),download:name});a.click();setTimeout(()=>URL.revokeObjectURL(a.href),6e4)}store('backed',day())}
/** Puts a backup back. A newer page wins over an older one; if it can't tell which is newer, it keeps both. */
async function bringBack(d){if(d?.app!=='lantern-row'||!Array.isArray(d.notes))throw 0;await ready;let n=0,both=0,bad=0;const T=v=>typeof v==='string';
 for(const x of d.notes){if(!T(x?.id)||!/^[\w-]{1,80}$/.test(x.id)||!T(x.title)||!T(x.folder)||!T(x.body)||!SHOPS.some(s=>s.id===x.shop))continue;const v={id:x.id,shop:x.shop,folder:x.folder,title:x.title,body:x.body,at:Number(x.at)||1,...(x.gone?{gone:true}:{})},o=saved.get(v.id),same=o&&['shop','folder','title','body'].every(k=>o[k]===v[k])&&!o.gone===!v.gone;
  if(same||(o&&(o.at||1)>v.at)||(o&&v.gone&&(o.at||1)===v.at))continue;if(o&&!o.gone&&(o.at||1)===v.at){v.id+='-b'+hash(v.body);v.title+=' (from backup)';if(saved.has(v.id))continue;both++}try{await put(v);n++}catch{bad++}}
 for(const c of Array.isArray(d.covers)?d.covers:[]){if(!T(c?.id)||covers.has(c.id))continue;const v={};if(c.none)v.none=true;if(Object.hasOwn(GRADIENTS,c.g))v.g=c.g;if(TOWN.includes(c.town))v.town=c.town;if(Number.isFinite(c.y))v.y=c.y;if(T(c.url)&&/^data:image\/(jpeg|png|webp);base64,/.test(c.url))try{v.blob=await(await fetch(c.url)).blob()}catch{}if(Object.keys(v).length)try{await box(s=>s.put(v,c.id));covers.set(c.id,v)}catch{}}
 if(!named()&&d.shops){saveEdits(d.shops);colours()}for(const k of EXTRA)if(T(d.extra?.[k])&&store(k)==null)store(k,d.extra[k]);namedYet();ui.onchange();return{n,both,bad}}
function backupPage(){if(!leave())return;const last=store('backed'),pick=el('input',{type:'file',accept:'.json,application/json',hidden:true,onchange:async()=>{const f=pick.files[0];pick.value='';if(!f)return;say('Restoring…');try{const r=await bringBack(JSON.parse(await f.text()));list();say(r.n?`Restored ${r.n} page${r.n===1?'':'s'}.${r.both?` ${r.both} differed from what was here, so both are kept.`:''}${r.bad?` ${r.bad} did not fit in this browser’s storage.`:''}`:r.bad?'Those pages did not fit in this browser’s storage.':'Everything in that backup was already here.')}catch{say('That is not a Lantern Row backup file.')}}});
 page('Back up or restore',el('form',{onsubmit:e=>e.preventDefault()},el('h3',{textContent:'Back up',style:'margin:14px 0 0'}),el('p',{className:'meta',style:'margin:0',textContent:`Saves your notes, covers, shop names and quiz run as one file. Notes linked from Obsidian stay in Obsidian, so they are not in it. ${last?'Last backup from here: '+last+'.':'You have not made a backup here yet.'}`}),
  el('button',{type:'button',className:'main',textContent:'Save a backup file',onclick:async()=>{try{await backup();backupPage();say('Backup saved.')}catch(e){say(/cancelled/.test(e?.message??e)?'No backup was saved.':'The backup could not be saved. Try again.')}}}),
  el('h3',{textContent:'Restore',style:'margin:18px 0 0'}),el('p',{className:'meta',style:'margin:0',textContent:'Use a backup file to move to another browser or device. Newer pages here are never replaced by older ones.'}),el('button',{type:'button',textContent:'Choose a backup file',onclick:()=>pick.click()}),pick))}
$('backup').onclick=backupPage;ready.then(namedYet);navigator.storage?.persist?.().catch(()=>{});

// Import: loose files go under one topic; a folder keeps its subfolders as papers or topics.
$('imp').onclick=()=>{if(!leave())return;outline();$('trail').textContent=' / Link or import';$('sheet').classList.add('read');cur=null;const to=el('select',{id:'i-shop'},...SHOPS.map(x=>el('option',{value:x.id,textContent:x.name}))),d=el('input',{id:'i-folder',value:folders(shop||'land')[0]||'General'});to.value=shop||'land';
 const go=(inp,useDir)=>{inp.value='';inp.onchange=()=>take([...inp.files],to.value,d.value.trim()||'General',useDir);inp.click()};
 $('page').replaceChildren(el('form',{onsubmit:e=>e.preventDefault()},el('label',{},'Which shop?',to),linkBox(to),el('h3',{textContent:'Import a copy of a folder',style:'margin:14px 0 0'}),el('p',{className:'meta',style:'margin:0',textContent:'Each subfolder becomes its own paper or topic. Works on a computer.'}),el('button',{type:'button',className:'main',textContent:'Choose a folder',onclick:()=>go($('folder'),true)}),
  el('h3',{textContent:'A few files',style:'margin:18px 0 0'}),el('label',{},'Paper or topic',d),el('button',{type:'button',textContent:'Choose .md or .txt files',onclick:()=>go($('files'),false)}),el('p',{className:'meta',textContent:'Importing the same file again updates it. Images and PDFs are skipped.'})))};
function linkBox(to){const box=el('div',{style:'display:grid;gap:10px'});const show=()=>{const l=links.get(to.value);box.replaceChildren(el('h3',{textContent:'Link an Obsidian folder',style:'margin:14px 0 0'}),
  el('p',{className:'meta',style:'margin:0',textContent:!canLink?'Live linking needs Chrome or Edge on a computer, with the site running on its own address. You can still import a copy below.':l?`Linked to “${l.name}”. ${l.ok?l.notes.length+' notes, updated whenever you come back to this page.':'Waiting for permission.'}`:'Stays up to date with Obsidian. Each subfolder becomes its own poster. Your files are only read, never changed.'}));
  if(!canLink)return;box.append(el('button',{type:'button',className:'main',textContent:l?'Switch to another folder':'Choose the folder to link',onclick:async()=>{const id=to.value;try{say('Reading the folder…');const x=await link(id);show();ui.onchange();list();say(`Linked “${x.name}”: ${x.notes.length} notes.`)}catch(e){say(e.name==='AbortError'?'No folder was linked.':'That folder could not be linked. Try the folder inside it, or import a copy.')}}}));
  if(l)box.append(el('button',{type:'button',textContent:'Unlink',onclick:async()=>{await unlink(to.value);show();ui.onchange();list();say('Unlinked. Nothing in your folder was changed.')}}))};to.addEventListener('change',show);show();return box}
const again=async ask=>{const c=await refresh(ask);$('relink').hidden=!waiting();if(c)fresh()};
(async()=>{try{await load();{if(links.size||pics.handle)await again(false);let t=0;const back=()=>{if(document.visibilityState==='visible'&&Date.now()-t>1500){t=Date.now();again(false)}};addEventListener('focus',back);document.addEventListener('visibilitychange',back)}}catch{}})();
$('relink').onclick=()=>again(true);
const hash=s=>{let a=5381,b=52711;for(const c of s){const k=c.codePointAt(0);a=(a*33^k)>>>0;b=(b*31+k)>>>0}return a.toString(36)+b.toString(36)};
async function take(fs,to,topic,dir){fs=fs.filter(f=>/\.(md|markdown|txt)$/i.test(f.name)&&!/(^|\/)\./.test(f.webkitRelativePath||''));if(!fs.length)return say('No .md or .txt files were found there.');
 let ok=0,bad=0;for(const f of fs){const p=(f.webkitRelativePath||f.name).split('/');const fold=dir?(p.length>2?p[1]:p[0]):topic,title=f.name.replace(/\.[^.]+$/,'');
  say(`Importing ${ok+bad+1} of ${fs.length}…`);try{await put({id:'i'+hash(to+'/'+(dir?p.join('/'):topic+'/'+f.name)),shop:to,folder:fold,title,body:await f.text()});ok++}catch{bad++}}
 // Clear untouched starter pages from a shop once it has real notes.
 if(ok)for(const s of STARTERS)if(s.shop===to&&!saved.has(s.id)&&(to==='land'))try{await put({...s,body:'',gone:true})}catch{}
 shop=to;head();editing=false;close0();ui.onchange();say(`Imported ${ok} note${ok===1?'':'s'}.${bad?` ${bad} could not be saved.`:''} ${where()}`)}

const hot=self.claude?.hot;hot?.snapshot?.(()=>({shop,cur,open:ui.open,draft:editing&&editing.dirty?editing.get():null,at:ui.at?.()}));
export const restore=d=>{if(d?.at)ui.to?.(d.at);if(d?.open){openShop(d.shop);if(d.draft){cur=d.cur;edit(d.draft,d.draft)}else if(d.cur)read(d.cur)}};

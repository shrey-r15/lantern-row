// Live, read-only link between a shop and a folder on this computer (Chrome or Edge, on localhost or https).
// Folder handles are remembered in IndexedDB. Nothing is uploaded and nothing in the folder is ever changed.
export const canLink=!!self.showDirectoryPicker&&self===self.top&&isSecureContext;
export const links=new Map();// shop id -> {handle,name,notes,images,ok}
// One more folder for pictures kept outside the linked ones, as Obsidian's attachments folder often is. Only its pictures are used.
const PICS='@pictures';export const pics={handle:null,images:new Map(),ok:false};
const open=()=>new Promise((y,n)=>{const r=indexedDB.open('lantern-row-links',1);r.onupgradeneeded=()=>r.result.createObjectStore('dirs');r.onsuccess=()=>y(r.result);r.onerror=()=>n(r.error)});
const idb=async(m,...a)=>{const d=await open();return new Promise((y,n)=>{const r=d.transaction('dirs',m==='get'||m==='getAllKeys'?'readonly':'readwrite').objectStore('dirs')[m](...a);r.onsuccess=()=>{y(r.result);d.close()};r.onerror=()=>{n(r.error);d.close()}})};
const allowed=async(h,ask)=>{const o={mode:'read'};return await h.queryPermission(o)==='granted'||(ask&&await h.requestPermission(o)==='granted')};
const cache=new Map(),key=f=>f.normalize('NFC').toLowerCase();
export const picture=(shop,f)=>links.get(shop)?.images.get(key(f))||pics.images.get(key(f));
async function walk(dir,path,out){for await(const h of dir.values()){if(h.name.startsWith('.'))continue;const p=[...path,h.name];
 if(h.kind==='directory')await walk(h,p,out);else if(/\.(md|markdown|txt)$/i.test(h.name))out.files.push([h,p]);else if(/\.(png|jpe?g|gif|webp|svg)$/i.test(h.name))out.images.set(key(h.name),h)}return out}
async function scan(shop,l){const out=await walk(l.handle,[],{files:[],images:new Map()}),notes=[];
 for(const[h,p]of out.files){try{const f=await h.getFile(),id='link-'+shop+'-'+p.join('/');let c=cache.get(id);if(!c||c.at!==f.lastModified||c.size!==f.size)cache.set(id,c={at:f.lastModified,size:f.size,body:await f.text()});
  notes.push({id,shop,linked:true,path:p.join('/'),folder:p.length>1?p[0]:l.name,title:h.name.replace(/\.[^.]+$/,''),body:c.body})}catch{}}// a file moved mid-scan is picked up next time
 const sig=JSON.stringify(notes.map(n=>[n.id,cache.get(n.id).at,cache.get(n.id).size]));const changed=sig!==l.sig||!l.ok;Object.assign(l,{notes,images:out.images,sig,ok:true});return changed}
export async function link(shop){const handle=await showDirectoryPicker({id:'notes-'+shop,mode:'read'});const l={handle,name:handle.name,notes:[],images:new Map()};await scan(shop,l);links.set(shop,l);await idb('put',handle,shop);return l}
async function look(){const{images}=await walk(pics.handle,[],{files:[],images:new Map()}),changed=!pics.ok||[...images.keys()].join('/')!==[...pics.images.keys()].join('/');Object.assign(pics,{images,ok:true});return changed}
export async function linkPictures(){const handle=await showDirectoryPicker({id:'pictures',mode:'read'}),old=pics.handle;pics.handle=handle;try{await look()}catch(e){pics.handle=old;throw e}await idb('put',handle,PICS);return pics.images.size}
export async function unlink(shop){links.delete(shop);await idb('delete',shop)}
export async function load(){if(!canLink)return;for(const k of await idb('getAllKeys')){const handle=await idb('get',k);if(k===PICS)pics.handle=handle;else links.set(k,{handle,name:handle.name,notes:[],images:new Map(),ok:false})}}
let busy=false;
// Rereads every linked folder. With ask=true (from a click) the browser may ask for permission again.
export async function refresh(ask){if(busy)return false;busy=true;let changed=false;try{for(const[k,l]of links)try{if(await allowed(l.handle,ask))changed=await scan(k,l)||changed;else if(l.ok){l.ok=false;l.notes=[];l.sig='';changed=true}}catch{if(l.ok){l.ok=false;l.notes=[];l.sig='';changed=true}}
 if(pics.handle)try{if(await allowed(pics.handle,ask))changed=await look()||changed;else pics.ok=false}catch{pics.ok=false;if(ask){pics.handle=null;changed=true}}}finally{busy=false}return changed}
export const waiting=()=>[...links.values()].some(l=>!l.ok)||!!pics.handle&&!pics.ok;

// The four shops and the notes they start with. Readers rename and repaint them on the site ("Edit shops"); that is kept in their browser, not here.
export const SHOPS=[
 {id:'land',name:'Land Economy',sub:'Papers and lecture notes',color:'#ffb45e',look:'green'},
 {id:'history',name:'History',sub:'Reading and ideas',color:'#ff7a5c',look:'red'},
 {id:'ai',name:'AI',sub:'Models, tools, questions',color:'#5fdcff',look:'blue'},
 {id:'projects',name:'Projects',sub:'Things being built',color:'#ff8fc4',look:'plum'}];
const paper=(n,t='')=>({id:'starter-paper'+n,shop:'land',folder:'Paper '+n,title:'Start here',body:`This shelf is ready for your Paper ${n}${t} notes.\n\nPress **Link or import** above to bring in your Obsidian folder, or **Edit** to type over this page.`});
export const STARTERS=[paper(10),paper(14),paper(15),paper(17),
 {id:'starter-hist',shop:'history',folder:'Samples',title:'Reading a source',body:`*Sample note. Edit or delete it.*\n\nFour questions to ask of any historical source:\n\n1. **Who** made it, and what did they want?\n2. **When** was it made, compared with the event?\n3. **Who for?** A diary and a speech lie in different ways.\n4. **What is missing?** Whose view never got written down?`},
 {id:'starter-ai',shop:'ai',folder:'Samples',title:'How a language model writes',body:`*Sample note. Edit or delete it.*\n\nA language model turns text into tokens, then predicts the next token again and again.\n\n- **Training** adjusts its weights so that its guesses match real text.\n- **Attention** lets each token look back at the earlier ones that matter to it.\n- **Sampling** picks from the likely next tokens, which is why answers vary.`},
 ...['SpotMe','Kaizen','Real estate platform'].map((t,i)=>({id:'starter-proj'+i,shop:'projects',folder:t,title:'Overview',body:`## What it is\n\n## Where it's up to\n\n## Next step\n`}))];

// Colours a shop can have: its button, its notes on light and dark paper, the paint on the shopfront (linear light) and the usual cover of its notes. Light paint has dark lettering (ink).
export const LOOKS={green:{color:'#7fe0b4',light:'#1a7057',dark:'#6cc7a5',paint:[.012,.05,.036],cover:'meadow'},red:{color:'#ff7a5c',light:'#a83c2c',dark:'#f09480',paint:[.085,.012,.011],cover:'ember'},
 blue:{color:'#5fdcff',light:'#2459a8',dark:'#86b4f5',paint:[.012,.026,.062],cover:'tide'},plum:{color:'#ff8fc4',light:'#8d3673',dark:'#e092c6',paint:[.05,.013,.04],cover:'plum'},
 gold:{color:'#ffc65c',light:'#83580f',dark:'#e8bd6c',paint:[.17,.085,.012],cover:'dawn',chip:'#c48d2e',ink:1},teal:{color:'#6be0e0',light:'#0d6672',dark:'#76ccd9',paint:[.006,.055,.065],cover:'tide'},
 grey:{color:'#c3cfe0',light:'#47546a',dark:'#b5c1d4',paint:[.045,.055,.07],cover:'ink'},cream:{color:'#f3e2b8',light:'#6f5d38',dark:'#dccba0',paint:[.42,.35,.24],cover:'mist',chip:'#d8c598',ink:1}};
// Sets of pictures for the posters (drawn in world.js).
export const PICTURES={land:'Land and buildings',history:'History',ai:'Computers',projects:'Making things',science:'Science',words:'Books and writing',maths:'Maths',arts:'Art and music'};
const KEY='lantern-row-shops',FIRST=SHOPS.map(s=>({...s,pics:s.id}));
/** A shop as it was before the reader changed it. */
export const original=id=>FIRST.find(s=>s.id===id);
let edits={};
/** Uses these changes, {shop id: {name, look, pics}}. Only what differs from the shop's first form counts, so {} puts everything back. */
export function useEdits(all){edits={};SHOPS.forEach((s,i)=>{const f=FIRST[i],e=all?.[s.id]||{},name=String(e.name||'').replace(/\s+/g,' ').trim().slice(0,24)||f.name,look=Object.hasOwn(LOOKS,e.look)?e.look:f.look,pics=Object.hasOwn(PICTURES,e.pics)?e.pics:f.pics;
  Object.assign(s,f,{name,look,pics,color:look===f.look?f.color:LOOKS[look].color});if(name!==f.name||look!==f.look||pics!==f.pics)edits[s.id]={name,look,pics}})}
export const saveEdits=all=>{useEdits(all);try{localStorage.setItem(KEY,JSON.stringify(edits));return true}catch{return false}};
/** True once this browser has been through "Edit shops", even if nothing was changed. */
export const named=()=>{try{return localStorage.getItem(KEY)!=null}catch{return true}};
const renamed=id=>SHOPS.find(s=>s.id===id).name!==original(id).name;
/** The starter pages that suit the shops as they are now: a renamed shop gets one plain page in place of its samples. */
export const starters=()=>[...STARTERS.filter(n=>!renamed(n.shop)),...SHOPS.filter(s=>renamed(s.id)).map(s=>({id:'starter-own-'+s.id,own:true,shop:s.id,folder:'General',title:'Start here',body:`This shop is ready for your ${s.name} notes.\n\nPress **New note** to write one, or **Link or import** to bring in a folder. Each folder or topic becomes a poster on the back wall.`}))];
{let e;try{e=JSON.parse(localStorage.getItem(KEY)||'{}')}catch{}useEdits(e)}

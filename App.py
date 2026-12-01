import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(page_title="Seema TVS Member Register", layout="wide")

html_code = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Seema TVS member register</title>
<style>
*{box-sizing:border-box}
body{margin:0;font:15px/1.45 system-ui,-apple-system,"Segoe UI",sans-serif;background:#f3f2ee;color:#1a1a18}
header{background:#1a1a18;color:#fff;padding:14px 16px;border-bottom:4px solid #fac775}
h1{margin:0;font-size:19px;font-weight:600}
header small{color:#b4b2a9}
main{max-width:720px;margin:0 auto;padding:12px}
.stats{display:grid;grid-template-columns:repeat(4,1fr);gap:8px;margin-bottom:12px}
.stat{background:#fff;border-radius:8px;padding:8px 4px;text-align:center}
.stat b{display:block;font-size:20px}
.stat span{font-size:12px;color:#5f5e5a}
.box{background:#fff;border-radius:8px;padding:12px;margin-bottom:12px}
summary{cursor:pointer;font-weight:600}
form{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-top:10px}
form label{display:flex;flex-direction:column;font-size:13px;color:#5f5e5a;gap:3px}
form .wide{grid-column:1/-1}
input,select,button,.btn{font:inherit;padding:9px 10px;border:1px solid #c9c7bf;border-radius:8px;background:#fff;color:#1a1a18}
button,.btn{cursor:pointer;background:#1a1a18;color:#fff;border-color:#1a1a18;display:inline-block}
button.sec,.btn.sec{background:#fff;color:#1a1a18;border-color:#c9c7bf}
button:focus-visible,input:focus-visible,select:focus-visible,summary:focus-visible{outline:3px solid #ba7517;outline-offset:2px}
.row{display:flex;gap:8px}
.row input{flex:1;min-width:0}
.warn{background:#fff3d6;border:1px solid #ba7517;border-radius:8px;padding:10px;margin-bottom:12px}
.m{background:#fff;border-radius:8px;padding:12px;margin-bottom:10px;border-left:6px solid #888780}
.m.Member{border-left-color:#1a1a18}
.m.Gold{border-left-color:#6b1020}
.top{display:flex;justify-content:space-between;align-items:center;gap:8px}
.tag{font-size:12px;padding:2px 10px;border-radius:12px;background:#e8e6df}
.tag.Member{background:#1a1a18;color:#fff}
.tag.Gold{background:#6b1020;color:#fac775}
.meta{margin-top:4px;color:#444441;display:flex;flex-wrap:wrap;gap:4px 14px}
.st{font-weight:600}
.st.ok{color:#27500a}
.st.soon{color:#854f0b}
.st.bad{color:#a32d2d}
.acts{display:flex;gap:8px;margin-top:10px;flex-wrap:wrap}
.acts button{padding:7px 12px}
.empty{text-align:center;color:#5f5e5a;padding:24px 0}
.note{font-size:13px;color:#5f5e5a}
a{color:inherit}
@media(max-width:420px){.stats{grid-template-columns:1fr 1fr}}
</style>
</head>
<body>
<header><h1>Seema TVS member register</h1><small>Service cards: Basic, Member, Gold</small></header>
<main>
<div id="warn" class="warn" hidden></div>
<div class="stats" id="stats"></div>

<details class="box" id="addbox" open>
<summary>Add a member</summary>
<form id="f">
<label class="wide">Name<input name="name" required autocomplete="off"></label>
<label>Phone (10 digits)<input name="phone" type="tel" inputmode="numeric" required></label>
<label>Bike registration no.<input name="bike" required autocomplete="off"></label>
<label>Tier<select name="tier"><option>Basic</option><option selected>Member</option><option>Gold</option></select></label>
<label>Card date<input name="start" type="date" required></label>
<label>Fee paid (₹)<input name="paid" type="number" min="0" required></label>
<button class="wide" type="submit">Save member</button>
</form>
</details>

<div class="box row">
<input id="q" type="search" placeholder="Search name, phone, bike or card no.">
<select id="flt"><option value="all">All</option><option value="soon">Expiring soon</option><option value="active">Active</option><option value="expired">Expired</option></select>
</div>

<div id="list"></div>

<details class="box" id="syncbox">
<summary>Google Sheets sync <span id="sync" class="note"></span></summary>
<form id="sf">
<label class="wide">Web app link<input name="url" placeholder="https://script.google.com/macros/s/.../exec" autocomplete="off"></label>
<label>PIN<input name="pin" type="password" autocomplete="off"></label>
<button type="submit" style="align-self:end">Connect</button>
</form>
</details>

<div class="box">
<div class="row" style="flex-wrap:wrap">
<button id="bk">Back up now</button>
<button id="csv" class="sec">Export CSV</button>
<label class="btn sec">Restore backup<input id="imp" type="file" accept=".json" hidden></label>
</div>
<p class="note">Members are saved in this browser and, once connected, in your Google Sheet, which updates every 30 seconds and after each change. Changes made while offline are sent when the internet returns. A weekly backup file is still a good idea. Never upload backups to a public GitHub repository, because they contain phone numbers.</p>
</div>
</main>

<script>
/* ---- Settings: change prices and rules here ---- */
const CFG={
  prices:{Basic:{new:0,renew:0,late:0},Member:{new:499,renew:449,late:499},Gold:{new:749,renew:699,late:749}},
  prefix:{Basic:'SB',Member:'SM',Gold:'SG'},
  graceDays:0,   // days after expiry that still count as an on-time renewal
  soonDays:30    // "expiring soon" window
};
const KEY='seema_tvs_members_v1';

const $=s=>document.querySelector(s);
const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const pad=n=>String(n).padStart(2,'0');
const iso=d=>d.getFullYear()+'-'+pad(d.getMonth()+1)+'-'+pad(d.getDate());
const parse=s=>{const[a,b,c]=s.split('-').map(Number);return new Date(a,b-1,c)};
const today=()=>iso(new Date());
const addYear=s=>{const d=parse(s);d.setFullYear(d.getFullYear()+1);return iso(d)};
const daysLeft=s=>Math.round((parse(s)-parse(today()))/864e5);

const blank=()=>({members:[],counters:{},lastBackup:null});
function load(){try{return JSON.parse(localStorage.getItem(KEY))||blank()}catch(e){return blank()}}
function save(){try{localStorage.setItem(KEY,JSON.stringify(db))}catch(e){alert('Could not save. Use "Back up now" before closing this page.')}}
let db=load();
try{navigator.storage&&navigator.storage.persist&&navigator.storage.persist()}catch(e){}

function status(m){const d=daysLeft(m.expiry);
  return d<0?['Expired','bad']:d<=CFG.soonDays?['Expires in '+d+(d===1?' day':' days'),'soon']:['Active','ok']}

function card(m){const[s,c]=status(m);
  return `<div class="m ${m.tier}"><div class="top"><b>${esc(m.name)}</b><span class="tag ${m.tier}">${m.tier}</span></div>
  <div class="meta"><span>Card ${esc(m.card)}</span><span>Bike ${esc(m.bike)}</span><a href="tel:${esc(m.phone)}">${esc(m.phone)}</a></div>
  <div class="meta"><span>Valid till ${m.expiry}</span><span class="st ${c}">${s}</span><span>Visits: ${m.visits}</span></div>
  <div class="acts"><button data-a="renew" data-id="${m.id}">Renew</button><button class="sec" data-a="visit" data-id="${m.id}">Add visit</button><button class="sec" data-a="del" data-id="${m.id}">Delete</button></div></div>`}

function render(){
  const ms=db.members,mo=today().slice(0,7);
  const soon=ms.filter(m=>{const d=daysLeft(m.expiry);return d>=0&&d<=CFG.soonDays}).length;
  const act=ms.filter(m=>daysLeft(m.expiry)>=0).length;
  const fees=ms.reduce((t,m)=>t+m.history.filter(h=>h.date.startsWith(mo)).reduce((a,h)=>a+h.amount,0),0);
  $('#stats').innerHTML=[['Active',act],['Expiring soon',soon],['Expired',ms.length-act],['Fees this month','₹'+fees]]
    .map(([l,v])=>`<div class="stat"><b>${v}</b><span>${l}</span></div>`).join('');
  const w=$('#warn'),age=db.lastBackup?-daysLeft(db.lastBackup):null;
  if(ms.length&&(age===null||age>7)){w.hidden=false;w.textContent=age===null?'No backup yet. Press "Back up now" at the bottom of the page.':'Last backup was '+age+' days ago. Press "Back up now" at the bottom of the page.'}
  else w.hidden=true;
  const q=$('#q').value.trim().toLowerCase(),f=$('#flt').value;
  const rows=ms.filter(m=>{const d=daysLeft(m.expiry);
    if(f==='active'&&d<0)return false;
    if(f==='soon'&&!(d>=0&&d<=CFG.soonDays))return false;
    if(f==='expired'&&d>=0)return false;
    return !q||[m.name,m.phone,m.bike,m.card].join(' ').toLowerCase().includes(q)})
    .sort((a,b)=>a.expiry.localeCompare(b.expiry));
  $('#list').innerHTML=rows.length?rows.map(card).join(''):'<p class="empty">'+(ms.length?'No members match this search.':'No members yet. Add the first one above.')+'</p>';
}

function renew(m){
  const tier=m.tier==='Basic'?'Member':m.tier;
  const onTime=daysLeft(m.expiry)>=-CFG.graceDays,p=CFG.prices[tier];
  const a=prompt('Renew '+m.name+' as '+tier+'. Fee in rupees:',onTime?p.renew:p.late);
  if(a===null)return;
  m.tier=tier;
  m.expiry=addYear(onTime?m.expiry:today());
  m.history.push({date:today(),type:onTime?'renewal':'late renewal',amount:+a||0});
}

$('#list').onclick=e=>{
  const b=e.target.closest('button');if(!b)return;
  const m=db.members.find(x=>x.id===b.dataset.id);if(!m)return;
  if(b.dataset.a==='visit'){m.visits++;q({a:'upsert',m})}
  else if(b.dataset.a==='renew'){renew(m);q({a:'upsert',m})}
  else if(b.dataset.a==='del'){if(!confirm('Delete '+m.name+' ('+m.card+')? This cannot be undone.'))return;db.members=db.members.filter(x=>x!==m);q({a:'delete',id:m.id})}
  save();render();flush();
};

function setDefaults(){$('#f').start.value=today();$('#f').paid.value=CFG.prices[$('#f').tier.value].new}
$('#f').tier.onchange=()=>{$('#f').paid.value=CFG.prices[$('#f').tier.value].new};
$('#f').onsubmit=e=>{
  e.preventDefault();
  const v=Object.fromEntries(new FormData(e.target));
  v.phone=v.phone.replace(/\D/g,'');
  v.bike=v.bike.toUpperCase().replace(/\s+/g,'');
  if(v.phone.length!==10){alert('Enter a 10-digit phone number.');return}
  const dup=db.members.find(m=>m.bike===v.bike&&daysLeft(m.expiry)>=0);
  if(dup&&!confirm(v.bike+' already has an active card ('+dup.card+'). Add another anyway?'))return;
  const pre=CFG.prefix[v.tier];
  const n=Math.max(db.counters[v.tier]||0,...db.members.map(m=>m.card.startsWith(pre+'-')?+m.card.slice(3)||0:0))+1;db.counters[v.tier]=n;
  db.members.push({id:String(Date.now()),card:CFG.prefix[v.tier]+'-'+String(n).padStart(4,'0'),
    name:v.name.trim(),phone:v.phone,bike:v.bike,tier:v.tier,start:v.start,expiry:addYear(v.start),visits:0,
    history:[{date:v.start,type:'new',amount:+v.paid||0}]});
  q({a:'upsert',m:db.members[db.members.length-1]});
  save();e.target.reset();setDefaults();render();flush();
};

function dl(name,text,type){const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([text],{type}));a.download=name;a.click()}
$('#bk').onclick=()=>{db.lastBackup=today();save();dl('seema-tvs-members-'+today()+'.json',JSON.stringify(db,null,1),'application/json');render()};
$('#csv').onclick=()=>{
  const h=['card','name','phone','bike','tier','start','expiry','visits','total_paid'];
  const rows=db.members.map(m=>[m.card,m.name,m.phone,m.bike,m.tier,m.start,m.expiry,m.visits,m.history.reduce((a,x)=>a+x.amount,0)]);
  dl('members-'+today()+'.csv',[h,...rows].map(r=>r.map(x=>'"'+String(x).replace(/"/g,'""')+'"').join(',')).join('\n'),'text/csv');
};
$('#imp').onchange=e=>{
  const f=e.target.files[0];if(!f)return;
  const r=new FileReader();
  r.onload=()=>{try{
    const d=JSON.parse(r.result);if(!Array.isArray(d.members))throw 0;
    if(!confirm('Replace current data with '+d.members.length+' members from this backup?'))return;
    db={members:d.members,counters:d.counters||{},lastBackup:d.lastBackup||null};d.members.forEach(m=>q({a:'upsert',m}));save();render();flush();
  }catch(x){alert('That file is not a valid backup.')}};
  r.readAsText(f);e.target.value='';
};
$('#q').oninput=render;$('#flt').onchange=render;

/* ---- Google Sheets sync ---- */
const SKEY='seema_tvs_sync_v1';
let sync;try{sync=JSON.parse(localStorage.getItem(SKEY))||{}}catch(e){sync={}}
sync.queue=sync.queue||[];
const saveSync=()=>{try{localStorage.setItem(SKEY,JSON.stringify(sync))}catch(e){}};
function q(op){sync.queue.push(op);saveSync()}
const setStatus=t=>{$('#sync').textContent=t?'- '+t:''};

async function call(body){
  const r=await fetch(sync.url,{method:'POST',headers:{'Content-Type':'text/plain;charset=utf-8'},body:JSON.stringify(Object.assign({key:sync.pin},body))});
  const j=await r.json();
  if(!j.ok)throw new Error(j.error||'Sync failed');
  return j;
}
function applyQueue(list){
  sync.queue.forEach(op=>{
    if(op.a==='delete')list=list.filter(x=>x.id!==op.id);
    else{const i=list.findIndex(x=>x.id===op.m.id);if(i<0)list.push(op.m);else list[i]=op.m}
  });
  return list;
}
let busy=false;
async function flush(){
  if(!sync.url||busy)return;
  busy=true;
  try{
    while(sync.queue.length){
      const op=sync.queue[0];
      const j=await call(op.a==='delete'?{action:'delete',id:op.id}:{action:'upsert',member:op.m});
      if(j.member){const i=db.members.findIndex(x=>x.id===j.member.id);if(i>=0)db.members[i]=j.member}
      sync.queue.shift();saveSync();
    }
    const j=await call({action:'list'});
    db.members=applyQueue(j.members);save();render();
    setStatus('Synced '+new Date().toLocaleTimeString([],{hour:'2-digit',minute:'2-digit'}));
  }catch(e){
    setStatus((sync.queue.length?sync.queue.length+' changes waiting. ':'')+'Not synced: '+e.message);
  }finally{busy=false}
}
$('#sf').onsubmit=async e=>{
  e.preventDefault();
  const f=e.target,url=f.url.value.trim(),pin=f.pin.value.trim(),old={url:sync.url,pin:sync.pin};
  if(!/^https:\/\/script\.google\.com\//.test(url)){alert('Paste the Web app link. It starts with https://script.google.com/');return}
  setStatus('Connecting...');
  try{
    sync.url=url;sync.pin=pin;
    const j=await call({action:'list'});
    if(!j.members.length&&db.members.length)db.members.forEach(m=>q({a:'upsert',m}));
    else if(j.members.length&&db.members.length&&!confirm('The sheet already has '+j.members.length+' members. Replace this browser\'s list with the sheet?')){sync.url=old.url;sync.pin=old.pin;setStatus('');return}
    saveSync();
    await flush();
  }catch(err){sync.url=old.url;sync.pin=old.pin;setStatus('Could not connect: '+err.message)}
};
$('#sf').url.value=sync.url||'';$('#sf').pin.value=sync.pin||'';
setInterval(flush,30000);
addEventListener('online',flush);
document.addEventListener('visibilitychange',()=>{if(!document.hidden)flush()});

setDefaults();render();
setStatus(sync.url?'':'Not connected. Data is only in this browser');
flush();
</script>
</body>
</html>"""

components.html(html_code, height=950, scrolling=True)

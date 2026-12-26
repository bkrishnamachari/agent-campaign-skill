// Percent done over time. index.html calls makePace once and pace() on every redraw.
// The line is worked out from each check's `at` and each item's `verified_at`.
window.makePace=({$,E,L,ACT,f1,put,checks,names,now:NOW,mins:MINS,data})=>{
let S0=0;const STALL=36e5; // S0 is the campaign's started_at, read again on every redraw
const setup=()=>{const {camp,items}=data(),all=items.flatMap(i=>checks(i).map(c=>Date.parse(c.at))).filter(t=>t);S0=Date.parse(camp.started_at)||Math.min(NOW()-36e5,...all)};
const clamp=t=>Math.min(NOW(),Math.max(S0,t));
// A passed check without `at` counts as passed before the start. A finished item without `verified_at` falls back to its last update.
const tick=(i,c)=>!c.done?Infinity:Date.parse(c.at)?clamp(Date.parse(c.at)):S0;
const fin=i=>i.status!=='done'?Infinity:Date.parse(i.verified_at)?clamp(Date.parse(i.verified_at)):checks(i).some(c=>c.at)?clamp(Date.parse(i.updated_at)||S0):S0;
const progAt=(i,t)=>{if(fin(i)<=t)return 1;const c=checks(i);return c.length?Math.min(.9,c.filter(x=>tick(i,x)<=t).length/c.length):0};
// Each check may hold `steps`: [{at, to}], where `to` is 0.25 started, 0.5 built, 0.75 tested and waiting for review or merge.
const steps=c=>(Array.isArray(c.steps)?c.steps:Object.values(c.steps||{})).map(s=>({t:clamp(Date.parse(s.at)||NOW()),to:Math.min(.75,+s.to||0)}));
const wipAt=(i,t)=>{if(fin(i)<=t)return 1;const c=checks(i);return c.length?Math.min(.9,c.reduce((a,x)=>a+(tick(i,x)<=t?1:steps(x).reduce((m,s)=>s.t<=t?Math.max(m,s.to):m,0)),0)/c.length):0};
// Old generations remain visible until a reopen event. A revoked audit
// still counts in its original interval, never after invalidation.
const generations=i=>[...(i.history||[]),i];
const atTime=(i,t)=>(i.history||[]).find(h=>t<Date.parse(h.until))||i;
const pcAt=(l,t,g=progAt)=>{
 let a=0,b=0;
 for(const i of l){a+=(+i.weight||0)*g(atTime(i,t),t);b+=+i.weight||0}
 const {camp,items}=data();
 const audited=[...(camp.past_audits||[]),camp.audit].some(x=>x&&Date.parse(x.at)<=t&&(!x.until||t<Date.parse(x.until)));
 return b?Math.min(l===items&&!audited?99.9:100,100*a/b):0;
};
const points=(l,partial)=>{
 const now=NOW(),s=new Set([S0,now]),{camp}=data();
 const add=t=>{if(t>S0&&t<=now)s.add(t)};
 for(const audit of [...(camp.past_audits||[]),camp.audit])if(audit)add(Date.parse(audit.at));
 for(const item of l)for(const i of generations(item)){
  add(fin(i));add(Date.parse(i.until));
  for(const c of checks(i)){add(tick(i,c));if(partial)steps(c).forEach(q=>add(q.t))}
 }
 return [...s].sort((a,b)=>a-b).map(t=>({t,v:pcAt(l,t,partial?wipAt:progAt)}));
};
const pts=l=>points(l,false),ptsW=l=>points(l,true);
const span=ms=>{const m=Math.round(ms/6e4);return m<60?m+' min':Math.floor(m/60)+' h'+(m%60?' '+m%60+' min':'')};
const clock=(t,day)=>new Date(t).toLocaleString([],{...(day?{weekday:'short'}:{}),hour:'numeric',minute:'2-digit'});
const step=(p,x,y)=>p.map((q,k)=>k?`H${x(q.t).toFixed(1)}V${y(q.v).toFixed(1)}`:`M${x(q.t).toFixed(1)} ${y(q.v).toFixed(1)}`).join('');
let geo=null;
function pace(){
 setup();
 const {items,repos,logs}=data();
 const box=$('pace'),W=Math.max(280,box.clientWidth||600),H=W<520?220:270,L=48,R=62,T=16,Bt=34,p=pts(items),now=p[p.length-1].t,cur=p[p.length-1].v,q2=ptsW(items),wip=q2[q2.length-1].v;
 const top=[20,25,30,40,50,60,80,100].find(n=>n>=Math.max(...p.map(q=>q.v),...q2.map(q=>q.v))*1.15)||100,x=t=>L+(W-L-R)*(t-S0)/Math.max(1,now-S0),y=v=>T+(H-T-Bt)*(1-v/top);
 const mv=[S0,...p.filter((q,k)=>k&&q.v>p[k-1].v+1e-9).map(q=>q.t),now],stalls=[];
 for(let k=1;k<mv.length;k++)if(mv[k]-mv[k-1]>=STALL)stalls.push([mv[k-1],mv[k]]);
 const mins=(now-S0)/6e4,st=[5,10,15,30,60,120,180,360,720,1440,2880].find(s=>mins/s<=(W-L-R)/88)||4320,off=new Date(S0).getTimezoneOffset(),ms=st*6e4,day=mins>1080,xt=[];
 for(let t=Math.ceil((S0-off*6e4)/ms)*ms+off*6e4;t<=now;t+=ms)if(x(t)<W-R-20&&x(t)>L+8)xt.push(t);
 const lg=logs.map(l=>({t:Date.parse(l.at),l})).filter(q=>q.t>=S0).map(q=>({...q,t:Math.min(q.t,now)}));
 geo={p,q2,x,y,T,H,Bt,now,L,W,R,day,lg};
 put('pace',`<svg width="${W}" height="${H}" viewBox="0 0 ${W} ${H}" role="img" aria-label="Percent done over time, from ${f1(p[0].v)}% at ${E(clock(S0,1))} to ${f1(cur)}% now, ${f1(wip)}% counting work in progress">`
 +[0,top/2,top].map(v=>`<line class="g" x1="${L}" x2="${W-R}" y1="${y(v)}" y2="${y(v)}"/><text class="t" x="${L-8}" y="${y(v)+4}" text-anchor="end">${v}%</text>`).join('')
 +stalls.map(([a,b])=>`<rect class="st" x="${x(a).toFixed(1)}" y="${T}" width="${(x(b)-x(a)).toFixed(1)}" height="${H-T-Bt}"/>${x(b)-x(a)>90?`<text class="t" x="${((x(a)+x(b))/2).toFixed(1)}" y="${H-Bt-12}" text-anchor="middle">flat for ${span(b-a)}</text>`:''}`).join('')
 +xt.map(t=>`<text class="t" x="${x(t).toFixed(1)}" y="${H-8}" text-anchor="middle">${E(clock(t,day))}</text>`).join('')
 +lg.map(q=>`<circle class="lg" cx="${x(q.t).toFixed(1)}" cy="${H-Bt}" r="4"/>`).join('')
 +(wip>cur+.05?`<path class="ln2" d="${step(q2,x,y)}"/><circle class="end2" cx="${x(now).toFixed(1)}" cy="${y(wip).toFixed(1)}" r="5"/><text class="v2" x="${(x(now)+10).toFixed(1)}" y="${(Math.min(y(wip),y(cur)-18)+5).toFixed(1)}">${f1(wip)}%</text>`:'')
 +`<path class="ln" d="${step(p,x,y)}"/><circle class="end" cx="${x(now).toFixed(1)}" cy="${y(cur).toFixed(1)}" r="5"/><text class="v" x="${(x(now)+10).toFixed(1)}" y="${(y(cur)+5).toFixed(1)}">${f1(cur)}%</text></svg>`);
 const moves=[];
 const total=items.reduce((a,i)=>a+(+i.weight||0),0)||1;
 for(const i of items){const c=checks(i);for(const k of c){const t=tick(i,k);if(t>S0&&t<Infinity)moves.push({t,i,text:k.text,gain:100*(+i.weight||0)/c.length/total})}const f=fin(i);if(f>S0&&f<Infinity)moves.push({t:f,i,text:'Checked a second time and finished: '+i.title})}
 for(const i of items)for(const h of i.history||[])moves.push({t:Date.parse(h.until),i,text:"Reopened "+i.id+" · "+h.reason});
 moves.sort((a,b)=>b.t-a.t);
 put('moves',moves.slice(0,6).map(m=>`<li><b>${E(repos[m.i.repo]?.label||m.i.repo)}</b> <span class="meta">${E(clock(m.t,1))}${m.gain?', +'+m.gain.toFixed(1)+'%':''}</span><p>${E(m.text)}</p></li>`).join('')||'<li>No check has passed since the agents started.</li>');
 const run=names().filter(r=>repos[r].now||items.some(i=>i.repo===r&&(ACT.includes(i.status)||i.status==='blocked'||i.status==='needs_user')));
 put('pr',run.map(r=>{const l=items.filter(i=>i.repo===r),q=pts(l),v=q[q.length-1].v,u=q.filter((z,k)=>k&&z.v>q[k-1].v+1e-9),last=u.length?u[u.length-1].t:0,quiet=now-(last||S0),w=160,h=36,sx=t=>2+(w-4)*(t-S0)/Math.max(1,now-S0),sy=n=>h-3-(h-6)*n/100,stop=l.find(i=>i.status==='blocked'||i.status==='needs_user'),rep=Date.parse(repos[r].updated_at),old=now-rep>MINS('report_minutes',45);
 return`<li><div class="prh"><b>${E(repos[r].label||r)}</b><svg width="${w}" height="${h}" viewBox="0 0 ${w} ${h}" aria-hidden="true"><line class="g" x1="0" x2="${w}" y1="${h-3}" y2="${h-3}"/><path class="ln" d="${step(q,sx,sy)}"/></svg><span class="p">${Math.round(v)}%</span></div><p class="${v<99.95&&quiet>=STALL?'late':''}">${v>=99.95?'Everything finished':last?'Last check passed '+span(quiet)+' ago':'No check passed yet, '+span(quiet)+' in'}${v<99.95?', '+Math.round(pcAt(l,now,wipAt))+'% with work in progress':''}</p><p class="meta">${stop?E(L_(stop.status))+': '+E(stop.ask||stop.title):E(repos[r].now||'')}${old?` <span class="late">No report for ${span(now-rep)}.</span>`:''}</p></li>`}).join('')||'<li>No agent has started yet.</li>');
}
const L_=s=>L[s]||s;
{
const box=$('pace'),tip=$('tip');
const show=e=>{const {items,repos}=data();if(!geo||!items.length)return;const r=box.getBoundingClientRect(),g=geo,px=Math.min(g.W-g.R,Math.max(g.L,e.clientX-r.left)),t=S0+(g.now-S0)*(px-g.L)/(g.W-g.L-g.R),q=[...g.p].reverse().find(z=>z.t<=t)||g.p[0],near=g.lg.filter(z=>Math.abs(g.x(z.t)-px)<8).slice(0,2);
 const w=[...g.q2].reverse().find(z=>z.t<=t)||g.q2[0];tip.innerHTML=`<b>${f1(q.v)}%</b> passed, <b>${f1(w.v)}%</b> with work in progress, ${E(clock(t,g.day))}${near.map(z=>`<br>${E(repos[z.l.repo]?.label||'Campaign')}: ${E(z.l.text)}`).join('')}`;tip.hidden=false;$('hair').hidden=false;$('hair').style.left=px+'px';tip.style.left=Math.min(Math.max(0,px+12),Math.max(0,r.width-tip.offsetWidth))+'px'};
const hide=()=>{tip.hidden=true;$('hair').hidden=true};
box.addEventListener('pointermove',show);box.addEventListener('pointerdown',show);box.addEventListener('pointerleave',hide);
const paceRO=new ResizeObserver(()=>{if(data().items.length)pace()});paceRO.observe($('paceWrap'));
}
pace.start=()=>{setup();return S0};
pace.wip=()=>{setup();return pcAt(data().items,NOW(),wipAt)};
return pace;
};

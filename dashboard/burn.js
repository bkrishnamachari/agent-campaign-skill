// Usage over time, drawn on the same time axis as percent done, and the list of agents at work.
// A meter holds readings [{at, value}] that only ever come from a real display or report. The chart shows the rate between two readings.
window.makeBurn=({$,E,put,ago,now:NOW,mins:MINS,start,data})=>{
const list=m=>Object.entries(m||{}).map(([id,v])=>({id,...v})).sort((a,b)=>(a.order??99)-(b.order??99));
const short=n=>n>=1e9?+(n/1e9).toPrecision(3)+'B':n>=1e6?+(n/1e6).toPrecision(3)+'M':n>=1e3?+(n/1e3).toPrecision(3)+'K':String(+n.toFixed(1));
const amount=(m,n)=>m.unit==='%'?short(n)+'%':short(n)+' '+(m.unit||'tokens');
const span=h=>h<1?Math.max(1,Math.round(h*60))+' min':h<48?Math.floor(h)+' h'+(Math.round(h%1*60)%60?' '+Math.round(h%1*60)%60+' min':''):Math.round(h/24)+' days';
const clock=t=>new Date(t).toLocaleString([],{weekday:'short',hour:'numeric',minute:'2-digit'});
let pick='',geo=null;
// A drop means the limit was reset in between. How much was used before the reset is unknown, so that stretch has no bar.
const rates=m=>{const r=(m.readings||[]).map(x=>({t:Date.parse(x.at),v:+x.value})).filter(x=>x.t&&x.t<=NOW()&&!isNaN(x.v)).sort((a,b)=>a.t-b.t),out=[];
 for(let k=1;k<r.length;k++)if(r[k].t>r[k-1].t)out.push({a:r[k-1].t,b:r[k].t,rate:r[k].v<r[k-1].v?null:(r[k].v-r[k-1].v)/((r[k].t-r[k-1].t)/36e5),v:r[k].v});return{r,out}};
function burn(){
 const ms=list(data().usage),S0=start(),now=NOW();$('burnBox').hidden=!ms.length;$('limitBox').hidden=!ms.length;if(!ms.length)return;
 const m=ms.find(x=>x.id===pick)||ms[0],{out}=rates(m),W=Math.max(280,$('burn').clientWidth||600),H=170,L=48,R=62,T=14,B=12;
 put('meters',ms.length>1?ms.map(x=>`<button data-m="${E(x.id)}" aria-pressed="${x===m}">${E(x.label||x.id)}</button>`).join(''):'');
 const max=Math.max(...out.map(o=>o.rate||0),0)||1,mag=10**Math.floor(Math.log10(max)),top=[1,2,2.5,5,10].map(k=>k*mag).find(k=>k>=max),x=t=>L+(W-L-R)*(Math.min(now,Math.max(S0,t))-S0)/Math.max(1,now-S0),y=v=>T+(H-T-B)*(1-v/top),u=m.unit==='%'?'%':'';
 geo={m,out,S0,now,L,R,W};
 put('burn',`<svg width="${W}" height="${H}" viewBox="0 0 ${W} ${H}" role="img" aria-label="${E((m.label||m.id)+' used per hour. '+(out.length?'Latest rate '+(out[out.length-1].rate==null?'unknown after a reset':amount(m,out[out.length-1].rate)+' an hour'):'Not enough readings yet'))}">`
 +[0,top/2,top].map(v=>`<line class="g" x1="${L}" x2="${W-R}" y1="${y(v)}" y2="${y(v)}"/><text class="t" x="${L-6}" y="${y(v)+4}" text-anchor="end">${short(v)}${u}</text>`).join('')
 +out.filter(o=>o.b>S0).map(o=>o.rate==null?`<text class="t" x="${((x(o.a)+x(o.b))/2).toFixed(1)}" y="${H-B-8}" text-anchor="middle">reset</text>`:`<rect class="br" x="${x(o.a).toFixed(1)}" y="${y(o.rate).toFixed(1)}" width="${Math.max(1,x(o.b)-x(o.a)-2).toFixed(1)}" height="${(y(0)-y(o.rate)).toFixed(1)}"/>`).join('')
 +(out.length?'':`<text class="t" x="${W/2}" y="${H/2}" text-anchor="middle">Two readings are needed for a rate</text>`)+'</svg>');
 put('limits',ms.map(q=>{const{r,out:o}=rates(q),z=r[r.length-1],e=o[o.length-1];if(!z)return`<li><b>${E(q.label||q.id)}</b><p>No reading yet</p></li>`;
  const reset=Date.parse(q.resets_at),pct=q.unit==='%',left=pct&&e?.rate>0?(100-z.v)/e.rate:0,out1=left&&z.t+left*36e5,early=out1&&!(reset&&reset<=out1);
  return`<li><b>${E(q.label||q.id)}</b><p>${E(amount(q,z.v))} used${e&&e.rate!=null?', '+E(amount(q,e.rate))+' an hour lately':''}</p><p class="meta${early?' late':''}">${left?(early?'At that pace it runs out in about '+E(span(left)):'At that pace it lasts until it resets')+(reset?(early?', and it resets ':', ')+E(clock(reset)):''):reset?'Resets '+E(clock(reset)):''}</p><p class="meta">Read ${E(ago(z.t))}</p></li>`}).join(''));
}
const ROLE=['coordinator','lead','builder','reviewer','auditor'],many={coordinator:'coordinators',lead:'leads',builder:'builders',reviewer:'reviewers',auditor:'auditors'};
const running=()=>list(data().agents).filter(a=>!a.stopped_at),stale=a=>!(NOW()-Date.parse(a.updated_at)<MINS('agent_stale_minutes',15)),active=()=>running().filter(a=>!stale(a));
burn.count=()=>data().agents?active().length:null;
burn.agents=()=>{const {repos}=data(),run=running(),act=active(),c=ROLE.map(k=>[k,act.filter(a=>a.role===k).length]).filter(q=>q[1]);$('agentBox').hidden=!data().agents;
 put('agentSum',`<b>${act.length}</b> active${c.length?': '+c.map(([k,n])=>n+' '+(n===1?k:many[k])).join(', '):''}${run.length>act.length?`. <span class="late">${run.length-act.length} silent, so not counted</span>`:''}`);
 const o=a=>(repos[a.repo]?.order??-1)*10+Math.max(0,ROLE.indexOf(a.role));
 put('agents',run.sort((a,b)=>o(a)-o(b)).map(a=>`<li class="${stale(a)?'quiet':''}"><div><b>${E((a.role||'agent').replace(/^./,k=>k.toUpperCase()))}</b><br><span class="meta">${E(repos[a.repo]?.label||'Whole campaign')}</span></div><p>${a.item?E(a.item)+' ':''}${E(a.doing||'')}</p><div class="meta">${E([a.host,a.provider,a.model||'model not reported'].filter(Boolean).join(' · '))}<br> ${a.effort?E(a.effort)+' effort':'effort not reported'}</div><div class="meta${stale(a)?' late':''}">${stale(a)?'No report since '+E(ago(a.updated_at)||'the start'):'Started '+E(ago(a.started_at))}</div></li>`).join('')||'<li><p>No agent is running right now.</p></li>')};
document.addEventListener('click',e=>{const b=e.target.closest('[data-m]');if(b){pick=b.dataset.m;burn();document.querySelector(`[data-m="${CSS.escape(pick)}"]`)?.focus()}});
const tip=$('burnTip'),box=$('burn');
const show=e=>{if(!geo)return;const r=box.getBoundingClientRect(),g=geo,px=Math.min(g.W-g.R,Math.max(g.L,e.clientX-r.left)),t=g.S0+(g.now-g.S0)*(px-g.L)/(g.W-g.L-g.R),o=g.out.find(q=>q.a<=t&&t<=q.b);if(!o){tip.hidden=true;return}
 tip.innerHTML=(o.rate==null?'Reset in this stretch':`<b>${E(amount(g.m,o.rate))}</b> an hour`)+`, ${E(clock(o.a))} to ${E(clock(o.b))}`;tip.hidden=false;tip.style.left=Math.min(Math.max(0,px+12),Math.max(0,r.width-tip.offsetWidth))+'px'};
box.addEventListener('pointermove',show);box.addEventListener('pointerdown',show);box.addEventListener('pointerleave',()=>tip.hidden=true);
new ResizeObserver(()=>burn()).observe($('burnWrap'));
return burn;
};

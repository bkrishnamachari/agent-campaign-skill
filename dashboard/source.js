// Where the board gets its data. This default works from a plain folder: it reads data.js again every 30 seconds.
// To use a live database, replace this file. See "Live database" in REFERENCE.md.
// Contract: subscribe(onData, onWarning). onData takes {campaign, repos, items, agents, usage, log}, as described in REFERENCE.md.
window.CAMPAIGN_SOURCE={
 subscribe(onData,onWarning,every=30000){
  let last='';
  const load=()=>{
   const s=document.createElement('script');
   s.src='data.js?t='+Date.now();
   s.onload=()=>{s.remove();const d=window.CAMPAIGN_DATA,j=JSON.stringify(d);if(!d)onWarning('data.js holds no board data.');else if(j!==last){last=j;onData(d)}else onWarning('')};
   s.onerror=()=>{s.remove();onWarning('The board’s data can’t be read, so this may be out of date.')};
   document.head.append(s);
  };
  load();setInterval(load,every);
 }
};

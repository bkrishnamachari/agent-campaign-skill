// Render from the board clock. No timers or background jobs are started here.
window.drawHealth = ({camp, items, agents, now, E, put, pr}) => {
  const t = {heartbeat:15, replace:30, diagnose:45, escalate:60, ...camp.thresholds};
  const age = at => Math.floor((now-Date.parse(at))/60000);
  const live = Object.entries(agents || {}).filter(([, a]) => !a.stopped_at);
  const cap = camp.cap ?? (camp.mode === 'light' ? 2 : 6);
  const alerts = [];
  if (!camp.as_of && !live.some(([,a]) => a.role === 'coordinator'))
    alerts.push('Missing coordinator · alert owner');
  for (const [key, a] of live) {
    const m = age(a.updated_at);
    if (m >= t.heartbeat)
      alerts.push((a.id || key)+' · silent '+m+' min · '+(m >= t.replace ? 'investigate or replace' : 'check job'));
  }
  const active = items.filter(i => ['in_progress','in_review','merged_shared'].includes(i.status));
  for (const item of active) {
    const times = [item.started_at || camp.started_at];
    for (const c of Object.values(item.checks)) {
      if (c.at) times.push(c.at);
      for (const s of Object.values(c.steps || {})) times.push(s.at);
    }
    const m = Math.min(...times.map(age));
    if (m >= t.diagnose)
      alerts.push(item.id+' · no progress for '+m+' min · '+(m >= t.escalate ? 'escalate or split' : 'diagnose'));
  }
  const audit = camp.audit;
  const schedule = [['checkpoint_at','Checkpoint'],['target_at','Target'],['deadline_at','Hard deadline']]
    .filter(([k]) => camp[k]).map(([k,label]) => label+' · '+new Date(camp[k]).toLocaleString());
  const reopened = items.reduce((n,i) => n+(i.history || []).length,0);
  put('health', '<div class="health-head"><h3>Campaign health</h3><span>'+E(camp.mode || 'full')+
    ' · '+live.length+' / '+E(cap)+' slots occupied</span></div>'+
    '<p>'+(audit ? 'Final audit by '+E(audit.auditor)+' '+pr(audit.report)+' · '+
      Object.entries(audit.runs).map(([r,url])=>E(r)+' CI '+pr(url)).join(' · ') : 'Final audit pending')+
    ' · '+reopened+' reopenings</p>'+
    (schedule.length ? '<p>'+E(schedule.join(' · '))+'</p>' : '')+
    (alerts.length ? '<ul class="alerts">'+alerts.map(a=>'<li>'+E(a)+'</li>').join('')+'</ul>'
      : '<p class="meta">No heartbeat or progress alerts</p>'));
};

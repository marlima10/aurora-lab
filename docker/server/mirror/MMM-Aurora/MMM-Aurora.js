/* AuroraLAB home: a real MagicMirror module, isolated per central identity. */
Module.register('MMM-Aurora', {
  defaults:{},
  getScripts(){return [this.file('backgrounds.js')]},
  getStyles(){return [this.file('aurora-mirror.css')]},
  start(){this.state=null;this.session=null;this.month=new Date();this.weatherKey=null;this.loading=false;this.timer=setInterval(()=>{this.refresh();this.news();if(this.state?.settings?.weatherLocation)this.weather()},300000)},
  getDom(){
    const root=document.createElement('main');root.id='aurora-mirror';root.setAttribute('aria-label','AuroraLAB · Início');
    root.innerHTML=`<div class="mirror-grid">
      <section class="glass clock" data-widget="clock"><h1 class="mirror-sr-only">Data e hora</h1><time id="mirror-time">--:--</time><p id="mirror-date"></p></section>
      <section class="glass weather" data-widget="weather"><h2 class="mirror-sr-only">Clima local</h2><div id="mirror-weather"><p>Carregando clima salvo…</p></div><a class="weather-settings" data-admin hidden href="/auth/mirror/configurar#weather-settings">Configurar cidade</a><small><a href="https://open-meteo.com/" target="_blank" rel="noopener noreferrer">Clima: Open-Meteo</a></small></section>
      <section class="glass reminders" data-widget="reminders"><header><h2 class="mirror-sr-only">Lembretes</h2><button id="mirror-add-reminder" aria-label="Adicionar lembrete">＋</button></header><div id="mirror-reminders" aria-live="polite">Carregando…</div></section>
      <section class="glass calendar" data-widget="calendar"><header><button id="mirror-prev" aria-label="Período anterior">‹</button><h2 id="mirror-month">Calendário</h2><select id="mirror-view" aria-label="Visualização do calendário"><option value="month">Mês</option><option value="week">Semana</option></select><button id="mirror-next" aria-label="Próximo período">›</button><button id="mirror-add-event" aria-label="Adicionar evento">＋</button></header><div class="agenda-toolbar"><button id="mirror-today">Hoje</button><button id="mirror-agenda">Ver agenda do período</button><label>Fonte <select id="mirror-source"><option value="">Todas</option><option value="personal">Compromissos</option><option value="reminders">Lembretes</option><option value="training">Treinos</option><option value="meals">Refeições</option><option value="holidays">Feriados</option><option value="homeassistant">Home Assistant</option></select></label><ul class="agenda-legend" aria-label="Cores das fontes"><li class="agenda-personal">Compromissos</li><li class="agenda-reminders">Lembretes</li><li class="agenda-training">Treinos</li><li class="agenda-meals">Refeições</li><li class="agenda-holidays">Feriados</li><li class="agenda-homeassistant">Home Assistant</li></ul><span id="mirror-agenda-sources" aria-label="Fontes da agenda"></span></div><div id="mirror-calendar" role="list" aria-label="Dias do mês"></div><small id="mirror-calendar-info">Eventos pessoais, treinos e feriados.</small></section>
      <section class="glass goals" data-widget="goals"><header><h2>METAS DE EXERCÍCIOS</h2><button id="mirror-goals" aria-label="Configurar metas semanais">⚙</button></header><div id="mirror-rings">Carregando…</div><small>Semana atual · <span id="mirror-range"></span></small></section>
      <section class="glass history" data-widget="history"><h2>HISTÓRICO DE EXERCÍCIOS</h2><div id="mirror-chart">Carregando…</div><p id="mirror-totals"></p><small>Últimos 7 dias · minutos de exercício · openGym / Garmin</small></section>
      <section class="glass news" data-widget="news"><header><h2>FEED DE NOTÍCIAS</h2><button id="mirror-refresh" aria-label="Atualizar notícias e dados">↻</button></header><div id="mirror-news" aria-live="polite">Carregando notícias…</div><small id="mirror-news-stamp">Google Notícias</small></section>
      <nav class="glass dock" aria-label="Aplicativos"><a class="brand" href="/mirror/">AURORA LABS</a><a data-app="opengym" data-shortcut="opengym" href="/opengym"><span>🏋</span>OPENGYM</a><a data-app="mealie" data-shortcut="mealie" href="/mealie"><span>♨</span>MEALIE</a><button data-shortcut="reminders" id="mirror-notes"><span>☷</span>LEMBRETES</button><button data-shortcut="calendar" id="mirror-calendar-link"><span>▦</span>CALENDÁRIO</button><a data-app="actual" data-shortcut="actual" href="/actual"><span>▤</span>FINANÇAS</a><a data-shortcut="monitor" href="/monitor-processos.html"><span>⚙</span>MONITOR</a><a id="mirror-homeassistant" href="/homeassistant"><span aria-hidden="true">⌂</span>HOME ASSISTANT</a><a id="mirror-opencloud" hidden><span aria-hidden="true">☁</span>OPENCLOUD</a><details class="mirror-insights-shortcut" data-shortcut="insights" data-app="opengym" hidden><summary><svg aria-hidden="true" width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M3 20h18M6 16v-4m6 4V8m6 8V4"/></svg>INSIGHTS</summary><div class="glass mirror-insights-options"><a data-insights-period="mes" href="/opengym#/stats">Mês atual</a><a data-insights-period="ano" href="/opengym#/stats">Ano</a></div></details></nav>
    </div><footer class="mirror-footer"><span id="mirror-status" role="status"></span><button id="installApp">⬇ Instalar app</button><a data-admin hidden href="/auth/mirror/configurar">Configurar tela</a><a data-admin href="/auth/admin">Gerenciar usuários</a><a href="/auth/">Minha conta</a><a id="mirror-portal-version" href="https://github.com/marlima10/aurora-lab" title="Repositório oficial no GitHub" hidden></a></footer>
    <dialog id="mirror-dialog"><form id="mirror-form"><h2 id="mirror-dialog-title"></h2><div id="mirror-fields"></div><p id="mirror-form-error" role="alert"></p><div class="dialog-actions"><button type="button" id="mirror-cancel">Cancelar</button><button type="submit">Salvar</button></div></form></dialog>`;
    if(location.hostname.endsWith('.ts.net')){
      const openCloud=root.querySelector('#mirror-opencloud');
      const address=new URL('/',location.href);
      address.protocol='https:';
      address.port='9200';
      openCloud.href=address.href;
      openCloud.hidden=false;
      address.port='8123';
      root.querySelector('#mirror-homeassistant').href=address.href;
    }
    for(const link of root.querySelectorAll('[data-insights-period]')){
      link.href=this.openGymInsightsUrl(link.dataset.insightsPeriod);
    }
    this.root=root;
    this.loadPortalVersion(root.querySelector("#mirror-portal-version"));
    return root;
  },
  async loadPortalVersion(label){
    try {
      const response=await fetch('/mirror/modules/MMM-Aurora/portal-version.txt',{cache:'no-store'});
      if(!response.ok)return;
      const version=(await response.text()).trim();
      if(!/^\d+\.\d+\.\d+$/.test(version))return;
      label.textContent='Aurora LAB v'+version;
      label.hidden=false;
    } catch {}
  },
  notificationReceived(name){if(name==='DOM_OBJECTS_CREATED'&&!this.bound){this.bound=true;this.bind();this.refresh();this.news();this.tick();this.clock=setInterval(()=>this.tick(),1000);
    const script=document.createElement('script');script.src='/pwa.js?v=20261122-v40';document.body.append(script);

  }},
  el(id){return this.root.querySelector('#mirror-'+id)},
  text(id,text){this.el(id).textContent=text},
  status(text){this.text('status',text)},
  tick(){const d=new Date();this.text('time',d.toLocaleTimeString('pt-BR',{hour:'2-digit',minute:'2-digit',hour12:this.state?.settings?.clock24===false}));this.el('time').dateTime=d.toISOString();this.text('date',d.toLocaleDateString('pt-BR',{weekday:'long',day:'numeric',month:'long'}))},
  day(d){return [d.getFullYear(),String(d.getMonth()+1).padStart(2,'0'),String(d.getDate()).padStart(2,'0')].join('-')},
  async api(path,value){const response=await fetch('/auth/'+path,{cache:'no-store',credentials:'same-origin',...(value!==undefined?{method:'POST',headers:{'Content-Type':'application/json','X-Aurora-CSRF':this.session.csrf},body:JSON.stringify(value)}:{})});const result=await response.json();if(!response.ok)throw Error(result.error||'Não foi possível carregar os dados.');return result},
  async refresh(){if(this.loading)return;this.loading=true;try{this.session=await this.api('session');this.redirectLegacyInsights();if(Object.hasOwn(this.session.grants,'homeassistant'))this.el('homeassistant').href='/homeassistant';this.root.querySelectorAll('[data-admin]').forEach(e=>{e.hidden=!this.session.admin});this.root.querySelectorAll('[data-app]').forEach(e=>{e.hidden=!Object.hasOwn(this.session.grants,e.dataset.app)});this.state=await this.api('mirror/state');this.agendaData=null;this.agendaPending=null;this.agendaRequest=(this.agendaRequest||0)+1;this.applySettings();this.render();this.status('Atualizado às '+new Date().toLocaleTimeString('pt-BR',{hour:'2-digit',minute:'2-digit'}))}catch(e){this.status(e.message);if(!this.state){this.text('reminders','Entre na sua conta ou tente atualizar a página.');this.text('rings','Dados indisponíveis.');this.text('chart','Dados indisponíveis.')}}finally{this.loading=false}},
  async save(value){const result=await this.api('mirror/save',value);Object.assign(this.state,result);this.agendaData=null;this.agendaPending=null;this.agendaRequest=(this.agendaRequest||0)+1;this.render();this.status('Alteração salva.')},
  bind(){
    this.backgroundRotation=new window.AuroraMirrorBackgrounds(this.root);
    window.addEventListener('hashchange',()=>this.redirectLegacyInsights());
    const insights=this.root.querySelector('[data-shortcut="insights"]');
    insights.addEventListener('keydown',event=>{
      if(event.key!=='Escape'||!insights.open)return;
      insights.open=false;
      insights.querySelector('summary').focus();
    });
    insights.addEventListener('click',event=>{
      const link=event.target.closest('[data-insights-period]');
      if(link)link.href=this.openGymInsightsUrl(link.dataset.insightsPeriod);
    });
    window.addEventListener('storage',e=>{if(e.key==='aurora.mirror.settings.updated')this.refresh()});document.addEventListener('visibilitychange',()=>{if(!document.hidden)this.refresh()});window.addEventListener('resize',()=>{clearTimeout(this.resizeTimer);this.resizeTimer=setTimeout(()=>this.calendar(),200)});
    this.el('add-reminder').onclick=()=>this.open('reminder');this.el('notes').onclick=()=>this.open('reminder');this.el('add-event').onclick=()=>this.open('event');this.el('goals').onclick=()=>this.open('goals');
    this.el('calendar-link').onclick=()=>{this.el('calendar').scrollIntoView({behavior:'smooth',block:'center'});this.el('add-event').focus()};
    this.el('source').onchange=e=>{this.agendaFilter=e.target.value;this.calendar()};this.el('today').onclick=()=>{this.month=new Date();this.calendar()};this.el('agenda').onclick=()=>this.showAgenda();this.el('prev').onclick=()=>this.shiftCalendar(-1);this.el('next').onclick=()=>this.shiftCalendar(1);this.el('view').onchange=e=>{this.calendarView=e.target.value;this.calendar()};
    this.el('refresh').onclick=()=>{this.refresh();this.news();if(this.state?.settings?.weatherLocation)this.weather()};this.el('cancel').onclick=()=>this.el('dialog').close();
    this.el('form').onsubmit=async e=>{e.preventDefault();const button=e.submitter;button.disabled=true;this.text('form-error','');try{const f=new FormData(e.target);let value=this.edit==='goals'?{action:'goals',sessions:Number(f.get('sessions')),minutes:Number(f.get('minutes')),calories:Number(f.get('calories'))}:{action:this.editItem?'edit':'add',...(this.editItem?{id:this.editItem.id}:{}),kind:this.edit,title:f.get('title'),day:f.get('day')||'',time:f.get('time')||''};await this.save(value);this.el('dialog').close()}catch(error){this.text('form-error',error.message)}finally{button.disabled=false}};
  },
  openGymInsightsUrl(period='mes',year=''){
    const month=new Intl.DateTimeFormat('sv-SE',{year:'numeric',month:'2-digit',timeZone:'America/Sao_Paulo'}).format(new Date());
    const validYear=/^[1-9][0-9]{3}$/.test(year)?year:month.slice(0,4);
    return '/opengym#/stats?'+(period==='ano'?'wrapped='+validYear:'month='+month);
  },
  redirectLegacyInsights(){
    if(!this.session)return;
    const params=new URLSearchParams(location.search);
    if(location.hash!=='#insights'&&(location.hash||!params.has('periodo')))return;
    if(!Object.hasOwn(this.session.grants,'opengym')){
      history.replaceState(null,'',location.pathname);
      return;
    }
    const period=params.get('periodo')||'ano';
    location.replace(this.openGymInsightsUrl(period,params.get('year')));
  },
  open(kind,item=null,selectedDay=''){if(!this.session||!this.state){this.status('Aguarde a conexão com sua conta.');return}this.edit=kind;this.editItem=item;this.text('form-error','');this.text('dialog-title',kind==='goals'?'Metas semanais':(item?'Editar ':'Novo ')+(kind==='event'?'compromisso':'lembrete'));const fields=this.el('fields');fields.replaceChildren();
    const field=(label,name,type,value,min,max,required=true)=>{const l=document.createElement('label');l.textContent=label;const input=document.createElement('input');Object.assign(input,{name,type,required,value:value??''});if(min)input.min=min;if(max)input.max=max;if(type==='text')input.maxLength=160;l.append(input);fields.append(l)};
    if(kind==='goals'){const g=this.state.goals||{};field('Treinos por semana','sessions','number',g.sessions,1,100);field('Minutos por semana','minutes','number',g.minutes,1,100000);field('Calorias por semana','calories','number',g.calories,1,100000)}else{field('Título','title','text',item?.title||'');field(kind==='event'?'Data':'Data (opcional)','day','date',item?.day||selectedDay||(kind==='event'?this.day(new Date()):''),null,null,kind==='event');field('Horário (opcional) · Brasília','time','time',item?.time||'',null,null,false)}if(item){const remove=document.createElement('button');remove.type='button';remove.textContent='Excluir '+(kind==='event'?'compromisso':'lembrete');remove.className='agenda-delete';remove.onclick=async()=>{if(remove.dataset.confirm!=='yes'){remove.dataset.confirm='yes';remove.textContent='Confirmar exclusão';return}remove.disabled=true;try{await this.save({action:'delete',id:item.id});this.el('dialog').close()}catch(e){remove.disabled=false;this.text('form-error',e.message)}};fields.append(remove)}this.el('dialog').showModal();
  },
  applySettings(){
    const prefs=this.state.settings;if(!prefs)return;this.backgroundRotation?.configure(prefs);
    const standard=['clock','weather','reminders','calendar','goals','history','news'],grid=this.root.querySelector('.mirror-grid'),dock=this.root.querySelector('.dock');
    const custom=prefs.fontScale!==100||prefs.order.join()!==standard.join()||Object.values(prefs.widgets).some(v=>!v);
    this.root.classList.toggle('settings-custom',custom);
    for(const key of prefs.order){const node=this.root.querySelector('[data-widget="'+key+'"]');if(node){node.hidden=!prefs.widgets[key];grid.insertBefore(node,dock)}}
    for(const e of this.root.querySelectorAll('[data-shortcut]')){const app=e.dataset.app;const allowed=(!app||Object.hasOwn(this.session.grants,app))&&(!e.hasAttribute('data-admin')||this.session.admin);e.hidden=!allowed||(prefs.shortcuts[e.dataset.shortcut]??(e.dataset.shortcut==='insights'))===false}
    for(const [key,value] of Object.entries({'--mirror-dim':prefs.backgroundDim/100,'--mirror-panel':prefs.panelOpacity/100,'--mirror-blur':prefs.blur+'px','--mirror-scale':prefs.fontScale/100}))this.root.style.setProperty(key,value);
    if(this.refreshMinutes!==prefs.refreshMinutes){this.refreshMinutes=prefs.refreshMinutes;clearInterval(this.timer);this.timer=setInterval(()=>{this.refresh();if(this.state.settings.widgets.news)this.news();if(this.state.settings.weatherLocation&&this.state.settings.widgets.weather)this.weather()},prefs.refreshMinutes*60000)}
    if(this.calendarPreference!==prefs.calendarView){this.calendarPreference=prefs.calendarView;this.calendarView=prefs.calendarView}
    this.el('view').value=this.calendarView;
    const weatherKey=JSON.stringify(prefs.weatherLocation);
    const weatherActivated=prefs.widgets.weather&&!this.weatherEnabled;this.weatherEnabled=prefs.widgets.weather;
    if(this.weatherKey!==weatherKey||weatherActivated){this.weatherKey=weatherKey;this.lastWeather=null;if(prefs.weatherLocation&&prefs.widgets.weather)this.weather();else this.text('weather','Configure uma cidade nas opções da tela.')}
    this.tick();if(this.lastNews)this.renderNews(this.lastNews);if(this.lastWeather&&prefs.widgets.weather)this.renderWeather(this.lastWeather);
  },
  temperature(value){return Math.round(this.state?.settings?.temperatureUnit==='F'?value*9/5+32:value)},
  render(){this.reminders();this.calendar();this.fitness()},
  reminders(){const root=this.el('reminders');root.replaceChildren();const rows=this.state.entries.filter(x=>x.kind==='reminder');if(!rows.length){root.textContent='Nenhum lembrete. Toque em ＋ para adicionar.';return}for(const item of rows){const line=document.createElement('div');line.className='reminder';const label=document.createElement('label'),check=document.createElement('input');check.type='checkbox';check.checked=!!item.done;check.onchange=async()=>{check.disabled=true;try{await this.save({action:'toggle',id:item.id})}catch(e){check.checked=!!item.done;check.disabled=false;this.status(e.message)}};const title=document.createElement('span');title.textContent=item.title+(item.day?' · '+new Date(item.day+'T12:00:00').toLocaleDateString('pt-BR')+(item.time?' '+item.time:''):'');if(item.done)title.className='done';label.append(check,title);const remove=document.createElement('button');remove.textContent='×';remove.setAttribute('aria-label','Excluir lembrete '+item.title);remove.onclick=()=>this.open('reminder',item);const edit=document.createElement('button');edit.textContent='Editar';edit.setAttribute('aria-label','Editar lembrete '+item.title);edit.onclick=()=>this.open('reminder',item);line.append(label,edit,remove);root.append(line)}},
  shiftCalendar(direction){
    if(this.calendarView==='week'){const d=new Date(this.month);d.setDate(d.getDate()+direction*7);this.month=d}
    else this.month=new Date(this.month.getFullYear(),this.month.getMonth()+direction,1);
    this.calendar();
  },
  calendarRange(date,view){
    const start=new Date(date.getFullYear(),date.getMonth(),view==='week'?date.getDate():1);
    const weeks=view==='week'?1:Math.ceil((start.getDay()+new Date(date.getFullYear(),date.getMonth()+1,0).getDate())/7);
    start.setDate(start.getDate()-start.getDay());
    return {start,weeks,count:weeks*7};
  },
  calendar(){
    if(!this.state)return;
    const grid=this.el('calendar');grid.replaceChildren();
    const view=this.calendarView||this.state.settings?.calendarView||'month',range=this.calendarRange(this.month,view),end=new Date(range.start);end.setDate(end.getDate()+6);
    const label=view==='week'?range.start.toLocaleDateString('pt-BR',{day:'2-digit',month:'short'})+' — '+end.toLocaleDateString('pt-BR',{day:'2-digit',month:'short',year:'numeric'}):this.month.toLocaleDateString('pt-BR',{month:'long',year:'numeric'});
    this.text('month',label);grid.setAttribute('aria-label',view==='week'?'Dias da semana':'Dias do mês');grid.classList.toggle('week-view',view==='week');
    this.el('prev').setAttribute('aria-label',view==='week'?'Semana anterior':'Mês anterior');this.el('next').setAttribute('aria-label',view==='week'?'Próxima semana':'Próximo mês');
    for(const title of ['Dom','Seg','Ter','Qua','Qui','Sex','Sáb']){const day=document.createElement('div');day.className='weekday';day.textContent=title;grid.append(day)}
    grid.style.setProperty('--weeks',range.weeks);
    for(let i=0;i<range.count;i++){
      const d=new Date(range.start);d.setDate(d.getDate()+i);const key=this.day(d),cell=document.createElement('div');
      cell.className='day'+(view==='month'&&d.getMonth()!==this.month.getMonth()?' outside':'')+(key===this.day(new Date())?' today':'');cell.setAttribute('role','listitem');
      const number=document.createElement('button');number.type='button';number.className='calendar-date';number.textContent=d.getDate();number.setAttribute('aria-label','Adicionar compromisso em '+d.toLocaleDateString('pt-BR'));if(cell.classList.contains('today'))number.setAttribute('aria-current','date');number.onclick=()=>this.open('event',null,key);cell.append(number);
      for(const holiday of (this.state.holidays||[]).filter(x=>x.day===key&&(!this.agendaFilter||this.agendaFilter==='holidays'))){
        const tag=document.createElement('a');tag.className='event holiday';tag.href=holiday.source;tag.target='_blank';tag.rel='noopener noreferrer';tag.textContent=holiday.title;
        const scope={BR:'nacional',SP:'estadual · SP',JACAREI:'municipal · Jacareí'}[holiday.scope]||'';tag.title='Feriado '+scope+': '+holiday.title;tag.setAttribute('aria-label',tag.title);cell.append(tag);
      }
      const rows=this.dayRows(this.agendaData?.items,key);cell.dataset.day=key;
      for(const entry of rows.slice(0,3)){
        const tag=document.createElement('button');tag.className='event agenda-'+entry.source;tag.textContent=(entry.time?entry.time+' ':'')+entry.title;
        tag.title=this.agendaLabel(entry);tag.setAttribute('aria-label',tag.title);tag.onclick=()=>this.activateAgenda(entry);cell.append(tag);
      }
      if(rows.length>3)this.moreButton(cell,rows.length-3);
      grid.append(cell);
    }
    const regions={none:'Feriados ocultos',BR:'Feriados nacionais', 'BR-SP':'Feriados nacionais e de SP', 'BR-SP-JACAREI':'Feriados nacionais, de SP e Jacareí'};
    this.text('calendar-info','Agenda unificada · '+(regions[this.state.settings?.holidayRegion]||'Feriados')+' · 2026–2030');
    this.loadAgenda(range);
    requestAnimationFrame(()=>this.fitCalendar());
  },
  // Personal commitments come first so imported plans never hide them behind the overflow button.
  dayRows(items,key){const rank={personal:0,reminders:0};return (items||[]).filter(x=>x.day===key&&x.source!=='holidays'&&(!this.agendaFilter||x.source===this.agendaFilter)).map((x,i)=>[x,i]).sort((a,b)=>(rank[a[0].source]??1)-(rank[b[0].source]??1)||a[1]-b[1]).map(x=>x[0])},
  moreButton(cell,hidden){let more=cell.querySelector('.agenda-more');if(!more){more=document.createElement('button');more.className='event agenda-more';more.onclick=()=>this.showAgenda(cell.dataset.day);cell.append(more)}more.dataset.hidden=hidden;more.textContent='＋'+hidden+(hidden===1?' item':' itens');return more},
  // Fixed-height layouts clip cells: move trailing items into the overflow button until the cell fits.
  fitCalendar(){
    const clipped=cell=>{const limit=cell.getBoundingClientRect().bottom+1;return [...cell.children].some(child=>child.getBoundingClientRect().bottom>limit)};
    for(const cell of this.el('calendar').querySelectorAll('.day')){
      const tags=[...cell.querySelectorAll('button.event:not(.agenda-more)')],removed=[];let hidden=Number(cell.querySelector('.agenda-more')?.dataset.hidden||0);
      while(tags.length&&clipped(cell)){const tag=tags.pop();removed.push(tag);tag.remove();this.moreButton(cell,++hidden)}
      // A single hidden item takes the same room as its overflow button, so show the item itself.
      if(hidden===1&&removed.length===1){cell.querySelector('.agenda-more').replaceWith(removed[0])}
    }
  },
  agendaLabel(entry){const source={personal:'Compromisso',reminders:'Lembrete',training:'openGym / Garmin',meals:'Mealie',holidays:'Feriado',homeassistant:'Home Assistant'}[entry.source]||'Agenda';return [entry.time,entry.title,entry.status,source].filter(Boolean).join(' · ')},
  activateAgenda(entry){
    if(entry.source==='personal'||entry.source==='reminders'){const item=this.state.entries.find(x=>entry.id===entry.source+':'+x.id);if(item)this.open(item.kind,item)}
    else if(entry.source==='training')window.location.assign('/opengym');
    else if(entry.source==='meals')window.location.assign('/mealie');
  },
  async loadAgenda(range){
    const end=new Date(range.start);end.setDate(end.getDate()+range.count-1);const value={start:this.day(range.start),end:this.day(end)},key=value.start+':'+value.end;this.agendaWanted=key;
    if(this.agendaData?.start===value.start&&this.agendaData?.end===value.end){if(this.agendaPending){this.agendaPending=null;this.agendaRequest=(this.agendaRequest||0)+1}this.agendaSources();return}
    if(this.agendaPending===key)return;
    this.agendaPending=key;const request=this.agendaRequest=(this.agendaRequest||0)+1;this.text('agenda-sources','Carregando agenda…');
    try{const result=await this.api('mirror/agenda',value);if(request!==this.agendaRequest||key!==this.agendaWanted)return;this.agendaData=result;this.agendaPending=null;this.calendar()}
    catch(e){if(request!==this.agendaRequest||key!==this.agendaWanted)return;this.agendaPending=null;this.text('agenda-sources','Agenda indisponível · tente ↻');this.status(e.message)}
  },
  agendaSources(){const root=this.el('agenda-sources');root.replaceChildren();for(const source of this.agendaData?.sources||[]){const badge=document.createElement('span');const label={training:'openGym',meals:'Mealie',homeassistant:'Home Assistant'}[source.source]||source.source;badge.textContent=label+': '+(source.status==='ok'?source.count+' itens':source.status==='unauthorized'?'sem acesso':'indisponível');badge.className='agenda-source '+(source.status==='ok'?'':'unavailable');root.append(badge)}},
  showAgenda(day=null){
    if(!this.agendaData){this.status('Aguarde a agenda carregar ou toque em ↻.');return}
    let dialog=this.root.querySelector('#mirror-agenda-dialog');if(!dialog){dialog=document.createElement('dialog');dialog.id='mirror-agenda-dialog';this.root.append(dialog)}dialog.replaceChildren();
    const heading=document.createElement('h2');heading.textContent=day?new Date(day+'T12:00:00').toLocaleDateString('pt-BR',{weekday:'long',day:'numeric',month:'long'}):'Agenda do período';
    const note=document.createElement('p');note.textContent='Horários de Brasília · treinos e refeições são editados no aplicativo de origem.';
    const list=document.createElement('div');list.className='agenda-list';const rows=this.agendaData.items.filter(x=>(!day||x.day===day)&&(!this.agendaFilter||x.source===this.agendaFilter)).sort((a,b)=>a.day.localeCompare(b.day));let previousDay;
    if(!rows.length)list.textContent='Nenhum item neste período.';
    for(const entry of rows){if(!day&&previousDay!==entry.day){const group=document.createElement('h3');group.textContent=new Date(entry.day+'T12:00:00').toLocaleDateString('pt-BR',{weekday:'long',day:'numeric',month:'long'});list.append(group);previousDay=entry.day}const row=document.createElement(entry.source==='holidays'?'p':'button');row.className='agenda-row agenda-'+entry.source;row.textContent=this.agendaLabel(entry);if(entry.source!=='holidays')row.onclick=()=>{dialog.close();this.activateAgenda(entry)};list.append(row)}
    const close=document.createElement('button');close.textContent='Fechar';close.onclick=()=>dialog.close();dialog.append(heading,note,list,close);dialog.showModal();
  },
  fitness(){const f=this.state.fitness,rings=this.el('rings'),chart=this.el('chart');rings.replaceChildren();chart.replaceChildren();if(!f?.available){rings.textContent=f?.reason||'Sem dados de treinos.';chart.textContent='Dados indisponíveis.';this.text('totals','');return}const now=new Date(),week=new Date(now);week.setDate(now.getDate()-((now.getDay()+6)%7));const weekKey=this.day(week),rows=f.workouts.filter(w=>w.date>=weekKey);const values=[rows.length,rows.reduce((n,w)=>n+(w.minutes||0),0),rows.reduce((n,w)=>n+(w.calories||0),0)];this.text('range',week.toLocaleDateString('pt-BR',{day:'2-digit',month:'2-digit'}));
    const g=this.state.goals,labels=['Treinos','Minutos','Calorias'],keys=['sessions','minutes','calories'];for(let i=0;i<3;i++){const wrap=document.createElement('div');wrap.className='goal';const ring=document.createElement('div');ring.className='ring ring-'+i;const pct=g?Math.min(100,Math.round(values[i]/g[keys[i]]*100)):0;ring.style.setProperty('--progress',pct+'%');const value=document.createElement('strong');value.textContent=g?pct+'%':'—';ring.append(value);const label=document.createElement('span');label.textContent=labels[i];const detail=document.createElement('small');detail.textContent=g?Math.round(values[i]).toLocaleString('pt-BR')+' / '+g[keys[i]].toLocaleString('pt-BR'):'Defina a meta';wrap.append(ring,label,detail);rings.append(wrap)}
    const buckets=Array.from({length:7},(_,i)=>{const d=new Date(now);d.setDate(d.getDate()-6+i);const list=f.workouts.filter(w=>w.date===this.day(d));return {d,list,minutes:list.reduce((n,w)=>n+(w.minutes||0),0)}}),max=Math.max(1,...buckets.map(b=>b.minutes));let missing=0;for(const b of buckets){const col=document.createElement('div');col.className='bar-col';const value=document.createElement('small');value.textContent=Math.round(b.minutes);const track=document.createElement('div');track.className='bar-track';const bar=document.createElement('div');bar.className='bar';bar.style.height=Math.max(0,b.minutes/max*100)+'%';track.append(bar);const label=document.createElement('span');label.textContent=b.d.toLocaleDateString('pt-BR',{weekday:'short'}).replace('.','');col.title=b.d.toLocaleDateString('pt-BR')+': '+Math.round(b.minutes)+' minutos';col.append(value,track,label);chart.append(col);missing+=b.list.filter(w=>w.calories===null).length}const recent=buckets.flatMap(b=>b.list);this.text('totals',recent.length+' treinos · '+Math.round(recent.reduce((s,w)=>s+(w.calories||0),0)).toLocaleString('pt-BR')+' kcal registradas'+(missing?' · '+missing+' treino(s) sem calorias':''))},
  weatherLabel(code){return code===0?['☀','Céu limpo']:code<=3?['⛅','Parcialmente nublado']:code<=48?['☁','Neblina']:code<=67?['🌧','Chuva']:code<=77?['❄','Neve']:code<=82?['🌦','Pancadas de chuva']:code<=86?['❄','Neve']:['⛈','Trovoadas']},
  renderWeather(w){const root=this.el('weather');root.replaceChildren();const current=document.createElement('div');current.className='current-weather';const label=this.weatherLabel(w.current.weather_code),unit=this.state?.settings?.temperatureUnit||'C';current.textContent=label[0]+' '+this.temperature(w.current.temperature_2m)+'°'+unit;const description=document.createElement('p');description.textContent=label[1]+' · '+w.location;const forecast=document.createElement('div');forecast.className='forecast';w.daily.time.forEach((day,i)=>{const item=document.createElement('div');item.textContent=new Date(day+'T12:00:00').toLocaleDateString('pt-BR',{weekday:'short'})+' '+this.weatherLabel(w.daily.weather_code[i])[0]+' '+this.temperature(w.daily.temperature_2m_max[i])+'° / '+this.temperature(w.daily.temperature_2m_min[i])+'°';forecast.append(item)});root.append(current,description,forecast)},
  async weather(){
    if(!this.session||!this.state?.settings?.weatherLocation||this.state.settings.widgets.weather===false)return;
    const key=this.weatherKey;
    try{const result=await this.api('mirror/weather',{});if(key!==this.weatherKey)return;this.lastWeather=result;this.renderWeather(result)}catch(e){if(key===this.weatherKey)this.text('weather',e.message)}
  },
  renderNews(result){const root=this.el('news');root.replaceChildren();for(const item of result.items.slice(0,this.state?.settings?.newsCount||5)){const a=document.createElement('a');const url=new URL(item.url);if(url.protocol!=='https:'||url.hostname!=='news.google.com')continue;a.href=url.href;a.target='_blank';a.rel='noopener noreferrer';a.textContent=item.title;root.append(a)}if(!root.children.length)root.textContent='Nenhuma notícia disponível.';this.text('news-stamp','Google Notícias · '+new Date(result.updatedAt).toLocaleTimeString('pt-BR',{hour:'2-digit',minute:'2-digit'}))},
  async news(){if(this.state?.settings?.widgets?.news===false)return;try{this.lastNews=await this.api('mirror/news');this.renderNews(this.lastNews)}catch(e){this.text('news','Não foi possível carregar as notícias. Use ↻ para tentar novamente.')}}
});

/* AuroraLAB home: a real MagicMirror module, isolated per central identity. */
const wrappedReelPalettes = [
  ['#b943d3','#6b267f','#250a35'], ['#118eaf','#284cb0','#0b153b'],
  ['#db8516','#a04827','#38151b'], ['#21a984','#147053','#082e2c'],
  ['#cb597f','#a52d66','#380e30'], ['#8361d6','#4a3897','#1b1238'],
  ['#c89c28','#894c2c','#331b18'], ['#435875','#253448','#0b1220']
];
const wrappedSlideDuration = 7000;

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
      <nav class="glass dock" aria-label="Aplicativos"><a class="brand" href="/mirror/">AURORA LABS</a><a data-app="opengym" data-shortcut="opengym" href="/opengym"><span>🏋</span>OPENGYM</a><a data-app="mealie" data-shortcut="mealie" href="/mealie"><span>♨</span>MEALIE</a><button data-shortcut="reminders" id="mirror-notes"><span>☷</span>LEMBRETES</button><button data-shortcut="calendar" id="mirror-calendar-link"><span>▦</span>CALENDÁRIO</button><a data-app="actual" data-shortcut="actual" href="/actual"><span>▤</span>FINANÇAS</a><a data-shortcut="monitor" href="/monitor-processos.html"><span>⚙</span>MONITOR</a><a id="mirror-homeassistant" href="/homeassistant"><span aria-hidden="true">⌂</span>HOME ASSISTANT</a><a id="mirror-opencloud" hidden><span aria-hidden="true">☁</span>OPENCLOUD</a><a data-shortcut="insights" href="/mirror/#insights"><svg aria-hidden="true" width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M3 20h18M6 16v-4m6 4V8m6 8V4"/></svg>INSIGHTS</a></nav>
    </div><section id="mirror-insights" class="mirror-insights glass" aria-labelledby="mirror-insights-title" hidden>
      <a href="/mirror/#">← Voltar ao Mirror</a>
      <h1 id="mirror-insights-title" tabindex="-1">Insights</h1>
      <div class="wrapped-audio-controls">
        <button id="mirror-wrapped-tracks-refresh" type="button" hidden>Atualizar trilhas</button>
      </div>
      <p id="mirror-wrapped-audio-status" role="status"></p>
      <audio id="mirror-wrapped-audio" preload="none" loop></audio>
      <div class="insights-controls wrapped-periods" role="group" aria-label="Período do Wrapped">
        <button type="button" data-wrapped-period="semana" aria-pressed="false">Semana</button>
        <button type="button" data-wrapped-period="mes" aria-pressed="false">Mês atual</button>
        <button type="button" data-wrapped-period="ano" aria-pressed="true">Ano</button>
      </div>
      <div class="insights-reports"><button id="mirror-wrapped-report" type="button">Wrapped 2026</button><label id="mirror-wrapped-year-field">Ano <select id="mirror-wrapped-year"><option value="2026">2026</option></select></label></div>
      <p id="mirror-wrapped-status" role="status"></p><p id="mirror-wrapped-weight-notice" role="status" hidden></p>
      <a id="mirror-wrapped-connect" href="/opengym" hidden>Abrir openGym</a>
      <button id="mirror-wrapped-retry" type="button" hidden>Tentar novamente</button>
      <div id="mirror-wrapped-deck" hidden aria-label="Slides do Wrapped">
        <div id="mirror-wrapped-stage" class="wrapped-stage">
          <div id="mirror-wrapped-progress" class="wrapped-progress" aria-hidden="true"></div>
          <article id="mirror-wrapped-slide" tabindex="0" aria-labelledby="mirror-wrapped-caption" aria-describedby="mirror-wrapped-value mirror-wrapped-detail mirror-wrapped-source">
            <div class="wrapped-card">
              <h2 id="mirror-wrapped-caption"></h2><strong id="mirror-wrapped-value"></strong><p id="mirror-wrapped-detail"></p><canvas id="mirror-wrapped-weight-chart" width="864" height="210" role="img" hidden></canvas><small id="mirror-wrapped-source"></small>
            </div>
          </article>
          <div class="wrapped-stage-controls" aria-label="Controles da apresentação">
            <button id="mirror-wrapped-play" type="button" aria-label="Reproduzir apresentação" title="Reproduzir apresentação">▶</button>
            <button id="mirror-wrapped-sound" type="button" aria-pressed="false" aria-label="Escutar trilha" title="Escutar trilha" disabled>🔇</button>
          </div>
        </div>
        <div class="insights-controls"><button id="mirror-wrapped-prev" type="button">Anterior</button><span id="mirror-wrapped-position" role="status"></span><button id="mirror-wrapped-next" type="button">Próximo</button></div>
        <div class="insights-controls wrapped-downloads">
          <button id="mirror-wrapped-png" type="button">Baixar slide (PNG)</button>
          <button id="mirror-wrapped-zip" type="button">Baixar todos (ZIP)</button>
        </div>
        <label id="mirror-wrapped-weight-export" class="wrapped-weight-export" hidden><input id="mirror-wrapped-include-weight" type="checkbox"> Incluir peso nas imagens</label>
        <p id="mirror-wrapped-download-status" role="status"></p>
        <details class="wrapped-check">
          <summary>Conferir no openGym</summary>
          <ul id="mirror-wrapped-check-list"></ul>
          <a href="/opengym" target="_blank" rel="noopener noreferrer">Abrir openGym ↗</a>
        </details>
      </div>
    </section><footer class="mirror-footer"><span id="mirror-status" role="status"></span><button id="installApp">⬇ Instalar app</button><a data-admin hidden href="/auth/mirror/configurar">Configurar tela</a><a data-admin href="/auth/admin">Gerenciar usuários</a><a href="/auth/">Minha conta</a><a id="mirror-portal-version" href="https://github.com/marlima10/aurora-lab" title="Repositório oficial no GitHub" hidden></a></footer>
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
  async refresh(){if(this.loading)return;this.loading=true;try{this.session=await this.api('session');if(Object.hasOwn(this.session.grants,'homeassistant'))this.el('homeassistant').href='/homeassistant';this.root.querySelectorAll('[data-admin]').forEach(e=>{e.hidden=!this.session.admin});this.root.querySelectorAll('[data-app]').forEach(e=>{e.hidden=!Object.hasOwn(this.session.grants,e.dataset.app)});this.state=await this.api('mirror/state');this.agendaData=null;this.agendaPending=null;this.agendaRequest=(this.agendaRequest||0)+1;this.applySettings();this.render();this.status('Atualizado às '+new Date().toLocaleTimeString('pt-BR',{hour:'2-digit',minute:'2-digit'}))}catch(e){this.status(e.message);if(!this.state){this.text('reminders','Entre na sua conta ou tente atualizar a página.');this.text('rings','Dados indisponíveis.');this.text('chart','Dados indisponíveis.')}}finally{this.loading=false}},
  async save(value){const result=await this.api('mirror/save',value);Object.assign(this.state,result);this.agendaData=null;this.agendaPending=null;this.agendaRequest=(this.agendaRequest||0)+1;this.render();this.status('Alteração salva.')},
  bind(){
    this.backgroundRotation=new window.AuroraMirrorBackgrounds(this.root);
    this.bindInsights();
    window.addEventListener('storage',e=>{if(e.key==='aurora.mirror.settings.updated')this.refresh()});document.addEventListener('visibilitychange',()=>{if(!document.hidden)this.refresh()});window.addEventListener('resize',()=>{clearTimeout(this.resizeTimer);this.resizeTimer=setTimeout(()=>this.calendar(),200)});
    this.el('add-reminder').onclick=()=>this.open('reminder');this.el('notes').onclick=()=>this.open('reminder');this.el('add-event').onclick=()=>this.open('event');this.el('goals').onclick=()=>this.open('goals');
    this.el('calendar-link').onclick=()=>{this.el('calendar').scrollIntoView({behavior:'smooth',block:'center'});this.el('add-event').focus()};
    this.el('source').onchange=e=>{this.agendaFilter=e.target.value;this.calendar()};this.el('today').onclick=()=>{this.month=new Date();this.calendar()};this.el('agenda').onclick=()=>this.showAgenda();this.el('prev').onclick=()=>this.shiftCalendar(-1);this.el('next').onclick=()=>this.shiftCalendar(1);this.el('view').onchange=e=>{this.calendarView=e.target.value;this.calendar()};
    this.el('refresh').onclick=()=>{this.refresh();this.news();if(this.state?.settings?.weatherLocation)this.weather()};this.el('cancel').onclick=()=>this.el('dialog').close();
    this.el('form').onsubmit=async e=>{e.preventDefault();const button=e.submitter;button.disabled=true;this.text('form-error','');try{const f=new FormData(e.target);let value=this.edit==='goals'?{action:'goals',sessions:Number(f.get('sessions')),minutes:Number(f.get('minutes')),calories:Number(f.get('calories'))}:{action:this.editItem?'edit':'add',...(this.editItem?{id:this.editItem.id}:{}),kind:this.edit,title:f.get('title'),day:f.get('day')||'',time:f.get('time')||''};await this.save(value);this.el('dialog').close()}catch(error){this.text('form-error',error.message)}finally{button.disabled=false}};
  },
  bindInsights(){
    const slide=this.el('wrapped-slide'), deck=this.el('wrapped-deck'), stage=this.el('wrapped-stage');
    const route=()=>{
      const visible=location.hash==='#insights'||(!location.hash&&new URLSearchParams(location.search).has('periodo'));
      const page=this.el('insights');
      if(visible&&!page.hidden){
        this.selectWrappedPeriod();
        return;
      }
      if(!visible&&page.hidden)return;
      this.root.querySelector('.mirror-grid').hidden=visible;
      page.hidden=!visible;
      if(visible){
        this.el('insights-title').focus();
        this.selectWrappedPeriod(true);
      }else{
        this.wrappedRequest?.abort();
        this.setWrappedPlayback(false);
        this.stopWrappedAudio();
        deck.hidden=true;
        this.wrappedSlides=[];
        this.root.querySelector('[data-shortcut="insights"]').focus();
      }
    };
    window.addEventListener('hashchange',route);
    window.addEventListener('popstate',route);
    for(const button of this.root.querySelectorAll('[data-wrapped-period]')){
      button.onclick=()=>{
        const url=new URL(location.href);
        const value=button.dataset.wrappedPeriod;
        if(value===this.wrappedPeriod)return;
        url.searchParams.set('periodo',value);
        history.pushState(null,'',url);
        this.selectWrappedPeriod();
      };
    }
    const year=this.el('wrapped-year');
    const requested=new URLSearchParams(location.search).get('year');
    const current=new Intl.DateTimeFormat('en',{year:'numeric',timeZone:'America/Sao_Paulo'}).format(new Date());
    const selected=/^[0-9]{4}$/.test(requested||'')&&Number(requested)<=Number(current)&&Number(requested)>=1900?requested:current;
    year.replaceChildren(new Option(selected,selected));
    year.onchange=()=>{
      const url=new URL(location.href);
      url.searchParams.set('year',year.value);
      history.replaceState(null,'',url);
      this.loadWrapped();
    };
    this.el('wrapped-report').onclick=this.el('wrapped-retry').onclick=()=>this.loadWrapped(true);
    this.el('wrapped-sound').onclick=()=>this.toggleWrappedAudio();
    this.el('wrapped-play').onclick=()=>this.toggleWrappedPlayback();
    this.el('wrapped-tracks-refresh').onclick=async()=>{
      const button=this.el('wrapped-tracks-refresh');
      button.disabled=true;
      try{
        await this.api('insights/trilhas-atualizar',{});
        this.text('wrapped-audio-status','Atualização das trilhas solicitada.');
        this.checkWrappedTrack(this.wrappedTrack,30);
      }catch{this.text('wrapped-audio-status','Não foi possível solicitar a atualização.');}
      finally{button.disabled=false;}
    };
    document.addEventListener('visibilitychange',()=>{
      this.scheduleWrappedFrame();
      if(document.hidden){
        this.wrappedFade?.abort();
        this.el('wrapped-audio').pause();
      }else if(!this.el('insights').hidden){
        if(this.wrappedSoundWanted&&this.wrappedTrackReady)this.playWrappedAudio();
        this.checkWrappedTrack(this.wrappedTrack);
      }
    });
    this.el('wrapped-prev').onclick=()=>this.moveWrapped(-1);
    this.el('wrapped-next').onclick=()=>this.moveWrapped(1);
    this.el('wrapped-png').onclick=()=>this.downloadWrapped(false);
    this.el('wrapped-include-weight').onchange=()=>this.moveWrapped(0);
    this.el('wrapped-zip').onclick=()=>this.downloadWrapped(true);
    deck.addEventListener('keydown',event=>{
      if(event.code==='Space'&&event.target===slide){
        event.preventDefault();
        this.toggleWrappedPlayback();
        return;
      }
      if(!['ArrowLeft','ArrowRight','ArrowUp','ArrowDown'].includes(event.key))return;
      event.preventDefault();
      this.moveWrapped(['ArrowLeft','ArrowUp'].includes(event.key)?-1:1);
    });
    let wheelTime=-Infinity;
    stage.addEventListener('wheel',event=>{
      if(event.ctrlKey||Math.abs(event.deltaY)<5)return;
      const direction=Math.sign(event.deltaY);
      if(!this.canMoveWrapped(direction))return;
      event.preventDefault();
      if(event.timeStamp-wheelTime<350)return;
      wheelTime=event.timeStamp;
      this.moveWrapped(direction);
    },{passive:false});
    let touchStart=null;
    slide.addEventListener('pointerdown',event=>{
      if(!event.isPrimary||event.pointerType==='mouse')return;
      touchStart={x:event.clientX,y:event.clientY};
      slide.setPointerCapture(event.pointerId);
    });
    slide.addEventListener('pointercancel',()=>{touchStart=null});
    slide.addEventListener('pointerup',event=>{
      if(!touchStart)return;
      const dx=event.clientX-touchStart.x, dy=event.clientY-touchStart.y;
      touchStart=null;
      const delta=Math.abs(dx)>Math.abs(dy)?dx:dy;
      if(Math.abs(delta)>45)this.moveWrapped(delta<0?1:-1);
      else if(Math.abs(delta)<12)this.toggleWrappedPlayback();
    });
    route();
  },
  selectWrappedPeriod(force=false){
    const value=new URLSearchParams(location.search).get('periodo');
    const period=['semana','mes'].includes(value)?value:'ano';
    if(!force&&period===this.wrappedPeriod)return;
    this.wrappedPeriod=period;
    for(const button of this.root.querySelectorAll('[data-wrapped-period]')){
      button.setAttribute('aria-pressed',String(button.dataset.wrappedPeriod===period));
    }
    this.el('wrapped-year-field').hidden=period!=='ano';
    this.loadWrapped();
  },
  async loadWrapped(focus=false){
    this.wrappedRequest?.abort();
    const request=new AbortController();
    this.wrappedRequest=request;
    this.setWrappedPlayback(false);
    const period=this.wrappedPeriod||'ano';
    const year=this.el('wrapped-year').value;
    this.selectWrappedTrack(period,year);
    const month=new Intl.DateTimeFormat('pt-BR',{month:'long',timeZone:'America/Sao_Paulo'}).format(new Date());
    const title=period==='semana'?'Sua semana':period==='mes'?'Seu mês de '+month:'Seu '+year;
    this.el('wrapped-report').textContent=title;
    this.el('wrapped-deck').hidden=true;
    this.el('wrapped-connect').hidden=true;
    this.el('wrapped-retry').hidden=true;
    this.text('wrapped-status','Carregando o Wrapped…');
    this.text('wrapped-download-status','');
    this.el('wrapped-include-weight').checked=false;
    this.el('wrapped-weight-export').hidden=true;
    this.el('wrapped-weight-notice').hidden=true;
    try{
      // Permit the initial refresh to finish without storing report data in the browser.
      for(let attempt=0;attempt<30;attempt++){
        const response=await fetch('/auth/insights/wrapped?'+new URLSearchParams({year,periodo:period}),{
          credentials:'same-origin',cache:'no-store',signal:request.signal
        });
        if(request.signal.aborted)return;
        if(!response.ok)throw Error(response.status===403?'Entre na sua conta para abrir o Wrapped.':'Insights indisponível no momento.');
        if(response.status===202){
          this.text('wrapped-status','O relatório está sendo calculado…');
          await new Promise(resolve=>setTimeout(resolve,5000));
          if(request.signal.aborted)return;
          continue;
        }
        const report=await response.json();
        if(request.signal.aborted)return;
        if(Array.isArray(report.years)){
          const years=report.years.filter(value=>Number.isInteger(value)&&value>=1900);
          this.el('wrapped-year').replaceChildren(...[...new Set([Number(year),...years])]
            .sort((a,b)=>b-a).map(value=>new Option(value,value,false,String(value)===year)));
        }
        if(report.status==='unavailable'){
          this.text('wrapped-status',report.message||'Dados indisponíveis.');
          this.el('wrapped-connect').hidden=false;
          return;
        }
        const weight=report.scope==='individual'?report.weight:null;
        const hasWeight=weight?.status==='available';
        const notice=this.el('wrapped-weight-notice');
        notice.textContent=weight?.status==='unavailable'?'Peso do openGym indisponível no momento.':
          weight?.invalid_count?'Registros de peso inválidos ignorados: '+weight.invalid_count+'.':'';
        notice.hidden=!notice.textContent;
        if(!hasWeight&&!report.activity_count){
          this.text('wrapped-status','Nenhum treino ou peso registrado neste período.');
          this.el('wrapped-connect').hidden=false;
          return;
        }
        this.wrappedSlides=this.buildWrappedSlides(report,period,title);
        this.wrappedPrefix=period==='ano'?'wrapped-'+year:'insights-'+period+'-'+report.period.start;
        this.wrappedIndex=0;
        this.el('wrapped-weight-export').hidden=!hasWeight;
        this.renderWrappedCheck(this.wrappedSlides);
        this.text('wrapped-status',report.scope==='family'?'Relatório da família':'Relatório individual');
        this.el('wrapped-deck').hidden=false;
        this.wrappedElapsed=0;
        this.wrappedFinished=false;
        this.el('wrapped-progress').replaceChildren(...this.wrappedSlides.map(()=>document.createElement('span')));
        this.moveWrapped(0);
        this.setWrappedPlayback(!matchMedia('(prefers-reduced-motion: reduce)').matches);
        if(focus)this.el('wrapped-slide').focus({preventScroll:true});
        if(matchMedia('(max-height: 520px)').matches||focus){
          this.el('wrapped-stage').scrollIntoView({block:'nearest'});
        }
        return;
      }
      this.text('wrapped-status','O relatório ainda está sendo calculado.');
    }catch(error){
      if(request.signal.aborted)return;
      this.text('wrapped-status',error instanceof TypeError?'Insights indisponível no momento.':error.message);
    }
    if(!request.signal.aborted)this.el('wrapped-retry').hidden=false;
  },
  selectWrappedTrack(period,year){
    const query=new URLSearchParams({periodo:period,year}).toString();
    if(this.wrappedTrack===query)return;
    this.wrappedTrack=query;
    this.wrappedTrackReady=false;
    this.updateWrappedSound();
    this.checkWrappedTrack(query);
  },
  async checkWrappedTrack(query,polls=0){
    if(!query||query!==this.wrappedTrack)return;
    try{
      const session=this.session||await this.api('session');
      if(query!==this.wrappedTrack)return;
      const profile=session.username||null;
      if(profile!==this.wrappedSoundProfile){
        this.wrappedSoundProfile=profile;
        try{this.wrappedPreferSound=profile&&localStorage.getItem('aurora.insights.sound.'+profile)==='on';}
        catch{this.wrappedPreferSound=false;}
      }
      this.el('wrapped-tracks-refresh').hidden=session.admin!==true||session.tablet===true;
    }catch{}
    const endpoint='/auth/insights/trilhas-status?'+query;
    let result={};
    try{
      const response=await fetch(endpoint,{credentials:'same-origin',cache:'no-store'});
      if(response.ok)result=await response.json();
    }catch{}
    if(query!==this.wrappedTrack)return;
    this.wrappedTrackReady=result.available===true;
    const warnings=result.warnings||{};
    const labels={unsupported:'nomes ou formatos não aceitos',duplicate:'faixas com nomes repetidos',size:'arquivos acima do limite'};
    const notes=Object.entries(labels).filter(([code])=>warnings[code]>0)
      .map(([code,label])=>warnings[code]+' '+label);
    const availability=!this.wrappedTrackReady?(result.state==='unavailable'?'Fonte das trilhas indisponível.':'Sem trilha para este período.'):'';
    const state=result.state==='syncing'?'Atualizando trilhas…':availability;
    if(result.state==='syncing'&&polls>0){
      clearTimeout(this.wrappedSoundPoll);
      this.wrappedSoundPoll=setTimeout(()=>this.checkWrappedTrack(query,polls-1),6000);
    }
    this.text('wrapped-audio-status',[state,...notes].filter(Boolean).join(' · '));
    this.updateWrappedSound();
    if(this.wrappedSoundWanted&&!document.hidden&&this.wrappedTrackReady){
      if(this.wrappedLoadedTrack!==query)await this.replaceWrappedAudio(query);
    }else if(this.wrappedLoadedTrack!==query){
      await this.replaceWrappedAudio(null);
    }
  },
  updateWrappedSound(){
    const button=this.el('wrapped-sound');
    const enabled=this.wrappedSoundWanted===true&&this.wrappedTrackReady===true;
    button.disabled=!this.wrappedTrackReady;
    button.setAttribute('aria-pressed',String(enabled));
    button.textContent=enabled?'🔊':'🔇';
    const label=enabled?'Silenciar trilha':'Escutar trilha';
    button.setAttribute('aria-label',label);
    button.title=label;
  },
  toggleWrappedAudio(){
    if(!this.wrappedTrackReady)return;
    const audio=this.el('wrapped-audio');
    this.wrappedSoundWanted=!this.wrappedSoundWanted;
    this.wrappedPreferSound=this.wrappedSoundWanted;
    if(this.wrappedSoundProfile){
      try{localStorage.setItem('aurora.insights.sound.'+this.wrappedSoundProfile,this.wrappedSoundWanted?'on':'off');}catch{}
    }
    this.updateWrappedSound();
    if(!this.wrappedSoundWanted){
      this.wrappedFade?.abort();
      audio.pause();
      return;
    }
    this.playWrappedAudio();
  },
  playWrappedAudio(){
    const audio=this.el('wrapped-audio');
    const query=this.wrappedTrack;
    if(this.wrappedLoadedTrack!==query){
      audio.src='/auth/insights/trilha?'+query;
      this.wrappedLoadedTrack=query;
    }
    audio.volume=0;
    audio.play().then(()=>{
      if(this.wrappedSoundWanted&&this.wrappedTrack===query&&!document.hidden)this.fadeWrappedAudio(.6);
      else audio.pause();
    }).catch(()=>{
      if(this.wrappedTrack!==query||!this.wrappedSoundWanted||document.hidden)return;
      this.wrappedSoundWanted=false;
      this.updateWrappedSound();
      this.text('wrapped-audio-status','Toque no controle de som para iniciar a trilha.');
    });
  },
  async replaceWrappedAudio(query){
    const audio=this.el('wrapped-audio');
    const requested=this.wrappedTrack;
    if(!audio.paused)await this.fadeWrappedAudio(0);
    if(this.wrappedTrack!==requested)return;
    audio.pause();
    audio.removeAttribute('src');
    audio.load();
    this.wrappedLoadedTrack=null;
    if(query&&this.wrappedSoundWanted&&!document.hidden)this.playWrappedAudio();
  },
  stopWrappedAudio(){
    clearTimeout(this.wrappedSoundPoll);
    this.wrappedSoundWanted=false;
    this.wrappedTrack=null;
    this.wrappedTrackReady=false;
    this.replaceWrappedAudio(null);
  },
  fadeWrappedAudio(target){
    this.wrappedFade?.abort();
    const fade=new AbortController();
    this.wrappedFade=fade;
    const audio=this.el('wrapped-audio');
    if(matchMedia('(prefers-reduced-motion: reduce)').matches||document.hidden){
      audio.volume=target;
      return Promise.resolve();
    }
    const from=audio.volume, start=performance.now();
    return new Promise(resolve=>{
      fade.signal.addEventListener('abort',resolve,{once:true});
      const frame=now=>{
        if(fade.signal.aborted)return;
        const fraction=Math.min(1,(now-start)/1000);
        audio.volume=from+(target-from)*fraction;
        if(fraction<1)requestAnimationFrame(frame);
        else resolve();
      };
      requestAnimationFrame(frame);
    });
  },
  buildWrappedSlides(report,period='ano',title){
    const format=new Intl.NumberFormat('pt-BR',{maximumFractionDigits:2});
    const date=value=>value?.split('-').reverse().join('/')||'';
    const source=[report.source,[date(report.period?.start),date(report.period?.end)].filter(Boolean).join(' a ')].filter(Boolean).join(' · ');
    const slides=[];
    const add=(title,value,detail='')=>slides.push({title,value,detail,source});
    if(report.activity_count>0)add('Treinos no período',format.format(report.activity_count));
    if(report.duration_label)add('Duração dos treinos',report.duration_label,report.missing_duration_count?
      format.format(report.missing_duration_count)+' treinos sem duração registrada.':'');
    if(report.sports?.length){
      const [main,...others]=report.sports;
      add('Modalidades',format.format(main.count),[main.sport,...others.map(item=>item.sport+': '+format.format(item.count))].join(' · '));
    }
    if(report.distance?.workouts>0){
      const kilometers=value=>format.format(value)+' km';
      const breakdown=report.distance.sports.map(item=>item.sport+' '+kilometers(item.kilometers));
      add('Distância por modalidade',kilometers(report.distance.kilometers),
        [format.format(report.distance.workouts)+' de '+format.format(report.activity_count)+' treinos com distância calculada',
          ...breakdown].join(' · '));
    }
    if(report.longest?.duration_label)add('Treino mais longo',report.longest.duration_label,
      [report.longest.sport,date(report.longest.date)].filter(Boolean).join(' · '));
    const month=report.strongest_month;
    const strongest=month?new Intl.DateTimeFormat('pt-BR',{month:'long',timeZone:'UTC'}).format(new Date(month+'-01T00:00:00Z')):'';
    const peak=report.strongest_period;
    const peakLabel=period==='semana'?'Dia mais forte':'Semana mais forte';
    const range=peak&&[date(peak.start),...(peak.start===peak.end?[]:[date(peak.end)])].join(' a ');
    const peakDetail=peak?peakLabel+': '+range+' · '+peak.duration_label:strongest?'Mês mais forte: '+strongest:'';
    if(report.longest_streak_days>0)add('Maior sequência',format.format(report.longest_streak_days)+' dias',peakDetail);
    else if(peak)add(peakLabel,peak.duration_label,range);
    else if(strongest)add('Mês mais forte',strongest);
    if(report.calories?.count>0)add('Calorias registradas',format.format(report.calories.total)+' kcal',
      format.format(report.calories.count)+' de '+format.format(report.activity_count)+' treinos com calorias');
    if(report.strength?.sets>0)add('Séries de força',format.format(report.strength.sets),
      [report.strength.reps>0?format.format(report.strength.reps)+' com repetições':'',
        report.strength.load>0?format.format(report.strength.load)+' com carga':''].filter(Boolean).join(' · '));
    const summary=[report.activity_count>0?format.format(report.activity_count)+' treinos':'',report.duration_label,peakDetail];
    if(report.first_activity_date)summary.push('Primeiro treino: '+date(report.first_activity_date));
    if(report.routines>0)summary.push('Rotinas cadastradas: '+format.format(report.routines));
    const weight=report.scope==='individual'?report.weight:null;
    const weightFormat=new Intl.NumberFormat('pt-BR',{minimumFractionDigits:1,maximumFractionDigits:1});
    let weightDetail='';
    if(weight?.status==='available'){
      const amount=weightFormat.format(weight.latest)+' '+weight.unit;
      const change=weight.count>1?new Intl.NumberFormat('pt-BR',{
        minimumFractionDigits:1,maximumFractionDigits:1,signDisplay:'exceptZero'
      }).format(weight.change)+' '+weight.unit+' desde '+date(weight.first_date):'';
      weightDetail=['Peso no openGym: '+amount,change].filter(Boolean).join(' · ');
      const detail=[change,weight.count===1?'1 registro no período':weight.count+' registros no período'];
      slides.push({title:'Peso corporal',value:amount,detail:detail.filter(Boolean).join(' · '),
        source:['openGym · peso registrado',[date(report.period?.start),date(report.period?.end)].join(' a ')].join(' · '),
        weightOnly:true,months:weight.months||[],unit:weight.unit});
    }
    const onlyWeight=slides.length>0&&slides.every(slide=>slide.weightOnly);
    add('Resumo do período',period==='ano'?report.period?.start?.slice(0,4)||'':title,summary.filter(Boolean).join(' · '));
    const finalSlide=slides.at(-1);
    finalSlide.weightDetail=weightDetail;
    if(onlyWeight){
      finalSlide.weightOnly=true;
      finalSlide.source=slides[0].source;
    }
    return slides;
  },
  renderWrappedCheck(slides){
    const instructions={
      'Treinos no período':'Histórico. Conte os treinos nas datas do slide.',
      'Duração dos treinos':'Histórico. Some a duração registrada entre o início e o fim de cada treino.',
      'Distância por modalidade':'Histórico de cardio. Multiplique a velocidade registrada em km/h pelos minutos das séries concluídas e divida por 60.',
      'Modalidades':'Histórico. Confira as modalidades dos treinos importados e os exercícios dos treinos registrados no openGym.',
      'Treino mais longo':'Histórico. Compare a duração registrada e confira o esporte e a data.',
      'Maior sequência':'Histórico. Conte os dias seguidos com treino e compare as durações no intervalo indicado.',
      'Dia mais forte':'Histórico. Compare a duração total dos treinos por dia.',
      'Semana mais forte':'Histórico. Compare as durações de segunda a domingo dentro do mês.',
      'Mês mais forte':'Histórico. Compare a duração total dos treinos por mês.',
      'Calorias registradas':'Histórico. Some apenas as calorias presentes nos registros.',
      'Séries de força':'Histórico. Conte as séries com carga ou repetições preenchidas.',
      'Peso corporal':'Peso corporal. Compare o último peso e o primeiro registro do período.'
    };
    const items=slides.filter(({title})=>Object.hasOwn(instructions,title)).map(({title})=>{
      const item=document.createElement('li');
      const name=document.createElement('strong');
      name.textContent=title;
      item.append(name,document.createTextNode(' · '+instructions[title]));
      return item;
    });
    this.el('wrapped-check-list').replaceChildren(...items);
  },
  async downloadWrapped(all){
    const slides=this.wrappedSlides;
    if(this.wrappedExporting||!slides?.length)return;
    const includeWeight=this.el('wrapped-include-weight').checked;
    const indices=(all?slides.map((_,index)=>index):[this.wrappedIndex]).filter(index=>includeWeight||!slides[index].weightOnly);
    if(!indices.length)return;
    const prefix=this.wrappedPrefix;
    const request=this.wrappedRequest;
    const palette=getComputedStyle(this.el('wrapped-slide'));
    const ink=palette.color;
    const buttons=[this.el('wrapped-png'),this.el('wrapped-zip')];
    this.wrappedExporting=true;
    buttons.forEach(button=>{button.disabled=true});
    this.text('wrapped-download-status','Preparando '+(all?'o ZIP…':'o PNG…'));
    try{
      const files=[];
      for(const index of indices){
        if(request.signal.aborted)return;
        const slide=slides[index];
        const detail=[slide.detail,includeWeight?slide.weightDetail:''].filter(Boolean).join(' · ');
        const png=await this.wrappedPng({...slide,detail},wrappedReelPalettes[index%wrappedReelPalettes.length],ink);
        files.push({name:prefix+'-'+String(index+1).padStart(2,'0')+'.png',png});
      }
      const blob=all?await this.wrappedZip(files):files[0].png;
      if(request.signal.aborted||this.wrappedRequest!==request)return;
      const url=URL.createObjectURL(blob);
      const link=document.createElement('a');
      link.href=url;
      link.download=all?prefix+'.zip':files[0].name;
      this.root.append(link);
      link.click();
      link.remove();
      setTimeout(()=>URL.revokeObjectURL(url),60000);
      this.text('wrapped-download-status','Download iniciado.');
    }catch{
      if(this.wrappedRequest===request&&!request.signal.aborted)this.text('wrapped-download-status','Não foi possível gerar o arquivo. Tente novamente.');
    }finally{
      this.wrappedExporting=false;
      this.syncWrappedDownloads();
    }
  },
  syncWrappedDownloads(){
    const includeWeight=this.el('wrapped-include-weight').checked;
    const slides=this.wrappedSlides||[];
    this.el('wrapped-png').disabled=this.wrappedExporting||(!includeWeight&&Boolean(slides[this.wrappedIndex]?.weightOnly));
    this.el('wrapped-zip').disabled=this.wrappedExporting||(!includeWeight&&slides.every(slide=>slide.weightOnly));
  },
  drawWrappedWeightChart(context,months,ink){
    const weights=months.map(point=>point.weight);
    const min=Math.min(...weights), max=Math.max(...weights);
    const monthNames=['Jan','Fev','Mar','Abr','Mai','Jun','Jul','Ago','Set','Out','Nov','Dez'];
    context.fillStyle=ink;
    context.strokeStyle=ink;
    context.lineWidth=6;
    context.font='36px system-ui, sans-serif';
    context.textAlign='center';
    context.textBaseline='middle';
    let previous;
    for(const {month,weight} of months){
      const index=Number(month.slice(5))-1;
      const x=32+index*800/11, y=max===min?78:142-(weight-min)/(max-min)*116;
      if(previous&&index===previous.index+1){
        context.beginPath();
        context.moveTo(previous.x,previous.y);
        context.lineTo(x,y);
        context.stroke();
      }
      context.beginPath();
      context.arc(x,y,10,0,2*Math.PI);
      context.fill();
      context.fillText(monthNames[index],x,184);
      previous={x,y,index};
    }
  },
  wrappedPng(slide,background,ink){
    const canvas=document.createElement('canvas');
    canvas.width=1080;
    canvas.height=1920;
    const context=canvas.getContext('2d');
    const gradient=context.createRadialGradient(210,330,0,210,330,1750);
    background.forEach((color,index)=>gradient.addColorStop([0,.48,1][index],color));
    context.fillStyle=gradient;
    context.fillRect(0,0,1080,1920);

    const layout=[[slide.title,64,750],[slide.value,144,900],[slide.detail,54,400],[slide.source,44,400]];
    const blocks=layout.filter(([text])=>text).map(([text,size,weight])=>{
      context.font=weight+' '+size+'px system-ui, sans-serif';
      const lines=[];
      let line='';
      for(const word of text.split(/\s+/)){
        const next=line?line+' '+word:word;
        if(line&&context.measureText(next).width>864){
          lines.push(line);
          line=word;
        }else line=next;
      }
      lines.push(line);
      return {font:context.font,lines,lineHeight:size*1.22};
    });
    const gap=36;
    const chartHeight=slide.months?.length?210+gap:0;
    const height=blocks.reduce((total,{lines,lineHeight})=>total+lines.length*lineHeight,0)+gap*(blocks.length-1)+chartHeight;
    const scale=Math.min(1,1440/height);
    const center=(1920-height*scale)/2;
    context.beginPath();
    context.roundRect(72,center-72,936,height*scale+144,54);
    context.fillStyle='rgba(9,12,20,.62)';
    context.fill();
    context.strokeStyle='rgba(255,255,255,.24)';
    context.lineWidth=2;
    context.stroke();
    context.translate(540,center);
    context.scale(scale,scale);
    context.fillStyle=ink;
    context.textAlign='center';
    context.textBaseline='middle';
    let top=0;
    for(const [index,{font,lines,lineHeight}] of blocks.entries()){
      if(chartHeight&&index===blocks.length-1){
        context.save();
        context.translate(-432,top);
        this.drawWrappedWeightChart(context,slide.months,ink);
        context.restore();
        top+=chartHeight;
      }
      context.font=font;
      context.fillStyle=index===1?'#d9ff73':ink;
      for(const line of lines){
        context.fillText(line,0,top+lineHeight/2,864);
        top+=lineHeight;
      }
      top+=gap;
    }
    return new Promise((resolve,reject)=>canvas.toBlob(blob=>blob?resolve(blob):reject(Error('PNG indisponível')),'image/png'));
  },
  async wrappedZip(files){
    // The PNGs are already compressed. Store them directly in a standard ZIP.
    const local=[], directory=[];
    const encoder=new TextEncoder();
    const table=Uint32Array.from({length:256},(_,value)=>{
      for(let bit=0;bit<8;bit++)value=(value>>>1)^((value&1)?0xedb88320:0);
      return value;
    });
    let position=0, directorySize=0;
    for(const {name,png} of files){
      const nameBytes=encoder.encode(name);
      const data=new Uint8Array(await png.arrayBuffer());
      let crc=0xffffffff;
      for(const byte of data)crc=(crc>>>8)^table[(crc^byte)&255];
      crc^=0xffffffff;
      const header=new DataView(new ArrayBuffer(30));
      header.setUint32(0,0x04034b50,true);
      header.setUint16(4,20,true);
      header.setUint16(12,0x21,true);
      header.setUint32(14,crc,true);
      header.setUint32(18,data.length,true);
      header.setUint32(22,data.length,true);
      header.setUint16(26,nameBytes.length,true);
      const entry=new DataView(new ArrayBuffer(46));
      entry.setUint32(0,0x02014b50,true);
      entry.setUint16(4,20,true);
      new Uint8Array(entry.buffer,6,26).set(new Uint8Array(header.buffer,4,26));
      entry.setUint32(42,position,true);
      local.push(header.buffer,nameBytes,png);
      directory.push(entry.buffer,nameBytes);
      position+=header.byteLength+nameBytes.length+data.length;
      directorySize+=entry.byteLength+nameBytes.length;
    }
    const end=new DataView(new ArrayBuffer(22));
    end.setUint32(0,0x06054b50,true);
    end.setUint16(8,files.length,true);
    end.setUint16(10,files.length,true);
    end.setUint32(12,directorySize,true);
    end.setUint32(16,position,true);
    return new Blob([...local,...directory,end.buffer],{type:'application/zip'});
  },
  canMoveWrapped(offset){
    const next=this.wrappedIndex+offset;
    return next>=0&&next<(this.wrappedSlides?.length||0);
  },
  toggleWrappedPlayback(){
    if(this.wrappedFinished){
      this.moveWrapped(-this.wrappedIndex);
      this.wrappedFinished=false;
      this.wrappedElapsed=0;
    }
    this.setWrappedPlayback(!this.wrappedPlaying);
  },
  setWrappedPlayback(playing){
    this.wrappedPlaying=playing;
    const button=this.el('wrapped-play');
    const label=playing?'Pausar apresentação':this.wrappedFinished?'Repetir apresentação':'Reproduzir apresentação';
    button.textContent=playing?'❚❚':this.wrappedFinished?'↻':'▶';
    button.setAttribute('aria-label',label);
    button.title=label;
    this.scheduleWrappedFrame();
  },
  scheduleWrappedFrame(){
    cancelAnimationFrame(this.wrappedFrame);
    if(!this.wrappedPlaying||document.hidden||this.el('wrapped-deck').hidden)return;
    let previous=performance.now();
    const frame=now=>{
      this.wrappedElapsed+=Math.max(0,now-previous);
      previous=now;
      if(this.wrappedElapsed>=wrappedSlideDuration){
        if(this.canMoveWrapped(1)){
          this.moveWrapped(1);
          return;
        }
        this.wrappedElapsed=wrappedSlideDuration;
        this.renderWrappedProgress();
        this.wrappedFinished=true;
        this.setWrappedPlayback(false);
        return;
      }
      this.renderWrappedProgress();
      this.wrappedFrame=requestAnimationFrame(frame);
    };
    this.wrappedFrame=requestAnimationFrame(frame);
  },
  renderWrappedProgress(){
    const segments=this.el('wrapped-progress').children;
    for(let index=0;index<segments.length;index++){
      const fraction=index<this.wrappedIndex?1:index===this.wrappedIndex?this.wrappedElapsed/wrappedSlideDuration:0;
      segments[index].style.setProperty('--progress',String(fraction));
    }
  },
  moveWrapped(offset){
    const slides=this.wrappedSlides;
    if(!slides?.length)return;
    if(offset&&!this.canMoveWrapped(offset))return;
    this.wrappedIndex+=offset;
    if(offset){
      this.wrappedElapsed=0;
      this.wrappedFinished=false;
      this.setWrappedPlayback(this.wrappedPlaying);
    }
    this.renderWrappedProgress();
    const index=this.wrappedIndex,{title,value,detail,source,weightDetail,months,unit}=slides[index];
    const stage=this.el('wrapped-stage');
    this.el('wrapped-slide').dataset.edge=slides.length===1?'only':index===0?'first':index===slides.length-1?'last':'inside';
    const colors=wrappedReelPalettes[index%wrappedReelPalettes.length];
    for(const [number,color] of colors.entries())stage.style.setProperty('--reel-color-'+number,color);
    this.text('wrapped-caption',title);
    this.text('wrapped-value',value);
    this.text('wrapped-detail',[detail,weightDetail].filter(Boolean).join(' · '));
    const chart=this.el('wrapped-weight-chart');
    chart.hidden=!months?.length;
    const context=chart.getContext('2d');
    context.clearRect(0,0,chart.width,chart.height);
    if(months?.length){
      this.drawWrappedWeightChart(context,months,getComputedStyle(this.el('wrapped-slide')).color);
      const format=new Intl.NumberFormat('pt-BR',{minimumFractionDigits:1,maximumFractionDigits:1});
      chart.setAttribute('aria-label','Último peso de cada mês: '+months.map(
        ({month,weight})=>month.slice(5)+'/'+month.slice(0,4)+', '+format.format(weight)+' '+unit).join('; '));
    }
    this.syncWrappedDownloads();
    this.text('wrapped-source',source);
    this.text('wrapped-position','Slide '+(index+1)+' de '+slides.length);
    this.el('wrapped-prev').ariaDisabled=String(index===0);
    this.el('wrapped-next').ariaDisabled=String(index===slides.length-1);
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

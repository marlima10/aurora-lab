(() => {
  'use strict';
  const $ = id => document.getElementById(id);
  const apps = { mealie:'Mealie', actual:'Actual Budget', opengym:'openGym', homeassistant:'Home Assistant', cockpit:'Cockpit' };
  let session = null;
  let registrationReady = false;
  let adminOnlyApps = new Set(['cockpit']);
  function status(text, error=false) { $('status').textContent=text; $('status').classList.toggle('error',error); }
  let confirmPending = null;
  function confirmAction(message) {
    $('confirm-message').textContent=message;
    return new Promise(resolve=>{confirmPending=resolve;$('confirm-dialog').showModal();$('confirm-no').focus();});
  }
  function finishConfirmation(accepted) {
    $('confirm-dialog').close();const resolve=confirmPending;confirmPending=null;resolve?.(accepted);
  }
  $('confirm-yes').addEventListener('click',()=>finishConfirmation(true));
  $('confirm-no').addEventListener('click',()=>finishConfirmation(false));
  $('confirm-dialog').addEventListener('cancel',event=>{event.preventDefault();finishConfirmation(false);});
  function registrationStatus(message,error=false) {
    $('issue-status').textContent=message;$('issue-status').hidden=!message;$('issue-status').classList.toggle('error',error);
    status(message,error);
  }
  function syncRegistrationPermissions() {
    const target=$('issue-form').elements.username.value.trim().toLowerCase();
    for(const check of $('permissions').querySelectorAll('input[type=checkbox]')) {
      const row=check.closest('.permission'),select=row.querySelector('select'),note=row.querySelector('.permission-note');
      const reserved=adminOnlyApps.has(check.dataset.app)&&target!=='aurora';
      const available=check.dataset.available==='true';
      check.disabled=!registrationReady||!available||reserved||!$('issue-form').elements.setGrants.checked;
      if(check.disabled)check.checked=false;
      select.disabled=check.disabled||!check.checked;select.required=!select.disabled;
      note.textContent=reserved?'Reservado ao administrador principal.':!available?'Nenhuma identidade disponível.':'';
      note.hidden=!note.textContent;
    }
  }
  async function request(path, data) {
    const controller=new AbortController(),timeout=setTimeout(()=>controller.abort(),20000);
    try {
      const response=await fetch('/auth/'+path,{method:data?'POST':'GET',cache:'no-store',credentials:'same-origin',signal:controller.signal,headers:data?{'Content-Type':'application/json','X-Aurora-CSRF':session?.csrf||''}:{},body:data?JSON.stringify(data):undefined});
      let result;
      try { result=await response.json(); } catch { throw Error('Resposta inesperada do servidor (HTTP '+response.status+'). Recarregue a página.'); }
      if(!response.ok)throw Error(result.error||'Não foi possível concluir (HTTP '+response.status+').');
      return result;
    } catch(error) {
      if(error.name==='AbortError')throw Error('O servidor demorou para responder. Atualize a lista antes de repetir a operação.');
      throw error;
    } finally { clearTimeout(timeout); }
  }
  async function users() {
    $('refresh-users').disabled=true;$('users-state').textContent='Atualizando cadastros…';$('users-state').classList.remove('error');
    try {
    const data=await request('users');if(!Array.isArray(data.users))throw Error('Resposta de cadastros inválida.'); $('users').replaceChildren();
    $('user-count').textContent=String(data.users.length);
    $('users-state').textContent=data.users.length===1?'1 usuário cadastrado.':data.users.length+' usuários cadastrados.';
    for (const user of data.users) {
      const row=document.createElement('div');row.className='user';
      const name=document.createElement('span');name.textContent=user.username+(user.username==='aurora'?' · Administrador principal':'')+(user.enabled?(user.password_set?' · Ativo':' · Falta definir a senha'):' · Revogado');row.append(name);
      if (user.username!=='aurora') {
        const actions=document.createElement('div');actions.className='user-actions';
        function action(label, run, danger=false){const button=document.createElement('button');button.type='button';button.className='secondary'+(danger?' danger':'');button.textContent=label;button.addEventListener('click',async()=>{button.disabled=true;try{await run()}catch(e){status(e.message,true)}finally{button.disabled=false}});actions.append(button);}
        if(user.enabled)action('Revogar acesso',async()=>{if(!await confirmAction('Revogar as sessões de '+user.username+'?'))return;await request('revoke',{username:user.username});await users();status('Acesso revogado para novas requisições.');});
        action('Excluir usuário',async()=>{if(!await confirmAction('Excluir o cadastro de '+user.username+'? O acesso será encerrado. Os dados dos aplicativos serão preservados.'))return;await request('delete',{username:user.username});await users();status('Usuário excluído da lista e acesso encerrado.');},true);
        row.append(actions);
      }
      $('users').append(row);
    }
    } catch(error) {
      $('users-state').textContent='Não foi possível atualizar os cadastros. '+error.message+' Use Atualizar lista para tentar novamente.';
      $('users-state').classList.add('error');
    } finally { $('refresh-users').disabled=false; }
  }
  async function refresh() {
    try { session=await request('session'); }
    catch { session=null; }
    $('login').hidden=Boolean(session);$('account').hidden=!session;$('admin').hidden=!session?.admin;
    if (!session) return;
    if (session.tablet) { location.replace('/auth/familia'); return; }
    $('identity').textContent=session.username;$('applications').replaceChildren();
    if (session.familyMember) {
      const link=document.createElement('a');link.href='/auth/individual';link.textContent='Perfil individual';$('applications').append(link);
    }
    for (const app of Object.keys(session.grants)) {
      if (!apps[app]) continue;
      const link=document.createElement('a');link.href='/'+app;link.textContent=apps[app]+' ↗';$('applications').append(link);
    }
    if (session.admin) {
      $('account').before($('admin'));
      await users();
      registrationReady=false;$('issue-form').querySelector('button').disabled=true;
      const registry=await request('apps');
      adminOnlyApps=new Set(registry.adminOnly||['cockpit']);
      for (const check of $('permissions').querySelectorAll('input[type=checkbox]')) {
        const select=check.closest('.permission').querySelector('select');select.replaceChildren();
        for(const option of registry.apps[check.dataset.app]||[]){const item=document.createElement('option');item.value=option.identity;item.textContent=option.label;select.append(item);}
        check.dataset.available=String(select.options.length>0);
      }
      registrationReady=true;syncRegistrationPermissions();$('issue-form').querySelector('button').disabled=false;
    }
  }
  for (const [id,name] of Object.entries(apps)) {
    const row=document.createElement('div');row.className='permission';
    const label=document.createElement('label'),check=document.createElement('input');check.type='checkbox';check.dataset.app=id;check.disabled=true;
    const text=document.createElement('span');text.textContent=name;label.append(check,text);
    const identityLabel=document.createElement('label');identityLabel.textContent='Identidade existente no aplicativo';
    const identity=document.createElement('select');identity.disabled=true;identityLabel.append(identity);
    check.addEventListener('change',syncRegistrationPermissions);
    const note=document.createElement('small');note.className='permission-note';note.hidden=true;
    row.append(label,identityLabel,note);$('permissions').append(row);
  }
  const form = $('issue-form');
  form.elements.username.addEventListener('input', syncRegistrationPermissions);
  form.elements.setGrants.addEventListener('change', syncRegistrationPermissions);
  $('refresh-users').addEventListener('click', users);

  $('login-form').addEventListener('submit', async event => {
    event.preventDefault();
    const login = event.currentTarget, button = login.querySelector('button');
    button.disabled = true;
    try {
      await request('login', {username: login.elements.username.value, password: login.elements.password.value});
      login.reset();
      await refresh();
      status('Sessão iniciada.');
    } catch (error) { status(error.message, true); }
    finally { button.disabled = false; }
  });

  form.addEventListener('submit', async event => {
    event.preventDefault();
    const button = form.querySelector('button');
    if (button.disabled || !registrationReady) return;
    const username = form.elements.username.value.trim().toLowerCase();
    const password = form.elements.password.value;
    const payload = {username};
    if (password) payload.password = password;
    if (form.elements.setGrants.checked) {
      payload.grants = {};
      for (const check of $('permissions').querySelectorAll('input:checked:not(:disabled)')) {
        payload.grants[check.dataset.app] = check.closest('.permission').querySelector('select').value;
      }
    }
    if (!password && !payload.grants) {
      registrationStatus('Preencha a senha ou selecione a atualização de permissões.', true);
      return;
    }
    button.disabled = true;
    try {
      await request('issue', payload);
      form.reset();
      syncRegistrationPermissions();
      if (username === session.username) {
        session = null;
        await refresh();
        status('Conta atualizada. Entre novamente.');
      } else {
        await users();
        registrationStatus('Usuário salvo.');
      }
    } catch (error) { registrationStatus(error.message, true); }
    finally { button.disabled = false; }
  });

  $('logout').addEventListener('click', async () => {
    try { await request('logout', {}); session = null; await refresh(); status('Sessão encerrada.'); }
    catch (error) { status(error.message, true); }
  });
  refresh().catch(error => registrationStatus(error.message, true));
})();

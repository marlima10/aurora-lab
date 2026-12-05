const fs = require('node:fs');
const assert = require('node:assert/strict');
const path = require('node:path');
const {JSDOM} = require('jsdom');

(async () => {
  const root = path.resolve(__dirname, '../static');
  const read = name => fs.readFileSync(path.join(root, name), 'utf8');
  const dom = new JSDOM(read('index.html'), {
    url: 'https://fixture.invalid/auth/admin', runScripts: 'outside-only', pretendToBeVisual: true,
  });
  const {window: w} = dom;
  const doc = w.document, $ = selector => doc.querySelector(selector);
  const users = new Map([['aurora', {username:'aurora', enabled:true, password_set:true}]]);
  const mutations = [];
  let signed = false;
  let fail = false;
  w.fetch = async (url, options) => {
    const action = new URL(url, w.location).pathname;
    const data = options.body && JSON.parse(options.body);
    let status = 200, body = {};
    switch (action) {
      case '/auth/login': mutations.push(data); signed = true; break;
      case '/auth/session':
        status = signed ? 200 : 401;
        body = {username:'aurora', admin:true, csrf:'fixture', grants:{}};
        break;
      case '/auth/users': body = {users:[...users.values()]}; break;
      case '/auth/apps':
        body = {adminOnly:['cockpit'], apps:{cockpit:[{identity:'fixture'}], mealie:[{identity:'fixture'}]}};
        break;
      case '/auth/issue':
        if (fail) { status = 403; body = {error:'Cadastro recusado'}; break; }
        mutations.push(data);
        users.set(data.username, {username:data.username, enabled:true, password_set:true});
        break;
      case '/auth/logout': signed = false; break;
    }
    return {ok:status===200,status,json:async()=>body};
  };
  const tick = async () => { for (let i=0;i<8;i++) await new Promise(setImmediate); };
  const submit = form => form.dispatchEvent(new w.Event('submit', {bubbles:true,cancelable:true}));
  const input = element => element.dispatchEvent(new w.Event('input'));
  try {
    w.eval(read('app.js'));
    await tick();
    const login = $('#login-form');
    assert.deepEqual([...login.querySelectorAll('input')].map(field => field.name), ['username','password']);
    assert.equal($('#generated'), null);
    login.elements.username.value = 'aurora';
    login.elements.password.value = 'synthetic-admin-password';
    submit(login);
    await tick();
    assert.deepEqual(mutations.shift(), {username:'aurora',password:'synthetic-admin-password'});
    assert.equal(login.elements.password.value, '');
    assert.equal($('#user-count').textContent, '1');
    const form = $('#issue-form'), cockpit = $('input[data-app=cockpit]');
    form.elements.setGrants.click();
    form.elements.username.value = 'aurora';
    input(form.elements.username);
    assert.equal(cockpit.disabled, false);
    form.elements.username.value = 'familia';
    input(form.elements.username);
    assert.equal(cockpit.disabled, true);
    form.elements.password.value = 'synthetic-member-password';
    fail = true;
    submit(form);
    await tick();
    assert.match($('#issue-status').textContent, /Cadastro recusado/);
    assert.equal(mutations.length, 0);
    fail = false;
    form.elements.setGrants.click();
    submit(form);
    await tick();
    assert.deepEqual(mutations.shift(), {username:'familia',password:'synthetic-member-password'});
    assert.equal(form.elements.password.value,'');
    assert.equal($('#user-count').textContent,'2');
    assert.doesNotMatch($('#users').textContent,/synthetic-member-password/);
    $('#logout').click();
    await tick();
    assert.equal($('#admin').hidden,true);
    console.log('Login e administração por usuário e senha: OK');
  } finally { w.close(); }
})().catch(error => {console.error(error);process.exitCode=1;});

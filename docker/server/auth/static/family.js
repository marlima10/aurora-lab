'use strict';
const $ = id => document.getElementById(id);
const node = (tag, text) => Object.assign(document.createElement(tag), {textContent: text});
let session, agenda, showWeek = false, requestId = 0;
const individual = location.pathname === '/auth/individual';
const dateFormat = new Intl.DateTimeFormat('pt-BR', {dateStyle: 'full', timeZone: 'UTC'});

async function request(path, body) {
  const options = {cache: 'no-store'};
  if (body !== undefined) Object.assign(options, {method: 'POST',
    headers: {'Content-Type': 'application/json', 'X-Aurora-CSRF': session.csrf},
    body: JSON.stringify(body)});
  const response = await fetch('/auth/' + path, options);
  if (!response.ok) throw new Error('Não foi possível acessar os dados. Confira sua sessão e tente novamente.');
  return response.json();
}
function link(text, href) {
  $('links').append(Object.assign(node('a', text), {href}));
}
function parse(day) { return new Date(day + 'T12:00:00Z'); }
function localDay() {
  return new Intl.DateTimeFormat('sv-SE', {timeZone: 'America/Sao_Paulo',
    year:'numeric', month:'2-digit', day:'2-digit'}).format(new Date());
}
function render() {
  const result = $('agenda');
  result.replaceChildren();
  const person = $('person').value;
  const items = agenda.items.filter(row => person === '' || row.person === null || String(row.person) === person);
  const training = items.filter(row => row.source === 'training');
  const planned = training.filter(row => row.status === 'Planejado').length;
  const completed = training.filter(row => row.status === 'Realizado').length;
  const label = person === '' ? 'Somatório da família' : agenda.people.find(p => String(p.id) === person)?.name;
  $('training-total').textContent = `OpenGym · ${label} · Planejados: ${planned} · Concluídos: ${completed}`;
  if (!items.length) result.append(node('p', 'Nenhum compromisso, refeição ou treino compartilhado neste período.'));
  let day;
  const people = new Map(agenda.people.map(p => [p.id, p.name]));
  for (const row of items) {
    if (day !== row.day) result.append(node('h2', dateFormat.format(parse(day = row.day))));
    const entry = node('div', '');
    entry.className = 'entry person';
    entry.dataset.color = String(row.person === null ? 3 : row.person % 4);
    entry.append(node('strong', row.title),
      node('small', [people.get(row.person) || 'Família', row.time, row.status].filter(Boolean).join(' · ')));
    result.append(entry);
  }
}
async function loadAgenda() {
  const id = ++requestId;
  const day = parse(localDay());
  if (showWeek) day.setUTCDate(day.getUTCDate() - ((day.getUTCDay() + 6) % 7));
  const end = new Date(day);
  if (showWeek) end.setUTCDate(end.getUTCDate() + 6);
  try {
    const latest = await request('family/agenda',
      {start: day.toISOString().slice(0,10), end: end.toISOString().slice(0,10)});
    if (id !== requestId) return;
    agenda = latest;
    const selected = $('person').value;
    $('person').replaceChildren(new Option('Todos (somatório)', ''), ...agenda.people.map(p => new Option(p.name, p.id)));
    if ([...$('person').options].some(option => option.value === selected)) $('person').value = selected;
    render();
    $('status').textContent = agenda.unavailable.length ? 'Uma fonte está indisponível. O painel vai tentar novamente.' : '';
  } catch (error) {
    if (id !== requestId) return;
    $('agenda').replaceChildren();
    $('training-total').textContent = '';
    $('status').textContent = error.message;
  }
}
async function loadIndividual() {
  const [prefs, state] = await Promise.all([request('family/preferences'), request('mirror/state')]);
  for (const key of ['planned', 'completed']) $('training').elements[key].checked = prefs[key];
  $('training').addEventListener('submit', async event => {
    event.preventDefault();
    try {
      await request('family/preferences', {planned: event.target.elements.planned.checked,
        completed: event.target.elements.completed.checked});
      $('status').textContent = 'Preferências salvas.';
    } catch (error) { $('status').textContent = error.message; }
  });
  const events = state.entries.filter(item => item.kind === 'event');
  if (!events.length) $('events').append(node('p', 'Você ainda não tem compromissos na agenda.'));
  for (const entry of events) {
    const row = node('div', '');
    row.className = 'entry';
    const label = node('label', entry.title + ' · ' + dateFormat.format(parse(entry.day)) + ' ');
    const select = document.createElement('select');
    select.append(new Option('Privado', 'private'), new Option('Mostrar como ocupado', 'busy'),
      new Option('Mostrar título e horário', 'details'), new Option('Compromisso da casa', 'household'));
    select.value = prefs.events[entry.id] || 'private';
    select.addEventListener('change', async () => {
      select.disabled = true;
      try {
        await request('family/preferences', {entry: entry.id, mode: select.value});
        prefs.events[entry.id] = select.value;
        $('status').textContent = 'Compartilhamento salvo.';
      } catch (error) {
        select.value = prefs.events[entry.id] || 'private';
        $('status').textContent = error.message;
      } finally { select.disabled = false; }
    });
    label.append(select);
    row.append(label);
    $('events').append(row);
  }
}
async function start() {
  session = await request('session');
  $('title').textContent = individual ? 'Perfil individual' : 'Família';
  if (individual) {
    link('Família', '/auth/familia');
    link('Minha agenda', '/mirror/');
    if (session.grants.opengym) link('Meus treinos', '/opengym');
    if (session.grants.mealie) link('Mealie', '/mealie');
    $('individual').hidden = false;
    await loadIndividual();
  } else {
    if (!session.tablet) link('Meu perfil', '/auth/individual');
    $('family').hidden = false;
    for (const id of ['today', 'week']) $(id).addEventListener('click', () => {
      showWeek = id === 'week';
      $('today').setAttribute('aria-pressed', String(!showWeek));
      $('week').setAttribute('aria-pressed', String(showWeek));
      loadAgenda();
    });
    $('person').addEventListener('change', render);
    await loadAgenda();
    setInterval(loadAgenda, 30000);
  }
}
start().catch(error => { $('status').textContent = error.message; });

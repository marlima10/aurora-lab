import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';

const source = fs.readFileSync(process.argv[2]+'/docker/server/mirror/MMM-Aurora/MMM-Aurora.js', 'utf8');
let mirror;
let destination;
const location = {hash:'#insights', search:'', pathname:'/mirror/', replace:value=>{destination=value}};
const history = {replaceState:(_state,_title,path)=>{destination=path}};
vm.runInNewContext(source, {
  Module:{register:(_name, definition)=>{mirror=definition}},
  location, history, URLSearchParams,
});
assert.match(mirror.openGymInsightsUrl(), /^\/opengym#\/stats\?month=\d{4}-\d{2}$/);
assert.equal(mirror.openGymInsightsUrl('ano','2025'), '/opengym#/stats?wrapped=2025');
assert.match(source, /data-insights-period="mes"[^>]*>Mês atual/);
assert.match(source, /data-insights-period="ano"[^>]*>Ano/);
assert(!source.includes('id="mirror-insights"'));
assert.match(source, /data-shortcut="insights" data-app="opengym"/);
mirror.session={grants:{opengym:'fixture'}};
location.search='?periodo=ano&year=2025';
mirror.redirectLegacyInsights();
assert.equal(destination, '/opengym#/stats?wrapped=2025');
location.hash='';
location.search='?periodo=semana';
mirror.redirectLegacyInsights();
assert.match(destination, /\?month=\d{4}-\d{2}$/);
mirror.session={grants:{portal:'tablet'}};
mirror.redirectLegacyInsights();
assert.equal(destination, '/mirror/');
console.log('Insights: links nativos do openGym e acesso por perfil no Mirror.');

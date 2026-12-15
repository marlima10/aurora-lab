import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';

const source = fs.readFileSync(process.argv[2]+'/docker/server/mirror/MMM-Aurora/MMM-Aurora.js', 'utf8');
let moduleDefinition;
let now = 0;
let nextFrame = 0;
const frames = new Map();
const listeners = new Map();
const trackRequests = [];
const reportRequests = [];
const exported = [];
const downloads = [];
const slide = {dataset:{}, focus(){}, addEventListener(){}};
const deck = {hidden:true, addEventListener(){}};
const sound = {setAttribute(name, value){this[name]=value}};
const audio = {
  paused:true,
  async play(){this.paused=false},
  pause(){this.paused=true},
  removeAttribute(){this.src=''},
  load(){}
};
const nodes = {
  'wrapped-slide':slide, 'wrapped-deck':deck, 'wrapped-audio':audio, 'wrapped-sound':sound,
  'wrapped-year':{value:'2026',replaceChildren(){}},
  'wrapped-stage':{addEventListener(){},scrollIntoView(){},style:{setProperty(){}}},
  'wrapped-weight-chart':{getContext(){return {clearRect(){}}},setAttribute(){}},
  'wrapped-progress':{replaceChildren(){}}
};
const fixture = {scope:'individual',activity_count:2,duration_label:'30 min',
  period:{start:'2026-12-01',end:'2026-12-15'},
  weight:{status:'available',latest:75.5,unit:'kg',count:1,months:[{month:'2026-12',weight:75.5}]}};
const document = {
  hidden:false,
  addEventListener(name, handler){listeners.set(name, handler)},
  createElement(name){
    return name==='a'?{click(){downloads.push(this.download)}, remove(){}}:{};
  }
};
let reducedMotion = false;
vm.runInNewContext(source, {
  Module:{register(_name, definition){moduleDefinition=definition}},
  document, location:{hash:'#insights',search:''}, window:{addEventListener(){}},
  Option:class {}, AbortController, URLSearchParams, URL, clearTimeout,
  localStorage:{getItem(){return null},setItem(){}},
  setTimeout(){},
  performance:{now:()=>now},
  matchMedia:query=>({matches:query.includes('reduced-motion')&&reducedMotion}),
  getComputedStyle:()=>({color:'#fff'}),
  requestAnimationFrame(callback){frames.set(++nextFrame,callback);return nextFrame},
  cancelAnimationFrame(id){frames.delete(id)},
  async fetch(url){
    const period=new URL(url,'https://fixture.invalid').searchParams.get('periodo');
    if(url.includes('trilhas-status')){
      trackRequests.push(period);
      return {ok:true,json:async()=>({available:period!=='semana',state:'ok'})};
    }
    reportRequests.push(period);
    return {ok:true,status:200,json:async()=>fixture};
  }
});
const mirror = Object.assign(Object.create(moduleDefinition), {
  root:{querySelectorAll:()=>[],append(){}},
  el(id){return nodes[id]??=( {setAttribute(name,value){this[name]=value}} )},
  async api(){return {username:'fixture-user'}},
  renderWrappedCheck(){},
  renderWrappedProgress(){},
  async fadeWrappedAudio(){},
  drawWrappedWeightChart(){},
  async wrappedPng(card){exported.push(card);return new Blob(['fixture PNG'])},
  async wrappedZip(files){return new Blob(files.map(({png})=>png))},
  text(id,value){this.el(id).textContent=value}
});
mirror.bindInsights();
const tick = ms => {
  now+=ms;
  for(const [id, callback] of [...frames]){
    if(frames.delete(id))callback(now);
  }
};
const settle = () => new Promise(resolve=>setImmediate(resolve));

await settle();
assert.equal(mirror.wrappedPlaying,true);
assert.equal(mirror.wrappedIndex,0);
assert.equal(slide.dataset.edge,'first');
tick(2000);
mirror.el('wrapped-play').onclick();
tick(10000);
assert.equal(mirror.wrappedIndex,0);
assert.equal(mirror.wrappedElapsed,2000);
mirror.el('wrapped-play').onclick();
tick(5000);
assert.equal(mirror.wrappedIndex,1);
document.hidden=true;
listeners.get('visibilitychange')();
tick(10000);
assert.equal(mirror.wrappedIndex,1);
document.hidden=false;
listeners.get('visibilitychange')();
tick(7000);
assert.equal(mirror.wrappedIndex,2);
for(let i=2;i<mirror.wrappedSlides.length;i++)tick(7000);
assert.equal(slide.dataset.edge,'last');
assert.equal(mirror.el('wrapped-play').title,'Repetir apresentação');
mirror.el('wrapped-play').onclick();
assert.equal(mirror.wrappedIndex,0);

await settle();
assert.deepEqual(trackRequests,['ano','ano']);
sound.onclick();
await settle();
assert.equal(audio.paused,false);
assert.match(audio.src,/periodo=ano/);
sound.onclick();
assert.equal(audio.paused,true);
sound.onclick();
mirror.wrappedPeriod='mes';
reducedMotion=true;
await mirror.loadWrapped();
await settle();
assert.equal(mirror.wrappedIndex,0);
assert.equal(mirror.wrappedPlaying,false);
assert.match(audio.src,/periodo=mes/);
document.hidden=true;
listeners.get('visibilitychange')();
assert.equal(audio.paused,true);
document.hidden=false;
listeners.get('visibilitychange')();
await settle();
assert.equal(audio.paused,false);
mirror.wrappedPeriod='semana';
await mirror.loadWrapped();
await settle();
assert.equal(sound.disabled,true);
assert.equal(audio.paused,true);
assert.deepEqual(reportRequests,['ano','mes','semana']);

const weightIndex=mirror.wrappedSlides.findIndex(card=>card.weightOnly);
assert(weightIndex>=0);
mirror.wrappedIndex=weightIndex;
await mirror.el('wrapped-png').onclick();
assert.equal(downloads.length,0);
await mirror.el('wrapped-zip').onclick();
assert.equal(downloads.length,1);
assert(downloads[0].endsWith('.zip'));
assert(exported.every(card=>!card.weightOnly && !card.detail.includes('75,5')));
mirror.wrappedIndex=mirror.wrappedSlides.length-1;
await mirror.el('wrapped-png').onclick();
assert(downloads.at(-1).endsWith('.png'));
assert(!exported.at(-1).detail.includes('75,5'));
mirror.el('wrapped-include-weight').checked=true;
await mirror.el('wrapped-png').onclick();
assert.match(exported.at(-1).detail,/75,5/);
assert(mirror.buildWrappedSlides({...fixture,scope:'family'}).every(card=>!card.weightOnly&&!card.weightDetail));
console.log('Insights: reprodução, períodos, trilhas e privacidade na exportação.');

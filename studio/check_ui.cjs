const {JSDOM}=require('jsdom'),assert=require('node:assert/strict'),fs=require('node:fs');
const films=JSON.parse(fs.readFileSync('dist/films.json'));
const dom=new JSDOM(fs.readFileSync('dist/index.html','utf8'),{runScripts:'outside-only',url:'https://frontier.example.com'});
const w=dom.window, d=w.document, $=s=>d.querySelector(s), all=s=>[...d.querySelectorAll(s)];
w.fetch=()=>Promise.resolve({json:()=>Promise.resolve(films)});
w.scrollTo=()=>{};
w.HTMLDialogElement.prototype.showModal=function(){this.setAttribute('open','')};
w.HTMLDialogElement.prototype.close=function(){this.removeAttribute('open');this.dispatchEvent(new w.Event('close'))};
const v=$('video');
Object.defineProperty(v,'duration',{value:38});
v.play=async()=>{};v.pause=()=>{};v.load=()=>{v.currentTime=0};
w.eval(fs.readFileSync('dist/app.js','utf8'));
setImmediate(()=>{
assert.equal(all('.card').length,films.length);
$('#next').click();assert.match($('#art').src,/brass/);$('#prev').click();
$('#saveHero').click();$('[data-view="saved"]').click();assert.equal(all('.card').length,1);
$('.card .circle').click();assert.equal(all('.card').length,0);$('#reset').click();
$('#play').click();assert.ok($('#player').open);assert.match(v.src,/genie.mp4/);
v.currentTime=13;$('#player .close').click();
$('[data-view="history"]').click();assert.equal(all('.card').length,1);
$('.open').click();v.onloadedmetadata();assert.equal(v.currentTime,13);$('#another').click();assert.doesNotMatch(v.src,/genie.mp4/);
$('#player .close').click();$('[data-view="home"]').click();all('.tab')[2].click();assert.ok(all('.card').length>0);
$('#filter').click();all('.chip').find(b=>b.textContent.includes('世界模型')).click();assert.ok(all('.card').length>0);
$('#filter').click();$('.chip').click();assert.equal(all('.card').length,films.length);
$('#find').click();$('#query').value='Infra';$('#query').oninput();assert.ok(all('.mini').length>0);$('.mini').click();assert.match(v.src,/infra.mp4/);
$('#player .close').click();
for(const f of films){
  $('[data-id="'+f.id+'"] .open').click();
  assert.ok(new URL(v.src).pathname.endsWith(f.id+'.mp4'));assert.equal($('#source a').href,f.url);assert.equal($('#nowTitle').textContent,f.title);$('#player .close').click();
}
console.log('Passed catalogue, featured, save, history, resume, random, filter, search, media paths and citation targets in jsdom');
dom.window.close();
});

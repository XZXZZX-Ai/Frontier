'use strict';
const $ = s => document.querySelector(s);
const $$ = s => Array.from(document.querySelectorAll(s));
const paths = {
  bookmark:'<path d="M6 21V4.8C6 3.8 6.8 3 7.8 3h8.4C17.2 3 18 3.8 18 4.8V21l-6-4.1z"/>',
  search:'<circle cx="10.5" cy="10.5" r="7.25"/><path d="m16 16 5 5"/>',
  shuffle:'<path d="M3 6h2.8c4.9 0 6.2 12 12 12H21l-3-3m3 3-3 3M3 18h2.8c1.8 0 3-1.6 4.1-3.1M14 8c1.1-1.4 2.3-2 3.9-2H21l-3 3m3-3-3-3"/>',
  left:'<path d="m14.5 6-6 6 6 6"/>',right:'<path d="m9.5 6 6 6-6 6"/>',down:'<path d="m6.5 10 5.5 5.5 5.5-5.5"/>',
  play:'<path d="M5 4.4c0-1.6 1.3-2.3 2.7-1.5l13 7.6q1.95 1.5 0 3l-13 7.6C6.3 22 5 21.2 5 19.6Z" fill="currentColor" stroke="none"/>',
  close:'<path d="M6 6l12 12M18 6 6 18"/>',
  sliders:'<path d="M3 7h3m4 0h11M3 17h11m4 0h3"/><circle cx="8" cy="7" r="2.4"/><circle cx="16" cy="17" r="2.4"/>',
  sparkle:'<path fill="currentColor" stroke="none" d="M9.2 2C10.6 8.8 11.6 10 18 11.6 11.6 13 10.6 14 9.2 22 7.9 14 6.8 13 0 11.6 6.8 10 7.9 8.8 9.2 2ZM19 0c.7 3.3 1.6 4.4 5 5-3.5.8-4.3 1.4-5 5-.8-3.5-1.7-4.3-5-5 3.4-.6 4.2-1.6 5-5Z"/>'
};
const icon = name => '<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">'+paths[name]+'</svg>';
$$('[data-icon]').forEach(el=>el.innerHTML=icon(el.dataset.icon));
const el = (tag,cls='',text='') => Object.assign(document.createElement(tag),{className:cls,textContent:text});
const button = (cls,text,click) => Object.assign(el('button',cls,text),{onclick:click});
const clock = s => [Math.floor(s/60),s%60].map(n=>String(n).padStart(2,'0')).join(':');
const read = key => {try{return JSON.parse(localStorage.getItem('frontier.v1.'+key))||{}}catch{return {}}};
let volatile=false;
function store(key,data){
  try{localStorage.setItem('frontier.v1.'+key,JSON.stringify(data))}
  catch{volatile=true}
}
const saved=read('saved'), watched=read('watched');
const feature=[
  ['genie','AI 生成的世界，','能走进去吗？','Genie 4 让世界随你的动作实时生成。','如果你转身再回来，刚才那棵树还在吗？'],
  ['brass','把语言模型','装进齿轮里','一位教授睡前给 AI 留了个古怪的任务。','醒来时，一台虚拟的黄铜机器已经开始说话。'],
  ['weather','一场台风，','为什么要预测千次？','推演上千种可能的未来，','有机会为预警多争取一天时间。'],
  ['coffee','让机器人学会','自己调咖啡','第一杯流得太快，下一杯该怎么改？','看机器人如何读表、调刻度，再试一次。']
];
let view='home',cat='',tag='',index=0,playing=null,notice,films=[],library;
const video=$('video'), player=$('#player');
const hero=()=>library.get(feature[index][0]);
function lines(node,a,b){node.replaceChildren(a,el('br'),b)}
function paintBookmark(node,id){
  node.setAttribute('aria-pressed',String(!!saved[id]));
  node.title=saved[id]?'取消收藏':'收藏短片';
  node.setAttribute('aria-label',node.title);
}
function showHero(idx){
  index=(idx+feature.length)%feature.length;
  const [id,a,b,c,d]=feature[index], f=hero();
  $('#art').src='media/'+id+'.webp';
  $('.scenery').classList.toggle('alt',index>0);
  $('#eyebrow').replaceChildren(el('strong','','精选放映'),el('i'),f.tags[0],el('em','','·  '+clock(f.seconds)));
  $('#eyebrow strong').insertAdjacentHTML('afterbegin',icon('sparkle'));
  lines($('#headline'),a,b);
  lines($('#subhead'),c,d);
  paintBookmark($('#saveHero'),id);
  $('#playText').textContent=watched[id]?.time?'继续播放':'立即播放';
  $('#dots').replaceChildren(...feature.map(([key],i)=>{
    const b=button('','',()=>showHero(i));
    b.setAttribute('aria-label',library.get(key).title);
    if(i===index)b.setAttribute('aria-current','true');
    return b;
  }));
}
function save(id){
  if(saved[id]) delete saved[id];else saved[id]=Date.now();
  store('saved',saved);
  paintBookmark($('#saveHero'),hero().id);
  if(playing)paintBookmark($('#saveNow'),playing.id);
  if(view==='saved') render();
  else $$('.card').forEach(c=>paintBookmark(c.querySelector('.circle'),c.dataset.id));
  if(player.open)return;
  clearTimeout(notice);
  $('#toast').textContent=(saved[id]?'已加入我的收藏':'已取消收藏')+(volatile?'（仅本次有效）':'');
  $('#toast').classList.add('show');
  notice=setTimeout(()=>$('#toast').classList.remove('show'),1400);
}
function photo(f){
  const img=el('img',f.id==='genie'?'landscape':'');
  img.alt='';img.loading='lazy';img.src='media/'+f.id+'.webp';return img;
}
function card(f){
  const article=el('article','card'),poster=el('div','poster'),title=el('h3');
  article.dataset.id=f.id;
  poster.append(photo(f),el('span','duration',clock(f.seconds)));
  const record=watched[f.id];
  if(record){
    const progress=el('div','progress');
    progress.style.width=(record.done?100:Math.min(100,100*record.time/f.seconds))+'%';
    poster.append(progress);
  }
  const open=button('open',f.title,()=>play(f));
  title.append(open);
  const star=button('circle','',()=>save(f.id));
  star.innerHTML=icon('bookmark');paintBookmark(star,f.id);
  const meta=el('div','meta');
  meta.append(f.tags[0],el('b','','·'),view==='history'?(record.done?'已看完':'上次看到 '+clock(Math.floor(record.time))):f.kind);
  article.append(poster,title,star,meta);
  return article;
}
function render(){
  document.body.classList.toggle('inner',view!=='home');
  $$('nav button').forEach(b=>{
    if(view===b.dataset.view)b.setAttribute('aria-current','page');else b.removeAttribute('aria-current');
  });
  $('#shelfTitle').textContent={home:'探索前沿',history:'观看历史',saved:'我的收藏'}[view];
  let list=films;
  if(view==='saved')list=films.filter(f=>saved[f.id]).sort((a,b)=>saved[b.id]-saved[a.id]);
  if(view==='history')list=films.filter(f=>watched[f.id]).sort((a,b)=>watched[b.id].at-watched[a.id].at);
  const all=list.length;
  const kinds=['',...new Set(films.map(f=>f.kind))];
  $('#tabs').replaceChildren(...(view==='home'?kinds:[]).map(k=>{
    const b=button('tab',k||'全部',()=>{cat=k;render()});
    b.setAttribute('aria-pressed',String(cat===k));return b;
  }));
  list=list.filter(f=>(!cat||f.kind===cat)&&(!tag||f.tags.includes(tag)));
  $('#filterText').textContent=tag||'全部方向';
  $('#filter').classList.toggle('active',!!tag);
  $('#grid').replaceChildren(...list.map(card));
  $('#empty').hidden=$('#reset').hidden=!!list.length;
  $('#empty').textContent=all?'没有符合当前筛选条件的短片。':view==='saved'?'还没有收藏。点一下书签，就能把喜欢的短片留在这里。':'播放过的短片会出现在这里。';
}
function go(to){view=to;cat='';tag='';render();window.scrollTo(0,0)}
function topics(){
  const tags=['',...new Set(films.flatMap(f=>f.tags))];
  $('#topics').replaceChildren(...tags.map(t=>{
    const b=button('chip',t||'全部方向',()=>{
      tag=t;cat='';$('#chooser').close();render();
    });
    b.setAttribute('aria-pressed',String(t===tag));
    b.append(el('span','',films.filter(f=>!t||f.tags.includes(t)).length));return b;
  }));
  $('#chooser').showModal();
}
function matches(){
  const q=$('#query').value.trim().toLocaleLowerCase();
  const aliases={llm:'大语言模型',infra:'基础设施',agent:'智能体',ai:'',rl:'强化学习',cv:'计算机视觉',robot:'机器人'};
  const query=aliases[q]??q;
  const list=films.filter(f=>[f.title,...f.tags,f.source,f.kind,f.change,f.limit,f.id,f.project].join(' ').toLocaleLowerCase().includes(query));
  const rows=list.map(f=>{
    const b=button('mini','',()=>{$('#search').close();play(f)});
    const title=el('span','',f.title);
    title.append(el('small','',f.tags[0]+' · '+clock(f.seconds)));
    b.append(photo(f),title);return b;
  });
  $('#matches').replaceChildren(...(rows.length?rows:[el('p','','没有找到这条短片，试试作者或方向。')]));
}
function find(){
  if($('dialog[open]'))return;
  $('#query').value=''; matches(); $('#search').showModal(); $('#query').focus();
}
function register(){
  if(!playing||!video.duration||video.currentTime<.2)return;
  const done=video.ended||video.duration-video.currentTime<.65;
  watched[playing.id]={time:done?0:video.currentTime,at:Date.now(),done};
  store('watched',watched);
}
function link(url,name){
  return Object.assign(el('a','',name),{href:url,target:'_blank',rel:'noopener noreferrer'});
}
function play(f){
  register();
  playing=f;
  paintBookmark($('#saveNow'),f.id);
  $('#nowTitle').textContent=f.title;
  $('#change').textContent=f.change;
  $('#byline').textContent=[f.tags[0],f.source,f.date?.replaceAll('-','.')].filter(Boolean).join('  ·  ');
  $('#question').textContent=f.question;
  $('details').open=false;
  $('#source').replaceChildren(el('p','',f.limit),link(f.url,'查看原始出处'));
  if(f.further)$('#source').append(link(f.further,'延伸阅读'));
  if(!player.open)player.showModal();
  player.scrollTop=0;
  video.poster='media/'+f.id+'.webp';
  video.src='media/'+f.id+'.mp4?v=music1';
  video.onloadedmetadata=()=>{
    const last=watched[f.id]?.time||0;
    if(last>1&&last<video.duration-.65)video.currentTime=last;
  };
  video.play().catch(()=>{ /* Native play control remains available if autoplay is blocked. */ });
}
function surprise(){
  const current=playing||hero();
  const other=films.filter(f=>f.id!==current.id&&f.tags[0]!==current.tags[0]);
  const fresh=other.filter(f=>!watched[f.id]);
  const group=fresh.length?fresh:other.length?other:films;
  play(group[Math.floor(Math.random()*group.length)]);
}
function init(){
  showHero(0);render();
  $$('nav button').forEach(b=>b.onclick=()=>go(b.dataset.view));
  $$('.close').forEach(b=>b.onclick=()=>b.closest('dialog').close());
  $$('dialog').forEach(d=>d.addEventListener('click',e=>{
    if(e.target!==d)return;
    const r=d.getBoundingClientRect();
    if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)d.close();
  }));
  $('#saveHero').onclick=()=>save(hero().id);
  $('#saveNow').onclick=()=>save(playing.id);
  $('#play').onclick=()=>play(hero());
  $('#prev').onclick=()=>showHero(index-1);
  $('#next').onclick=()=>showHero(index+1);
  $('#filter').onclick=topics;
  $('#find').onclick=find;
  $('#query').oninput=matches;
  $('#query').onkeydown=e=>{if(e.key==='Enter'&&!e.isComposing)$('#matches button')?.click()};
  document.addEventListener('keydown',e=>{if(e.key==='/'&&!$('dialog[open]')){e.preventDefault();find()}});
  $('#reset').onclick=()=>go('home');
  $('#info').onclick=()=>$('#about').showModal();
  $('#another').onclick=$('#lucky').onclick=surprise;
  player.addEventListener('close',()=>{
    register();playing=null;video.pause();video.removeAttribute('src');video.load();
    showHero(index);render();
  });
  let last=0;
  video.addEventListener('timeupdate',()=>{if(performance.now()-last>1600){register();last=performance.now()}});
  for(const event of ['ended','pause','seeked'])video.addEventListener(event,register);
  window.addEventListener('pagehide',register);
}
fetch('films.json').then(r=>r.json()).then(items=>{
  films=items;library=new Map(items.map(f=>[f.id,f]));init();
}).catch(()=>{
  $('#feedback').hidden=false;
  $('#feedback').append('片单没有加载成功。',button('chip','重新加载',()=>location.reload()));
});

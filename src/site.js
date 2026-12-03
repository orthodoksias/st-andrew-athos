(()=>{
const root=document.documentElement;root.classList.add('js');
const btns=[...document.querySelectorAll('.langs button')];
const titles={ru:'Свято-Андреевский скит на Афоне',el:'Σκήτη Αγίου Ανδρέα, Άγιον Όρος',en:'Skete of St Andrew, Mount Athos'};
const RUB=['history','abbots','persons','present','archive','photos','relics','contacts'];
function setLang(l){
  if(!titles[l])l='ru';
  root.dataset.lang=l;root.lang=l;document.title=titles[l];
  btns.forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.set===l)));
  try{localStorage.setItem('skete-lang',l)}catch(e){}
  return l;
}
function mark(id){
  const lang=root.dataset.lang;
  const nav=document.querySelector('nav.l.'+lang);if(!nav)return;
  nav.querySelectorAll('li.on').forEach(x=>x.classList.remove('on'));
  nav.querySelectorAll('a.cur').forEach(x=>x.classList.remove('cur'));
  const a=nav.querySelector('a[href="#'+CSS.escape(id)+'"]');
  if(a){a.classList.add('cur');for(let p=a.closest('li');p;p=p.parentElement&&p.parentElement.closest('li'))p.classList.add('on')}
}
function show(id){
  const el=document.getElementById(id);if(!el)return false;
  const sec=el.closest('section.ch');if(!sec)return false;
  document.querySelectorAll('section.ch.on').forEach(s=>s.classList.remove('on'));
  sec.classList.add('on');
  mark(id);
  return el;
}
function route(first){
  let h=decodeURIComponent(location.hash.slice(1));
  const legacy=h.match(/^(ru|el|en)-([1-8])[a-z]?$/);
  if(legacy)h=legacy[1]+'-'+RUB[+legacy[2]-1];
  const m=h.match(/^(ru|el|en)-/);
  let lang=m?m[1]:null;
  if(!lang){try{lang=localStorage.getItem('skete-lang')}catch(e){}}
  lang=setLang(lang||'ru');
  let el=h&&m?show(h):false;
  if(!el){el=show(lang+'-history');h=lang+'-history'}
  if(!first||m){requestAnimationFrame(()=>el.scrollIntoView())}
}
btns.forEach(b=>b.addEventListener('click',()=>{
  const l=b.dataset.set;const h=decodeURIComponent(location.hash.slice(1));
  const id=h.replace(/^(ru|el|en)-/,l+'-');
  location.hash=(h&&document.getElementById(id))?id:l+'-history';
  if(location.hash.slice(1)===h)route();
}));
window.addEventListener('hashchange',()=>route());
route(true);
})();

const params = new URLSearchParams(location.search);
const screen = document.querySelector('#screen');
const targets = [
  ['terminal','D01','Silence the landing guns'],
  ['forge','D08','Break the forge crucible'],
  ['seed','D11','Kill the seedship’s spawning heart'],
  ['approach','D12','Kill the Crownspire Gatekeeper'],
  ['core','D13','Kill the Crown Siphon']
];
const profile = params.get('state') || 'open';
const completed = new Set(profile === 'cleared' ? targets.map(t => t[0]) : []);
const unlocked = profile !== 'locked';
if(unlocked)for(const [key] of targets){if((params.get('done')||'').split(',').includes(key)&&available(key))completed.add(key)}
let page = ['locked','portal'].includes(profile) ? 'town' : profile === 'field' ? 'ground' : 'web';
let area = Object.hasOwn(towns,params.get('area'))?params.get('area'):'Enroth', town = towns[area][0][0], notice = '';
const back = document.querySelector('#back');
const circle = (x,y,r) => '<circle cx="'+x+'" cy="'+y+'" r="'+r+'"/>';
function dial(){
  let ticks = '';
  for(let n=0;n<120;n++) ticks += '<path transform="rotate('+n*3+' 320 225)" d="M320 27v'+(n%10===0?10:n%5===0?7:3)+'"/>';
  return '<svg aria-hidden="true" class="dial" viewBox="0 0 640 450"><g fill="none" stroke="currentColor" stroke-width=".75" opacity=".64">'+circle(320,225,198)+circle(320,225,205)+ticks+'<path d="M10 225h64m492 0h64M320 3v14m0 416v14M45 43v15m-7-7h14m535 335v16m-8-8h16"/><path stroke-dasharray="3 7" d="M12 380L94 330 143 346 198 307M445 70L506 42 542 63 608 21"/>'+circle(94,330,3)+circle(143,346,2)+circle(506,42,3)+circle(542,63,3)+'</g></svg>';
}
function available(key){
  if(key==='terminal')return true;
  if(key==='forge'||key==='seed')return completed.has('terminal');
  if(key==='approach')return completed.has('forge')&&completed.has('seed');
  return completed.has('approach');
}
function move(dest){page=dest;notice='';render()}
function render(){
  const cleared = completed.has('core');
  const state = page==='town'?(unlocked?'portal':'locked'):page==='ground'?'field':cleared?'cleared':'open';
  const share = new URLSearchParams({state,area,done:[...completed].join(',')});
  if(parent!==window)parent.postMessage({travel:share.toString()},'*');
  document.querySelector('#title').textContent = {web:'Web of Worlds',town:'Town Portal',ground:'Starport Reach'}[page];
  document.querySelector('.heading small').textContent = {web:'Town Portal',town:'Water Magic',ground:'Hesper'}[page];
  back.textContent=page==='web'?'Town Portal':page==='town'?'Web of Worlds':'Open star chart';
  back.hidden=page==='town';
  back.onclick=()=>move(page==='web'?'town':'web');
  document.querySelector('#where').textContent = page==='ground'?'Ship AI · Follower':'Transit atlas';
  document.querySelector('#status').textContent=notice || (page==='web'?'1 reachable planet':page==='town'?(unlocked?'Web link available':'Web link dormant'):'Expedition progress · '+completed.size+' / 5');
  if(page==='web'){
    screen.innerHTML='<div class="flight"><div class="chart"><div class="planetArt" role="img" aria-label="Hesper, a volcanic world with a gold-lit limb"></div>'+dial()+'<span class="mapkey">Planet chart</span><span class="target">◆ Hesper</span></div><div class="detail"><div class="over">Selected destination</div><h2>Hesper</h2><div class="sub">Kreegan brood world</div><div class="rule"></div><dl><dt>Landing site</dt><dd>Starport Reach</dd><dt>Surface regions</dt><dd>4</dd><dt>Infestation</dt><dd>'+(cleared?'Brood core destroyed':'Active')+'</dd>'+(completed.size?'<dt>Objectives</dt><dd>'+completed.size+' / 5</dd>':'')+'</dl><button class="primary" id="land">'+(cleared?'Revisit Hesper':completed.size?'Resume expedition':'Travel to Hesper')+'</button></div></div>';
    document.querySelector('#land').onclick=()=>move('ground'); return;
  }
  if(page==='ground'){
    screen.innerHTML='<div class="ground"><div class="landingArt"><div class="over">Landing site</div><h2>Starport Reach</h2></div><div class="detail"><div class="over">Ship AI · Follower</div><h3>'+(cleared?'Infestation eliminated':'Expedition objectives')+'</h3><p class="stateText">'+(cleared?'Return home or keep exploring Hesper.':'Objectives record automatically. XP is awarded when a target falls.')+'</p>'+targets.map(([key,id,name])=>'<div class="objective '+(completed.has(key)?'done':available(key)?'current':'pending')+'"><span>'+id+'</span>'+name+(completed.has(key)?'<span>✓</span>':available(key)?'<button data-target="'+key+'" aria-label="Simulate objective: '+name+'">Simulate</button>':'')+'</div>').join('')+'<button class="minor" id="return">Travel home</button></div></div>';
    screen.querySelectorAll('[data-target]').forEach(b=>b.onclick=()=>{const key=b.dataset.target;if(!available(key)||completed.has(key))return;completed.add(key);notice='Objective complete · XP awarded';render()});
    document.querySelector('#return').onclick=()=>{page='town';notice='Returned home · progress saved for this preview';render()};return;
  }
  const points=towns[area];
  screen.innerHTML='<nav class="portals" aria-label="Portal pages">'+Object.keys(towns).map(a=>'<button data-area="'+a+'" class="'+(a===area?'active':'')+'">'+a+'</button>').join('')+'<button class="web" id="web" '+(unlocked?'':'disabled')+'>✧ Web of Worlds</button></nav><div class="townbody"><div class="townplot"><svg viewBox="0 0 640 450" preserveAspectRatio="none" aria-hidden="true"><defs><pattern id="grid" width="46" height="46" patternUnits="userSpaceOnUse"><path d="M46 0H0v46" fill="none" stroke="#9d987f" opacity=".18"/></pattern></defs><rect width="640" height="450" fill="url(#grid)"/><path d="M'+points.map(p=>p.slice(1).join(' ')).join(' L')+'" stroke="#a79060" fill="none" stroke-dasharray="3 5"/></svg>'+points.map(([name,x,y])=>'<button class="'+(name===town?'chosen':'')+'" data-town="'+name+'" style="left:'+Math.max(15,Math.min(84,x/6.4))+'%;top:'+Math.max(12,Math.min(90,y/4.5))+'%">'+name+'</button>').join('')+'</div><div class="detail"><div class="over">Continent</div><h2>'+area+'</h2><div class="sub">'+town+'</div><div class="rule"></div><p class="stateText">'+(unlocked?'The Web of Worlds can carry this party to Hesper.':'Finish MM6, MM7, or MM8 with this party to awaken the Web of Worlds.')+'</p></div></div>';
  screen.append(screen.querySelector('.portals'));
  screen.querySelectorAll('[data-area]').forEach(b=>b.onclick=()=>{area=b.dataset.area;town=towns[area][0][0];notice='';render()});
  screen.querySelectorAll('[data-town]').forEach(b=>b.onclick=()=>{town=b.dataset.town;render()});
  document.querySelector('#web').onclick=()=>move('web');
}
render();

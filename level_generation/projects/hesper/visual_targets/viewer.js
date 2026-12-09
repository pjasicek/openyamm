'use strict';
const proposals = JSON.parse(document.getElementById('studies').textContent);
const sections = {outdoors:'Outdoor maps', interiors:'Dungeons', monsters:'Monsters', bosses:'Bosses'};
const regions = {out1:'Starport Reach', out2:'The Scour', out3:'Brood Spires', out4:'The Crown'};
const dungeonRegions = {
  out1:['d00','d01','d02','d10','uv'], out2:['d03','d04','d08'],
  out3:['d05','d09','d11'], out4:['d06','d07','d16','d15','d12','d13']
};
const fields = {sky:'Sky',terrain:'Terrain',life:'Vegetation',props:'Props',landmark:'Landmark',build:'Studio build'};
const state = {section:'outdoors',map:'out1',lair:'d01',monsters:[0,0],bosses:[0,0]};
const galleries = ['study_a','study_b'];
const dialog=document.querySelector('dialog');
function el(tag, text, css) {
  const node=document.createElement(tag);
  if(text !== undefined) node.textContent=text;
  if(css) node.className=css;
  return node;
}
function button(text, action, active) {
  const node=el('button',text);
  node.type='button';
  if(active!==undefined) node.setAttribute('aria-pressed',String(active));
  node.addEventListener('click',action);
  return node;
}
function options(select, rows, selected) {
  for(const row of rows) {
    const opt=el('option',row.name);
    opt.value=row.id;
    opt.selected=row.id===selected;
    select.append(opt);
  }
}
function refresh(focusId) {
  const cat=state.section;
  const shared=cat==='outdoors'||cat==='interiors';
  const id=cat==='interiors'?state.lair:state.map;
  const cats=document.getElementById('sections'), choices=document.getElementById('choices');
  cats.replaceChildren();choices.replaceChildren();
  for(const [key,label] of Object.entries(sections)){
    const b=button(label,()=>{state.section=key;refresh('tab-'+key)},key===cat);
    b.id='tab-'+key;cats.append(b);
  }
  if(cat==='outdoors'){
    for(const [key,label] of Object.entries(regions)){
      const b=button(label,()=>{state.map=key;refresh('place-'+key)},id===key);
      b.id='place-'+key;choices.append(b);
    }
  }else if(cat==='interiors'){
    const label=el('label','Dungeon'), select=el('select');
    select.id='dungeon-pick';
    for(const [region,ids] of Object.entries(dungeonRegions)){
      const group=el('optgroup');group.label=regions[region];
      for(const key of ids){
        const row=proposals[0].interiors.find(r=>r.id===key);
        if(row)options(group,[{...row,name:(key==='uv'?'':key.toUpperCase()+' · ')+row.name}],id);
      }
      select.append(group);
    }
    select.value=id;
    select.onchange=()=>{state.lair=select.value;refresh(select.id)};
    label.append(select);choices.append(label);
  }
  const pair=document.getElementById('pair');pair.replaceChildren();
  const keys=[];
  for(const [i,study] of proposals.entries()){
    const rows=study[cat];
    let item=shared?rows.find(r=>r.id===id):rows[state[cat][i]];
    if(!item) item=rows[0];
    keys.push(item.id);
    const card=el('article',undefined,'plate'),head=el('div',undefined,'plate-head');
    const title=el('div',undefined,'study-title');
    title.append(el('span','Study '+(i?'B':'A'),'tag'),el('h2',study.title));
    head.append(title);card.append(head);
    let src;
    if(item.image){
      src=galleries[i]+'/'+item.image;
      const full=el('a','Full image','original');full.href=src;full.target='_blank';full.rel='noopener';
      full.setAttribute('aria-label','Open full image of '+item.name+' from '+study.title);head.append(full);
    }
    if(!shared){
      const label=el('label',cat==='bosses'?'Boss ':'Monster ','pick'),select=el('select');
      select.id='pick-'+i;options(select,rows,item.id);
      select.onchange=()=>{state[cat][i]=rows.findIndex(r=>r.id===select.value);refresh(select.id)};
      label.append(select);card.append(label);
    }
    if(src){
      const trigger=button('',()=>showImage(src,study.title+' · '+item.name));trigger.className='image-link';
      trigger.setAttribute('aria-label','Enlarge '+study.title+' concept for '+item.name);
      const img=el('img');img.src=src;img.alt=item.alt || item.look;trigger.append(img);card.append(trigger);
    }else card.append(el('div','Written art target','empty'));
    card.append(el('h3',item.name,'entry-title'),el('p',item.look,'look'));
    const details=el('details',undefined,'details');
    const summary=el('summary',cat==='outdoors'?'Environment and Studio build':'Studio build');details.append(summary);
    const dl=el('dl');
    for(const [key,term] of Object.entries(fields)){
      if(item[key]) dl.append(el('dt',term),el('dd',item[key]));
    }
    details.append(dl);card.append(details);pair.append(card);
  }
  document.querySelector('#area-note').textContent=cat==='interiors'?'17 BLV targets. The D14 wreck sits outdoors in the Scour.':
    (cat==='monsters'||cat==='bosses')?'Select a subject for each study to compare silhouettes and attacks.':'';
  document.querySelector('#area-note').hidden=!document.querySelector('#area-note').textContent;
  const hash=cat+'/'+(shared?id:keys.join('/'));
  if(focusId){
    history.replaceState(null,'','#'+hash);
    document.getElementById(focusId)?.focus({preventScroll:true});
  }
}
function showImage(src, title) {
  const img=document.getElementById('large');
  document.getElementById('caption').textContent=title;img.src=src;img.alt=title;
  document.getElementById('original-link').href=src;dialog.showModal();
}
document.getElementById('close').onclick=()=>dialog.close();
dialog.addEventListener('click',event=>{if(event.target===dialog)dialog.close()});
function readLocation(){
  const [cat,id1,id2]=location.hash.slice(1).split('/');
  if(!Object.hasOwn(sections,cat))return;
  state.section=cat;
  if(cat==='outdoors'&&Object.hasOwn(regions,id1))state.map=id1;
  if(cat==='interiors'&&Object.values(dungeonRegions).flat().includes(id1))state.lair=id1;
  if(cat==='monsters'||cat==='bosses') [id1,id2].forEach((key,i)=>{
    const n=proposals[i][cat].findIndex(row=>row.id===key);if(n>=0)state[cat][i]=n;
  });
}
function provenance(){
  const root=document.getElementById('sources');
  for(const [i,study] of proposals.entries()){
    const details=el('details',undefined,'notes');details.append(el('summary',study.title+' · research and design notes'));
    const thesis=el('p',study.thesis,'direction');details.append(thesis);
    for(const key of ['canon','inference','invention','scope','studio']){
      const value=study[key];if(typeof value==='string')details.append(el('p',value,'direction'));
    }
    const ul=el('ul');
    for(const s of study.sources){
      const li=el('li');
      if(/^https?:\/\//i.test(s.url)){const a=el('a',s.title);a.href=s.url;a.target='_blank';a.rel='noopener';li.append(a)}
      else {li.append(el('strong',s.title));const code=el('code',s.url.replace(/^(\.\.\/)+/,''));li.append(' · ',code)}
      li.append(el('span',s.note));ul.append(li);
    }
    const brief=el('a','Illustration briefs');brief.href=galleries[i]+'/prompts.md';
    details.append(ul,brief);root.append(details);
  }
}
function plateIndex() {
  const root=document.querySelector('#indices');
  for(const [i,study] of proposals.entries()){
    const files=new Map();
    function add(file,name){
      if(!file)return;
      if(!files.has(file))files.set(file,[]);
      files.get(file).push(name);
    }
    for(const section of [...Object.keys(sections),'supplementary']){
      for(const entry of study[section]||[])add(entry.image,entry.name);
    }
    for(const [group,file] of Object.entries(study.lineups||{}))add(file,sections[group]+' · lineup');
    const details=el('details',undefined,'notes');
    details.append(el('summary',study.title+' · '+files.size+' plates'));
    const grid=el('div',undefined,'plate-index');
    for(const [file,names] of files){
      const src=galleries[i]+'/'+file, caption=names.join(' / ');
      const entry=button('',()=>showImage(src,study.title+' · '+caption));
      const img=el('img');img.alt='';img.src=src;img.loading='lazy';
      entry.append(img,el('span',caption));grid.append(entry);
    }
    details.append(grid);root.append(details);
  }
}
readLocation();refresh();provenance();plateIndex();
window.addEventListener('hashchange',()=>{readLocation();refresh()});

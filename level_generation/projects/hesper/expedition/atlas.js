'use strict';
const mainSites = new Set(['d01','d08','d11','d12','d13']);
const maps = {...surface,...interiors};
const code = id => id === 'uv' ? 'UV' : id.toUpperCase();
const label = id => maps[id].name;
const url = id => id ? 'atlas.html?map=' + id : 'atlas.html';
const link = (id, text) => '<a href="' + url(id) + '">' + text + '</a>';
const goalLinks = ids => ids.map(id=>link(id,code(id)+' '+label(id))).join(' / ');
const option = id => '<option value="' + id + '">' + code(id) + ' · ' + label(id) + '</option>';
const selector = document.getElementById('selector');
selector.innerHTML = '<option value="">Planet overview</option>' + Object.keys(surface).map(id=>
  '<optgroup label="'+surface[id].name+'">'+option(id)+Object.keys(interiors).filter(k=>interiors[k].region===id).map(option).join('')+'</optgroup>').join('');
selector.onchange = () => location.href = url(selector.value);
const requested = new URLSearchParams(location.search).get('map')?.toLowerCase();
const id = Object.hasOwn(maps,requested) ? requested : '';
selector.value = id;
const block = (title, body) => '<section class="sideblock"><div class="sectiontitle">'+title+'</div><p>'+body+'</p></section>';
const mark = (x,y) => 'style="left:'+x+'%;top:'+y+'%"';
const heading = (eyebrow,name,description,back='') => '<div class="title"><div><div class="eyebrow">'+eyebrow+'</div><h1>'+name+'</h1><p class="sub">'+description+'</p></div>'+back+'</div>';
const section = (main,side) => '<div class="layout"><div>'+main+'</div><aside class="sidebar">'+side+'</aside></div>';
const review = map => block('Keep',map.keep) + block('Rebuild',map.change) + block('Remove',map.cut);
function overview(){
  const tile = (key,region) => '<a class="tile" href="'+url(key)+'" style="background-image:url(art/relief-'+key.slice(-1)+'.webp)"><span class="tag">'+region+'</span><span class="regionname">'+label(key)+'</span><small>'+surface[key].biome+'</small></a>';
  const grid = '<div class="overviewGrid">'+tile('out3','Northwest')+tile('out4','Northeast')+tile('out1','Southwest · Landing')+tile('out2','Southeast')+'</div>';
  const phases = [
    ['Land',goalLinks(['d01'])+' opens both fronts.'],
    ['Break production',goalLinks(['d08','d11'])+'. Clear both in either order.'],
    ['Breach',goalLinks(['d12'])+' opens after both facilities fall.'],
    ['Finish',goalLinks(['d13'])+'. Kill the brood core inside Deepwell.']
  ];
  return heading('Tactical atlas','Hesper','Four connected regions. Select a sector to inspect its approaches and interiors.')+
    section(grid+'<div class="routeStrip"><b>Surface crossings</b> Reach connects north to the Spires and east to the Scour. Both lead into the Crown.</div>',
    '<section class="sideblock"><div class="sectiontitle">Expedition route</div><h2>Close the breeding sites</h2>'+phases.map(([t,p])=>'<p class="flowline"><b>'+t+'</b> &nbsp;'+p+'</p>').join('')+'</section>'+
    block('Map inventory','Four surface maps, sixteen dungeons and the Undervault. D14 stays an outdoor wreck in the Scour. Two old test rooms stay outside the expedition.'))
}
function region(key){
  const map = surface[key];
  const pins = map.sites.map(([dest,x,y])=>'<a '+mark(x,y)+' class="pin '+(mainSites.has(dest)?'mainpin':'')+'" title="'+label(dest)+'" aria-label="'+label(dest)+' floor plan" href="'+url(dest)+'">'+code(dest)+'</a>').join('');
  const edges = map.links.map(([dest,x,y])=>'<a '+mark(x,y)+' class="pin edge" aria-label="Travel to '+label(dest)+'" title="'+label(dest)+'" href="'+url(dest)+'">'+(x>90?'›':x<10?'‹':y<10?'⌃':'⌄')+'</a>').join('');
  const names = map.marks.map(([x,y,n])=>'<span '+mark(x,y)+' class="maplabel">'+n+'</span>').join('');
  const chart = '<div class="panel"><div class="chart out" style="background-image:url(art/relief-'+key.slice(-1)+'.webp)"><canvas aria-hidden="true"></canvas>'+names+pins+edges+'<span class="coords">N ↑</span></div><div class="legend"><span class="gold">Mission entrance</span><span class="teal">Optional entrance</span><span class="road">Proposed path</span></div></div>';
  const index = map.sites.map(([k])=>link(k,'<b class="keyid">'+code(k)+'</b>'+label(k))).join('');
  return heading(code(key)+' / Surface',map.name,map.biome,'<a href="atlas.html">Planet overview</a>')+
    section(chart+'<div class="keylist">'+index+'</div><div class="navnotes"><span class="mini">Edges</span>'+map.links.map(([k])=>link(k,label(k))).join(' · ')+'</div>',
    block('Planet objective',map.objective)+review(map))+
    '<p class="footer">Proposed routes and entrances over relief sampled from the original Hesper height field. Positions are schematic.</p>';
}
function interior(key){
  const map = interiors[key];
  const chart = '<div class="panel"><div class="sheethead mini">Proposed floor plan</div><div class="chart"><canvas aria-label="'+map.name+' room and corridor layout"></canvas></div><div class="legend"><span class="gold">Target room</span><span class="teal">Entrance</span></div></div>';
  const rooms = map.rooms.map((r,i)=>'<span class="roomkey"><strong>'+String(i+1).padStart(2,'0')+'</strong>'+r.name+'</span>').join('');
  const next = key==='d12'?link('d13','Descend to Deepwell'):key==='d13'?link('d12','Back to Crownspire'):'';
  return heading(code(key)+' / '+(mainSites.has(key)?'Main objective':'Optional site'),map.name,map.role,link(map.region,'Up to '+label(map.region)))+
    section(chart+'<div class="keylist">'+rooms+'</div><div class="navnotes">'+next+'</div>',block('Encounter route',map.feature)+review(map));
}
document.getElementById('content').innerHTML = !id ? overview() : surface[id] ? region(id) : interior(id);
document.title = (id ? label(id) : 'Hesper') + ' · Expedition atlas';
const canvas = document.querySelector('canvas');
function paint(){
  const box=canvas.getBoundingClientRect(), ratio=Math.min(2,window.devicePixelRatio||1);
  canvas.width=Math.round(box.width*ratio); canvas.height=Math.round(box.height*ratio);
  const g=canvas.getContext('2d');g.scale(canvas.width/720,canvas.height/435);
  function line(points,color,width,dash=[]){
    g.beginPath();for(const [i,[x,y]] of points.entries())i?g.lineTo(x,y):g.moveTo(x,y);
    g.strokeStyle=color;g.lineWidth=width;g.setLineDash(dash);g.lineJoin='round';g.lineCap='round';g.stroke();g.setLineDash([]);
  }
  if(surface[id]){
    const map=surface[id];
    map.trails.forEach(p=>{
      const pts=p.split(' ').map(item=>item.split(',').map(Number)).map(([x,y])=>[x*7.2,y*4.35]);
      line(pts,'#211e1ab8',6);line(pts,'#e4bf83',2.1,[5,5]);
    });
    return;
  }
  const map = interiors[id];
  g.fillStyle='#1c2728';g.fillRect(0,0,720,435);
  for(let i=0;i<720;i+=18)line([[i,0],[i,435]],i%90?'#414e492d':'#53655d63',1);
  for(let i=0;i<435;i+=18)line([[0,i],[720,i]],i%90?'#414e492d':'#53655d63',1);
  const pos = index=>[map.rooms[index].x*7.2,map.rooms[index].y*4.35];
  for(const [a,b] of map.edges){const pts=[pos(a),pos(b)];
    line(pts,'#0e1517',19);line(pts,'#758076',14);line(pts,'#334041',10);
  }
  function roomPath(r,i,offset){
    const [x,y]=pos(i),w=r.w*3.6,h=r.h*2.175;
    let vertices=[];
    if(r.shape==='oval'||r.shape==='cave'){
      const count=r.shape==='oval'?20:9;
      for(let n=0;n<count;n++){const angle=n*Math.PI*2/count-.6,p=r.shape==='oval'?1:.81+.18*Math.sin(n*2.4+i);
        vertices.push([Math.cos(angle)*p,Math.sin(angle)*p]);}
    } else if(r.shape==='bay'){
      vertices=[[-1,-.83],[-.45,-.83],[-.45,-1],[.55,-1],[.55,-.72],[1,-.72],[1,.8],[.64,.8],[.64,1],[-1,1]];
    } else if(r.shape==='oct'){
      vertices=[[-.67,-1],[.67,-1],[1,-.63],[1,.66],[.63,1],[-.67,1],[-1,.59],[-1,-.59]];
    } else {vertices=[[-1,-1],[1,-1],[1,1],[-1,1]];}
    g.beginPath();vertices.forEach(([dx,dy],n)=>n?g.lineTo(x+dx*w,y+dy*h+offset):g.moveTo(x+dx*w,y+dy*h+offset));g.closePath();
  }
  map.rooms.forEach((r,i)=>{
    const target=i===map.target,entry=i===0;
    roomPath(r,i,6);g.fillStyle='#10191a';g.fill();roomPath(r,i,0);
    g.fillStyle=target?'#684e35':entry?'#355c54':'#394649';g.strokeStyle=target?'#e5b679':entry?'#a1d2c3':'#9eaaa2';g.lineWidth=2;g.fill();g.stroke();
    g.save();g.clip();
    for(let x=0;x<720;x+=9)line([[x,0],[x-50,435]],'#eee6c707',1);
    const [cx,cy]=pos(i), hw=r.w*3.6, hh=r.h*2.175;
    g.strokeStyle=target?'#bf97726b':'#89988a6e';g.lineWidth=1.25;
    if(r.shape==='bay'||r.shape==='hall'){
      for(const side of [-1,1]){
        const yy=cy+side*hh*.73;
        line([[cx-hw*.65,yy],[cx+hw*.65,yy]],'#a7a99150',1.1);
        for(let xx=cx-hw*.54;xx<=cx+hw*.56;xx+=11){
          line([[xx,yy-2],[xx+3,yy+2]],'#a7a99170',1);
        }
      }
    } else if(r.shape==='oct'){
      for(const side of [-1,1])for(const end of [-1,1]){
        g.strokeRect(cx+side*hw*.65-3,cy+end*hh*.52-3,6,6);
      }
    } else {
      for(const side of [-1,1]){
        g.beginPath();g.ellipse(cx+side*hw*.67,cy,hw*.13,hh*.69,side*.23,0,2*Math.PI);g.stroke();
      }
    }
    if(target){
      g.beginPath();g.ellipse(cx,cy,hw*.72,hh*.71,0,0,2*Math.PI);g.stroke();
      for(let a=0;a<8;a++){const t=a*Math.PI/4;
        line([[cx+hw*.75*Math.cos(t),cy+hh*.75*Math.sin(t)],[cx+hw*.9*Math.cos(t),cy+hh*.9*Math.sin(t)]],'#d7af735e',2);
      }
    }
    g.restore();
    const [x,y]=pos(i);
    g.textAlign='center';g.textBaseline='middle';g.fillStyle=target?'#ffe6b4':entry?'#c3f5e6':'#dfe4d8';
    g.font='13px Georgia';const showName=g.measureText(r.name).width < r.w*6.7 && hh>24;
    if(showName)g.fillText(r.name,x,y+9);
    g.font='bold 15px monospace';g.fillText(String(i+1).padStart(2,'0'),x,showName?y-7:y);
  });
  g.fillStyle='#bbc4b4';g.font='12px monospace';g.textAlign='right';g.fillText('N ↑',696,21);
}
if(canvas){new ResizeObserver(paint).observe(canvas);paint();}


const $=s=>document.querySelector(s),canvas=$('.scene canvas');
const page=Number(document.body.dataset.page);
// Where the seven sensors sit in the hero diagram; the footer reuses the layout for its fireflies.
const sensors=[[62,179],[142,92],[203,191],[275,117],[364,245],[433,161],[134,253]];
// One valley at three times of day: sunset in the hero, dusk behind the reading area, night in the footer.
const looks={
 sunset:{sky:['#fffbdf','#ffe6b4','#f7a468','#f48656'],glow:['#fff8bd','#ffca72aa','#ffbe6200'],disc:'#fff9d7',streak:'#ffefc035',layers:['#d8955e','#bb7c4b','#8e6845','#556044','#294c39','#0a2624'],mist:['#ffd48800','#ffcf87a6'],haze:['#fff0ccb0','#fff0cc00']},
 dusk:{sky:['#f6f1f8','#ddd6ee','#b3a6d6','#9a8fca'],glow:['#fdf3ffcc','#d9c8f488','#cdbcf000'],disc:'#fdf8ff',streak:'#f6eeff35',layers:['#b6a3c6','#9788b6','#756f9f','#525985','#333f68','#1a2748'],mist:['#cdc2ee00','#cbbff0a6'],haze:['#f5f0fcb0','#f5f0fc00']},
 night:{sky:['#05141b','#0a2a2d','#11403d','#17504a'],glow:['#f6efc866','#bfdcc822','#bfdcc800'],disc:'#f4eed0',streak:'#bfe0d510',layers:['#1e5650','#194a45','#143d3a','#0f302e','#0a2523','#061a19'],mist:['#3a857800','#3a857848'],haze:['#06181cc0','#06181c00'],stars:120,moon:.72}
};
function landscape(target,w,h,scale,look,compact){
 const small=w<=740,ground=look.layers[5];
 target.width=w*scale;target.height=h*scale;let g=target.getContext('2d');g.scale(scale,scale);
 let seed=2412+page*217;function r(){seed=(1664525*seed+1013904223)>>>0;return seed/4294967296}
 let H=small?(compact?Math.min(w*.72,434):w*.85):h,top=h-H;
 function fill(color){g.fillStyle=color;g.fill()}
 function dot(x,y,a,b,color){g.beginPath();g.ellipse(x,y,a,b,0,0,Math.PI*2);fill(color)}
 function branch(x,y,l,angle,deep,color){let u=x+Math.sin(angle)*l,v=y-Math.cos(angle)*l;g.beginPath();g.moveTo(x,y);g.lineTo(u,v);g.lineWidth=Math.max(.55,l*.083);g.strokeStyle=color;g.stroke();
 if(deep>0){for(let d of [-1,1])branch(u,v,l*(.48+.27*r()),angle*.8+d*(.25+r()*.64),deep-1,color)}else{
 for(let k=0;k<10;k++)dot(u+(r()-.5)*l*2,v+(r()-.6)*l,l*(.2+.53*r()),l*(.13+.26*r()),color)}}
 let sky=g.createLinearGradient(0,0,w*.48,h);[0,.49,.85,1].forEach((stop,i)=>sky.addColorStop(stop,look.sky[i]));g.fillStyle=sky;g.fillRect(0,0,w,h);
 if(look.stars){
  // Stars use their own seed so the hills stay identical at every time of day.
  let spark=977+page*31;const twinkle=()=>{spark=(1664525*spark+1013904223)>>>0;return spark/4294967296};
  for(let i=0;i<look.stars;i++){const x=w*twinkle(),y=h*.8*twinkle()**1.4,size=.45+twinkle()*.85;dot(x,y,size,size,'rgba(255,246,214,'+(.2+.65*twinkle()).toFixed(2)+')')}
 }
 let X=w*(small?.73:([.766,.79,.735,.81,.765,.74,.82][page])),Y=top+H*(small?.34:(compact?.445:.395)),R=H*(small?.135:.145)*(look.moon||1);
 // The moon rides clear of the ridges, and on a phone it moves to the corner so it never sits behind footer text.
 if(look.moon){if(small){X=w*.85;Y=Math.max(R+18,h*.2)}else Y=top+H*.3}
 const orb=()=>{let light=g.createRadialGradient(X,Y,0,X,Y,R*2.6);[0,.5,1].forEach((stop,i)=>light.addColorStop(stop,look.glow[i]));g.fillStyle=light;g.fillRect(0,0,w,h);dot(X,Y,R,R,look.disc)};
 // On a phone the haze covers the whole sky above the hills, so the moon is drawn after it.
 const late=look.moon&&small;if(!late)orb();
 for(let i=0;i<67;i++){let x=w*(small?r():.47+.65*r()),y=top+H*(.21+r()*.3);dot(x,y,r()*w*.11,.5+r()*H*.003,look.streak)}
 function ridge(i,x){let t=x/w,bend=small?0:Math.max(0,Math.min(1,(.71-t)*2.2));return top+H*([.5,.57,.67,.76,.865,.97][i]+.053*Math.sin(t*9+i*3.5+page*.37)+.029*Math.sin(t*19+2*i+page*.61)+.011*Math.sin(t*48+4*i)+(.31-i*.042)*bend-.13*Math.max(0,t-.81)*4)}
 look.layers.forEach((color,i)=>{
 let unit=H*(.004+i*.0028);g.beginPath();g.moveTo(0,h);
 for(let x=0;x<=w+3;x+=2)g.lineTo(x,ridge(i,x));g.lineTo(w,h);g.closePath();fill(color);
 for(let x=0;x<w+unit;x+=unit*.54){let y=ridge(i,x),r0=unit*(r()*.87+.6);dot(x,y,r0,r0*(r()*.7+.7),color);for(let j=0;j<7;j++)dot(x+r0*(r()-.5)*1.6,y-r0*r(),r0*.38,r0*.4,color)}
 if(i>1){for(let x=0;x<w;x+=unit*(2+6*r())){let len=unit*(1.2+2.8*r());branch(x,ridge(i,x)+1,len,(r()-.5)*.36,3,color)}}
 if(i<5){let mist=g.createLinearGradient(0,top+H*(.44+i*.085),0,top+H*(.76+i*.085));mist.addColorStop(0,look.mist[0]);mist.addColorStop(1,look.mist[1]);g.fillStyle=mist;g.fillRect(0,top+H*(.44+i*.085),w,H*.55)}
 });
 for(let i=0;i<7;i++)branch(w*(.95+r()*.12),h+8,H*(.12+r()*.14),-.08-r()*.23,4,ground);
 let fade=g.createLinearGradient(0,h-H*.12,0,h);fade.addColorStop(0,ground+'00');fade.addColorStop(1,ground);g.fillStyle=fade;g.fillRect(0,h-H*.12,w,H*.12);
 let haze=small?g.createLinearGradient(0,top-H*.16,0,top+H*.23):g.createRadialGradient(w*.18,h*.57,0,w*.18,h*.57,w*.47);haze.addColorStop(0,look.haze[0]);haze.addColorStop(1,look.haze[1]);g.fillStyle=haze;g.fillRect(0,0,w,h);
 if(late)orb();
 g.resetTransform();
 g.fillStyle=g.createPattern(grain,'repeat');
 g.fillRect(0,0,target.width,target.height);
 return {top,H,X,Y,R};
}
// Reuse a small grain tile instead of reading the entire landscape back from the GPU.
function grainTile(){
 const tile=document.createElement('canvas');
 tile.width=tile.height=128;
 const context=tile.getContext('2d'),pixels=context.createImageData(128,128);
 for(let i=0;i<pixels.data.length;i+=4){
   const value=Math.random()<.5?0:255;
   pixels.data.fill(value,i,i+3);
   pixels.data[i+3]=Math.random()*11;
 }
 context.putImageData(pixels,0,0);
 return tile;
}
const grain=grainTile();
const backdrop=$('.valley'),footer=$('footer');
// Moving parts of the hero sit above the painted canvas: two drifting mist layers and a small flock.
const mist=document.createElement('div');
mist.className='mist';
mist.setAttribute('aria-hidden','true');
mist.innerHTML='<i></i><i></i>';
const birds=document.createElementNS('http://www.w3.org/2000/svg','svg');
birds.setAttribute('class','birds');
birds.setAttribute('aria-hidden','true');
canvas.after(mist,birds);
function flock(w,h,{H,X,Y,R}){
 // Same six birds the canvas used to paint, now free to glide. They start beside the sun.
 let seed=4099+page*53;const r=()=>{seed=(1664525*seed+1013904223)>>>0;return seed/4294967296};
 let art='<g class="flock" fill="none" stroke="#3e4539" stroke-width="1.4" stroke-linecap="round">';
 for(let i=0;i<6;i++){
  const x=X-R*(1.25+i*.23),y=Y-R*(.65+Math.sin(i)*.22+i*.055),n=H*.014*(.6+r());
  const at=(dx,dy)=>(x+dx*n).toFixed(1)+' '+(y+dy*n).toFixed(1);
  art+='<path class="bird" style="animation-duration:'+(1.05+r()*.6).toFixed(2)+'s;animation-delay:-'+(r()*1.5).toFixed(2)+'s" d="M'+at(-1,-.5)+'Q'+at(-.3,-.56)+' '+at(0,0)+'Q'+at(.2,-.7)+' '+at(1,-.7)+'"/>';
 }
 birds.setAttribute('viewBox','0 0 '+w+' '+h);
 birds.innerHTML=art+'</g>';
 // Glide path: in from the right edge, past the sun, fading into the haze before the headline.
 const lift=H*.05;
 birds.style.setProperty('--from-x',(w*.32).toFixed(1)+'px');
 birds.style.setProperty('--to-x',(-w*.28).toFixed(1)+'px');
 birds.style.setProperty('--from-y',(lift*.32/.28).toFixed(1)+'px');
 birds.style.setProperty('--to-y',(-lift).toFixed(1)+'px');
}
// Dusk copy of the backdrop; CSS cross-fades it in as the page scrolls.
const dusk=backdrop.cloneNode();
dusk.classList.add('dusk');
backdrop.after(dusk);
// Night scene and fireflies live in the footer and replace its static network drawing.
let night,flies;
if(footer){
 night=document.createElement('canvas');
 night.className='nightfall';
 night.setAttribute('aria-hidden','true');
 flies=document.createElementNS('http://www.w3.org/2000/svg','svg');
 flies.setAttribute('class','fireflies');
 flies.setAttribute('aria-hidden','true');
 footer.prepend(night,flies);
 footer.classList.add('night');
}
function fireflies(w,h){
 const small=w<=740,x0=w*(small?.72:.52),x1=w*(small?.93:.95),y0=h*(small?.34:.48),y1=h*(small?.92:.8),halo=small?13:19;
 const spots=sensors.map(([x,y])=>[x0+(x-62)/371*(x1-x0),y0+(y-92)/161*(y1-y0)].map(v=>v.toFixed(1)));
 const lead=spots[3];
 let art='<defs><radialGradient id="firefly-glow"><stop offset="0" stop-color="#fff6c4"/><stop offset=".28" stop-color="#ffdc7a" stop-opacity=".5"/><stop offset="1" stop-color="#ffd25a" stop-opacity="0"/></radialGradient></defs>';
 art+='<g stroke="#ffe7a1" stroke-opacity=".3" stroke-dasharray="3 7" fill="none">';
 spots.forEach((spot,i)=>{if(i!==3)art+='<path d="M'+spot.join(' ')+'L'+lead.join(' ')+'"/>'});
 art+='</g>';
 spots.forEach((spot,i)=>{
  const size=i===3?1.45:1;
  art+='<g class="fly" style="animation-delay:-'+(i*1.37%5).toFixed(2)+'s;animation-duration:'+(3.4+i*.45).toFixed(2)+'s" transform="translate('+spot.join(' ')+')"><circle r="'+(halo*size).toFixed(1)+'" fill="url(#firefly-glow)"/><circle r="'+(2.6*size).toFixed(1)+'" fill="#fffbe0"/></g>';
 });
 flies.setAttribute('viewBox','0 0 '+w+' '+h);
 flies.innerHTML=art;
}
let lastSize='',resizeTimer,laterTimer;
function paint(){
 const w=canvas.clientWidth,h=canvas.clientHeight,scale=Math.min(2,devicePixelRatio),compact=page!==0;
 const land=landscape(canvas,w,h,scale,looks.sunset,compact);
 mist.style.setProperty('--land-top',land.top.toFixed(1)+'px');
 mist.style.setProperty('--land-h',land.H.toFixed(1)+'px');
 flock(w,h,land);
 backdrop.width=canvas.width;backdrop.height=canvas.height;
 backdrop.getContext('2d').drawImage(canvas,0,0);
 // The hero paints first; dusk and night follow once the page is on screen.
 clearTimeout(laterTimer);
 laterTimer=setTimeout(()=>{
  landscape(dusk,w,h,scale,looks.dusk,compact);
  if(night){
   const width=footer.clientWidth,height=footer.clientHeight;
   landscape(night,width,height,scale,looks.night,true);
   fireflies(width,height);
  }
 },60);
}
function fit(){
 const size=[canvas.clientWidth,canvas.clientHeight,devicePixelRatio,footer&&footer.clientWidth,footer&&footer.clientHeight].join('x');
 if(size!==lastSize){lastSize=size;paint()}
}
function schedulePaint(){
 clearTimeout(resizeTimer);
 resizeTimer=setTimeout(fit,150);
}
fit();
if(window.ResizeObserver){
 const watcher=new ResizeObserver(schedulePaint);
 watcher.observe(canvas);
 if(footer)watcher.observe(footer);
}
window.addEventListener('resize',schedulePaint);
// Scroll position drives the sunset-to-dusk cross-fade (0 at the top, 1 from 55% of the way down).
let duskQueued=false;
function nightfall(){
 duskQueued=false;
 const range=document.documentElement.scrollHeight-window.innerHeight;
 const progress=range>0?Math.min(1,Math.max(0,window.scrollY/range)/.55):0;
 document.documentElement.style.setProperty('--dusk',progress.toFixed(3));
}
function queueNightfall(){
 if(!duskQueued){duskQueued=true;requestAnimationFrame(nightfall)}
}
window.addEventListener('scroll',queueNightfall,{passive:true});
window.addEventListener('resize',queueNightfall);
nightfall();
// Pause control for the ambient motion: birds, mist, fireflies and the demo's packets.
// The choice is remembered, so pausing on one page keeps the other pages still too.
let paused=false;
try{paused=localStorage.getItem('canopy-motion')==='paused'}catch{}
const motion=document.createElement('button');
motion.type='button';
motion.className='motion';
function showMotion(){
 document.documentElement.classList.toggle('still',paused);
 motion.innerHTML='<svg viewBox="0 0 12 12" aria-hidden="true"><path d="'+(paused?'M3 1l8 5-8 5z':'M2 1h3v10H2zM7 1h3v10H7z')+'"/></svg><span>'+(paused?'Play motion':'Pause motion')+'</span>';
}
motion.addEventListener('click',()=>{
 paused=!paused;
 try{localStorage.setItem('canopy-motion',paused?'paused':'playing')}catch{}
 showMotion();
});
showMotion();
canvas.parentElement.append(motion);

if ($('.next')){
 // Illustration only: seven sensors, one leader per round. Leading costs far more than reporting.
 const points=sensors;
 const initial=[68,82,78,96,76,88,73],leadCost=19,memberCost=3;
 const label=i=>String.fromCharCode(65+i);
 const diagram=$('#forest'),button=$('.next'),lab=$('.lab');
 const calm=window.matchMedia('(prefers-reduced-motion: reduce)');
 const anchor=initial.indexOf(Math.max(...initial));
 const leaderOf=(mode,energy)=>mode==='fixed'?anchor:energy.indexOf(Math.max(...energy));
 const canRun=(mode,energy)=>{const lead=leaderOf(mode,energy);return energy.every((v,i)=>v>=(i===lead?leadCost:memberCost))};
 const spend=(mode,energy)=>{const lead=leaderOf(mode,energy);return energy.map((v,i)=>v-(i===lead?leadCost:memberCost))};
 const lifetime=mode=>{let energy=initial.slice(),rounds=0;while(canRun(mode,energy)){energy=spend(mode,energy);rounds++}return rounds};
 const life={rotate:lifetime('rotate'),fixed:lifetime('fixed')},slots=Math.max(life.rotate,life.fixed);
 const fresh=()=>({energy:initial.slice(),round:1,over:false,previous:null});
 const runs={rotate:fresh(),fixed:fresh()};
 let mode='rotate',frame;
 // Packets travel from each sensor to the leader, then one parcel goes up to the base station.
 function transmit(){
  cancelAnimationFrame(frame);
  const uplink=diagram.querySelector('.uplink');
  if(!uplink||calm.matches||paused)return;
  const routes=[...diagram.querySelectorAll('.route')],packets=[...diagram.querySelectorAll('.packet')],parcel=diagram.querySelector('.parcel');
  const place=(dot,path,t)=>{
   if(t<=0||t>=1){dot.setAttribute('opacity',0);return}
   const at=path.getPointAtLength(path.getTotalLength()*t);
   dot.setAttribute('cx',at.x);dot.setAttribute('cy',at.y);dot.setAttribute('opacity',1);
  };
  const start=performance.now();
  const step=now=>{
   // Pausing mid-flight clears the packets instead of leaving them hanging on the links.
   if(paused){[...packets,parcel].forEach(dot=>dot.setAttribute('opacity',0));return}
   const elapsed=now-start;
   routes.forEach((path,i)=>place(packets[i],path,(elapsed-i*70)/650));
   place(parcel,uplink,(elapsed-900)/750);
   if(elapsed<1700)frame=requestAnimationFrame(step);
  };
  frame=requestAnimationFrame(step);
 }
 function draw(){
  const {energy,round,over,previous}=runs[mode],lead=over?-1:leaderOf(mode,energy);
  let art='<defs><clipPath id="pill-shape"><rect x="-46" y="-21" width="92" height="42" rx="21"/></clipPath></defs>';
  if(!over){
   const [x,y]=points[lead];
   art+='<g stroke="#ffecac" stroke-width="2.5" fill="none">';
   points.forEach(([a,b],i)=>{
    if(i!==lead)art+='<path class="route" d="M'+a+' '+b+'L'+x+' '+y+'" stroke-dasharray="5 5"/>';
   });
   art+='<path class="uplink" d="M'+x+' '+y+' Q'+((x+510)/2)+' 2 510 103" stroke-width="3"/></g>';
   art+='<g fill="#fffbe6">'+'<circle class="packet" r="4.5" opacity="0"/>'.repeat(points.length-1)+'<circle class="parcel" r="6.5" opacity="0"/></g>';
   art+='<circle class="ping" cx="510" cy="103" r="16" fill="none" stroke="#fff4c3" stroke-width="2.5" opacity="0"/>';
  }
  art+='<rect x="500" y="93" width="20" height="20" transform="rotate(45 510 103)" fill="#ffe091" stroke="#0a2624" stroke-width="3"/>';
  art+='<rect x="421" y="8" width="178" height="40" rx="8" fill="#0a2624" stroke="#ffefc7" stroke-width="2"/><text x="510" y="35" text-anchor="middle" font-family="Menlo,monospace" font-size="21" fill="#fff3cc">Base station</text>';
  points.forEach(([a,b],i)=>{
   const active=i===lead,low=energy[i]<leadCost;
   art+='<g transform="translate('+a+' '+b+')">';
   if(active)art+='<rect x="-51" y="-26" width="102" height="52" rx="26" fill="none" stroke="#fff4c3" stroke-width="2"/>';
   art+='<rect x="-46" y="-21" width="92" height="42" rx="21" fill="'+(active?'#ffe49f':'#0a2624')+'"/>';
   // Battery gauge: the pill fills in proportion to the remaining charge.
   art+='<rect clip-path="url(#pill-shape)" x="-46" y="-21" width="'+(.92*energy[i]).toFixed(1)+'" height="42" fill="'+(active?'#e3a04a':low?'#f48656':'#ffe49f')+'" opacity="'+(active?.5:.26)+'"/>';
   art+='<rect x="-46" y="-21" width="92" height="42" rx="21" fill="none" stroke="'+(active?'#0a2624':low?'#f48656':'#ffe7a1')+'" stroke-width="2"/>';
   art+='<text y="8" text-anchor="middle" font-size="23" font-family="Menlo,monospace" fill="'+(active?'#092c27':'#ffefc7')+'">'+label(i)+' '+energy[i]+'%</text></g>';
  });
  diagram.innerHTML=art;
  diagram.setAttribute('aria-label','Battery levels: '+energy.map((v,i)=>label(i)+' '+v+'%').join(', ')+'. '+(over?'The network has stopped.':'Sensor '+label(lead)+' relays the readings to the base station.'));
  const rounds=n=>n+(n===1?' round':' rounds');
  $('#round').textContent=(mode==='fixed'?'Fixed leader':'Rotating leaders')+' · '+(over?'Stopped after '+rounds(round):'Round '+round);
  $('#leader').textContent=over
    ? (mode==='fixed'?'Sensor '+label(anchor)+' is out · '+energy[anchor]+'%':'No sensor can lead')
    : 'Sensor '+label(lead)+' leads · '+energy[lead]+'%';
  let text;
  if(over)text=mode==='fixed'
    ? label(anchor)+' cannot send again. The network stops after '+rounds(round)+'; rotation lasts '+life.rotate+'.'
    : 'No sensor can afford to lead now. Rotation lasted '+rounds(round)+'; one fixed leader, '+life.fixed+'.';
  else if(mode==='fixed')text=round===1
    ? 'Sensor '+label(anchor)+' sends every round’s readings to the base station. Nobody takes over.'
    : label(anchor)+' leads again and is down to '+energy[anchor]+'%. The others have barely used their batteries.';
  else text=round===1||previous===null
    ? 'The sensor with the most charge sends the group’s readings to the base station.'
    : 'Sending the readings used extra power. '+label(previous)+' drops to '+energy[previous]+'%, so '+label(lead)+' takes over.';
  $('#explain').textContent=text;
  button.textContent=over?'Reset ↺':'Next round →';
  if(lab){
   lab.querySelectorAll('.life-row').forEach(row=>{
    const run=runs[row.dataset.mode];
    row.classList.toggle('current',row.dataset.mode===mode);
    row.classList.toggle('over',run.over);
    row.querySelector('.ticks').innerHTML=Array.from({length:slots},(_,k)=>'<i'+(k<run.round?' class="on"':'')+'></i>').join('');
    row.querySelector('.count').textContent=run.over?'stopped after '+run.round:'round '+run.round;
   });
   lab.querySelectorAll('.modes button').forEach(option=>option.setAttribute('aria-pressed',String(option.dataset.mode===mode)));
  }
  transmit();
 }
 button.hidden=false;
 button.addEventListener('click',()=>{
  const run=runs[mode];
  if(run.over){
   runs[mode]=fresh();
  }else{
   run.previous=leaderOf(mode,run.energy);
   run.energy=spend(mode,run.energy);
   if(canRun(mode,run.energy))run.round++;
   else run.over=true;
  }
  draw();
 });
 if(lab){
  lab.hidden=false;
  lab.querySelectorAll('.modes button').forEach(option=>option.addEventListener('click',()=>{
   if(option.dataset.mode===mode)return;
   mode=option.dataset.mode;
   draw();
  }));
 }
 draw();
}
document.querySelectorAll('details pre').forEach(pre=>{
 const button=document.createElement('button');
 button.type='button';button.className='copy';button.textContent='Copy BibTeX';
 pre.before(button);
 button.addEventListener('click',async()=>{
   try{await navigator.clipboard.writeText(pre.textContent);button.textContent='Copied'}
   catch{const selection=window.getSelection();selection.selectAllChildren(pre);button.textContent='Selected for copying'}
   setTimeout(()=>button.textContent='Copy BibTeX',2200)
 })
})
// A link to one paper (publications.html#key) opens that paper's summary.
function openPaper(){
 let target=null;
 try{target=location.hash.length>1?document.getElementById(decodeURIComponent(location.hash.slice(1))):null}catch{}
 if(target&&target.matches('.item')){const summary=target.querySelector('details');if(summary)summary.open=true}
}
openPaper();addEventListener('hashchange',openPaper);

const field = $('#space'), area = $('#sculpture'), cursor = $('#cursor');
let view, pattern=0, paused=reduce, elapsed=.38, lastFrame=0;
let pointer=null, drag=null, releasePoint=null;
const stars=Array.from({length:220},()=>[Math.random(),Math.random(),Math.random()]);
const grid={cols:138,rows:84,sx:.057,sy:.075,depth:new Float32Array(138*84)};
function resizeField() {
  const {ctx,w,h}=sizeCanvas(field);
  const mobile=innerWidth<=650;
  const cx=w*(mobile ? .5 : .733);
  const cy=mobile ? area.offsetTop+area.offsetHeight*.5 : h*.467;
  const scale=mobile ? Math.min(w/7.6,area.offsetHeight/6.1) : Math.min(w/13.8,h/7.12);
  view={ctx,w,h,cx,cy,scale,mobile};
  draw();
}
function draw() {
  const {ctx,w,h,cx,cy,scale,mobile}=view;
  ctx.clearRect(0,0,w,h);
  ctx.fillStyle='#fff';
  for (const [a,b,m] of stars) {
    ctx.globalAlpha=clamp((mobile? b-.42 : a-.28)*4,0,1)*Math.sin(Math.PI*b)*(.08+.46*m);
    ctx.fillRect(w*a,h*b,.5+m,.5+m);
  }
  const pull=pointer || releasePoint;
  const lines=renderWeave(grid,elapsed,pattern,pull);
  const dx=grid.sx*scale,dy=grid.sy*scale;
  ctx.font=(dx*1.61)+'px Plex,monospace';
  ctx.textAlign='center';ctx.textBaseline='middle';
  for(const [row,line] of lines.entries()) {
    const y=cy+(row-grid.rows/2)*dy;
    for(let col=0;col<line.length;col++) {
      if (line[col]===' ') continue;
      const x=cx+(col-grid.cols/2)*dx;
      const depth=grid.depth[row*grid.cols+col];
      ctx.globalAlpha=clamp(.78+depth*.135,.42,1);
      ctx.fillText(line[col],x,y);
    }
  }
  ctx.globalAlpha=1;
}
function changeShape(step) {
  pattern=(pattern+step+patterns.length)%patterns.length;
  $('#scene').textContent=patterns[pattern];draw();
}
function updatePause() {
  $('.brand').classList.toggle('paused',paused);
  const label=paused?'Play flow':'Pause flow';
  $('#pause').title=label;$('#pause').setAttribute('aria-label',label);
  $('#pause path').setAttribute('d',paused?'M4 2 13 8 4 14Z':'M5 3v10M11 3v10');
}
function togglePause() {paused=!paused;updatePause()}
updatePause();$('#pause').onclick=togglePause;
$('#prev').onclick=()=>changeShape(-1);$('#next').onclick=()=>changeShape(1);
function point(event) {
  const box=field.getBoundingClientRect();
  const x=event.clientX-box.left, y=event.clientY-box.top;
  pointer={x:(x-view.cx)/view.scale,y:(y-view.cy)/view.scale,strength:drag ? .88 : .36};
  releasePoint=null;
  if (event.pointerType==='mouse') {
    cursor.classList.add('on');
    cursor.style.transform='translate('+event.clientX+'px,'+event.clientY+'px)';
  }
  if (!drag) return;
  if(Math.hypot(x-drag.x,y-drag.y)>4)drag.moved=true;
  if (!drag.moved) return;
  elapsed=drag.time+(x-drag.x)*.009;
  const progress=clamp((pointer.x+3.45)/6.9,0,1);
  selection=Math.round(progress*(days.length-1));
  $('#readout').textContent=dateLabel(days[selection]).toUpperCase();
  const count=days[selection][1];
  $('#world').textContent=count+' contribution'+(count===1?'':'s');
  drawChart();
}
function leave() {
  releasePoint=pointer;pointer=null;
  cursor.classList.remove('on');
}
area.onpointerenter=area.onpointermove=point;
area.onpointerdown=e=>{
  if(e.button!==0 || !e.isPrimary)return;
  const box=field.getBoundingClientRect();
  drag={x:e.clientX-box.left,y:e.clientY-box.top,time:elapsed,moved:false};
  point(e);area.setPointerCapture(e.pointerId);
  cursor.classList.add('down');cursor.firstElementChild.textContent='↔';
};
function release(e) {
  if (!drag) return;
  if (!drag.moved && e.type==='pointerup') changeShape(1);
  drag=null;selection=-1;drawChart();
  $('#readout').textContent='WORLD LINE';$('#world').textContent='1.048596';
  cursor.classList.remove('down');cursor.firstElementChild.textContent='Drag';
  if(e.pointerType==='mouse' && area.matches(':hover')) point(e);
  else leave();
}
area.onpointerup=area.onpointercancel=area.onlostpointercapture=release;
area.onpointerleave=()=>{if(!drag)leave()};
area.onkeydown=e=>{
  if(e.key==='ArrowLeft')changeShape(-1);
  else if(e.key==='ArrowRight'||e.key==='Enter')changeShape(1);
  else if(e.key===' ')togglePause();else return;
  e.preventDefault();
};
function tick(now) {
  if(now-lastFrame>=(drag?14:30)) {
    const dt=Math.min(.06,(now-lastFrame)/1000);lastFrame=now;
    if(!document.hidden && scrollY<field.offsetHeight+120) {
      if(!paused && !drag) elapsed+=dt*.66;
      if(!paused || pointer || releasePoint) {
        if(releasePoint) {
          releasePoint.strength*=.79;
          if(releasePoint.strength<.005) releasePoint=null;
        }
        draw();
      }
    }
  }
  requestAnimationFrame(tick);
}
new ResizeObserver(resizeField).observe(field);
resizeField();requestAnimationFrame(tick);

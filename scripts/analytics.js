const graph=$('#chart');
let days,run,peak,total,selection=-1,fixed=-1,preview=-1,animation=0;
const labels=['Contributions','Active days','Longest streak','Daily high'];
const metrics=labels.map((label,index)=>{
  const button=document.createElement('button');button.className='metric';
  button.innerHTML='<span class="label">'+label+'</span><strong><span class="digits" aria-hidden="true"></span>'+(index===2?'<small>days</small>':'')+'</strong>';
  button.onpointerenter=e=>{if(e.pointerType==='mouse'){preview=index;drawChart()}};
  button.onpointerleave=()=>{preview=-1;drawChart()};
  button.onclick=()=>{
    selection=-1;fixed=fixed===index?-1:index;
    metrics.forEach((el,i)=>el.setAttribute('aria-pressed',fixed===i));
    if(fixed!==-1)$('#activity').scrollIntoView({block:'nearest'});
    drawChart();
  };
  $('#stats').append(button);return button;
});
function roll(button,value,label){
  button.setAttribute('aria-label',label+' '+value);const box=button.querySelector('.digits');box.replaceChildren();
  for(const [i,d] of [...String(value)].entries()){
    const strip=document.createElement('span');strip.className='digit';
    const steps=reduce?0:5+i*2;
    for(let n=steps;n>=0;n--){
      const digit=document.createElement('span');digit.textContent=(Number(d)-n+100)%10;strip.append(digit);
    }
    box.append(strip);
    if(!reduce)strip.animate([{transform:'translateY(0)'},{transform:'translateY(-'+steps*100+'%)'}],{duration:720+130*i,easing:'cubic-bezier(.2,.7,.18,1)',fill:'forwards'});
  }
}
function setPeriod(weeks){
  days=calendar.slice(-weeks*7);selection=-1;run=[];fixed=preview=-1;
  let streak=0;const values=days.map(row=>row[1]);peak=Math.max(...values);total=values.reduce((a,b)=>a+b,0);
  values.forEach((count,i)=>{streak=count?streak+1:0;if(streak>run.length)run=days.slice(i-streak+1,i+1)});
  const figures=[total,values.filter(v=>v>0).length,run.length,peak];
  metrics.forEach((button,i)=>{button.setAttribute('aria-pressed',false);roll(button,figures[i],labels[i])});
  document.querySelectorAll('[data-weeks]').forEach(b=>b.setAttribute('aria-pressed',Number(b.dataset.weeks)===weeks));
  graph.setAttribute('aria-valuemax',days.length);
  $('#start').textContent=dateLabel(days[0]);$('#end').textContent=dateLabel(days.at(-1));
  showWeekdays();
  cancelAnimationFrame(animation);
  if(reduce)return drawChart();
  const start=performance.now();
  function frame(now){const p=clamp((now-start)/950,0,1);drawChart(1-(1-p)**3);if(p<1)animation=requestAnimationFrame(frame)}
  animation=requestAnimationFrame(frame);
}
let chartView;
function drawChart(progress=1){
  if(!chartView||!days)return;
  const {ctx,w,h}=chartView;
  const mode=preview===-1?fixed:preview;
  if(mode>=0||selection>=0)progress=1;
  const step=(w-16)/(days.length-1),base=h-22;
  const x=i=>8+i*step,y=i=>base-days[i][1]/Math.max(peak,1)*(h-70);
  ctx.clearRect(0,0,w,h);ctx.lineWidth=1;ctx.strokeStyle='#343434';ctx.setLineDash([2,5]);
  for(const py of [48,(48+base)/2,base]){ctx.beginPath();ctx.moveTo(8,py);ctx.lineTo(w-8,py);ctx.stroke()}
  ctx.setLineDash([]);
  if(mode===2&&run.length){ctx.fillStyle='#ffffff18';ctx.fillRect(x(days.indexOf(run[0]))-step/2,35,run.length*step,base-27)}
  ctx.save();ctx.beginPath();ctx.rect(0,0,progress*w,h);ctx.clip();
  ctx.beginPath();days.forEach((row,i)=>ctx.lineTo(x(i),y(i)));
  ctx.lineWidth=1.65;ctx.strokeStyle='#f6f6f6';ctx.lineJoin='round';ctx.stroke();
  if(mode===0){ctx.lineTo(w-8,base);ctx.lineTo(8,base);ctx.fillStyle='#ffffff20';ctx.fill()}
  days.forEach(([_,n],i)=>{
    if(i===days.length-1||i===0||(n&&mode===1)||(n===peak&&mode===3)){
      ctx.beginPath();ctx.arc(x(i),y(i),mode===3&&n===peak?5:2.8,0,tau);ctx.fillStyle='#fff';ctx.fill();
    }
  });ctx.restore();
  const highlight=selection>=0?selection:mode===3?days.findIndex(d=>d[1]===peak):-1;
  let info='';
  if(highlight>=0){
    const cx=x(highlight),cy=y(highlight),day=days[highlight];
    ctx.beginPath();ctx.strokeStyle='#888';ctx.lineWidth=1;ctx.moveTo(cx,34);ctx.lineTo(cx,base+7);ctx.stroke();
    ctx.beginPath();ctx.arc(cx,cy,5,0,tau);ctx.strokeStyle='white';ctx.fillStyle='#080808';ctx.lineWidth=2;ctx.fill();ctx.stroke();
    info=dateLabel(day)+' · '+day[1];
    ctx.font='12px Plex,monospace';ctx.textAlign='center';ctx.fillStyle='#fff';ctx.fillText(info,clamp(cx,53,w-53),24);
  }else if(mode===2&&run.length)info=dateLabel(run[0])+' – '+dateLabel(run.at(-1));
  else if(mode===1)info=days.filter(d=>d[1]).length+' / '+days.length+' days';
  else info=total+' contributions';
  const current=highlight>=0?highlight:days.length-1;
  graph.setAttribute('aria-valuenow',current+1);graph.setAttribute('aria-valuetext',dateLabel(days[current])+', '+days[current][1]+' contributions');
  $('#info').textContent=highlight>=0?days[highlight][1]+' contribution'+(days[highlight][1]===1?'':'s'):info;
}
function inspect(e){const box=graph.getBoundingClientRect();selection=clamp(Math.round((e.clientX-box.left-8)/(box.width-16)*(days.length-1)),0,days.length-1);drawChart()}
graph.onpointermove=inspect;graph.onpointerdown=inspect;
graph.onpointerleave=e=>{if(e.pointerType!=='touch'){selection=-1;drawChart()}};
graph.onkeydown=e=>{
  if(e.key==='Escape')selection=-1;
  else if(e.key==='ArrowLeft'||e.key==='ArrowRight')selection=clamp((selection<0?days.length-1:selection)+(e.key==='ArrowRight'?1:-1),0,days.length-1);
  else return;
  e.preventDefault();drawChart();
};
graph.onblur=()=>{selection=-1;drawChart()};
new ResizeObserver(()=>{chartView=sizeCanvas(graph);drawChart()}).observe(graph);
document.querySelectorAll('[data-weeks]').forEach(b=>b.onclick=()=>setPeriod(Number(b.dataset.weeks)));
function showWeekdays(){
  const names=['Mon','Tue','Wed','Thu','Fri','Sat','Sun'];
  const counts=names.map(()=>0);
  for(const [date,value] of days) counts[(new Date(date).getUTCDay()+6)%7]+=value;
  const max=Math.max(...counts,1);
  const bars=$('#distribution'), caption=$('#weekdayInfo');
  bars.replaceChildren();
  const reset=()=>{caption.textContent='Contributions by weekday'};
  reset();
  counts.forEach((value,i)=>{
    const button=document.createElement('button');
    button.innerHTML='<b>'+value+'</b><i style="height:'+value*68/max+'%"></i>'+names[i];
    button.setAttribute('aria-label',names[i]+', '+value+' contributions');
    button.onfocus=button.onpointerenter=button.onclick=()=>{
      caption.textContent=names[i]+' · '+value+' / '+total+' contributions';
    };
    button.onblur=button.onpointerleave=reset;
    bars.append(button);
  });
}
setPeriod(12);
const observer=new IntersectionObserver(entries=>entries.forEach(entry=>{
  if(!entry.isIntersecting)return;
  entry.target.classList.add('seen');observer.unobserve(entry.target);
}),{threshold:.05});observer.observe($('.detail'));
if(!reduce&&matchMedia('(hover:hover)').matches){
  document.querySelectorAll('nav a,.controls button,.toplink').forEach(link=>{
    link.onpointermove=e=>{const r=link.getBoundingClientRect();link.style.translate=(e.clientX-r.x-r.width/2)*.18+'px '+(e.clientY-r.y-r.height/2)*.24+'px'};
    link.onpointerleave=()=>link.style.translate='';
  });
}

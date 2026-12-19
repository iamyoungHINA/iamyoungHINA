const {renderWeave} = require('./weave.js');
const grid = {cols:104,rows:66,sx:.076,sy:.1,depth:new Float32Array(104*66)};
const count = 112;
const frames=[];
for(let frame=0;frame<count;frame++) {
  const lines=renderWeave(grid,.38+frame*Math.PI*2/count,0,null);
  let body='';
  for (const [row,line] of lines.entries()) {
    const start=line.search(/\S/);
    if(start===-1)continue;
    body+='<tspan x="'+(start-52)*5+'" y="'+(row-33)*6.5+'">'+line.trim()+'</tspan>';
  }
  frames.push('<text class="frame" style="animation-delay:'+frame*85+'ms">'+body+'</text>');
}
const css = '<style>.frame{opacity:0;white-space:pre}.frame:first-of-type{opacity:1}'+
  '@media(prefers-reduced-motion:no-preference){.frame{animation:swim '+count*85+'ms steps(1) infinite}.frame:first-of-type{opacity:0}}'+
  '@keyframes swim{0%{opacity:1}'+100/count+'%,100%{opacity:0}}</style>';
process.stdout.write(css+'<g font-size="8.3333" xml:space="preserve">'+frames.join('\n')+'</g>');

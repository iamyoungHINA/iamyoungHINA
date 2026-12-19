// Sample a single body from its trailing tip to its head.
const patterns = ['infinity', 'knot', 'orbit'];
function centerline(t, pattern) {
  const sin = Math.sin, cos = Math.cos;
  if (pattern === 1) {
    return [sin(t) + 1.82*sin(2*t), .83*(cos(t)-1.82*cos(2*t)), -1.4*sin(3*t)];
  }
  if (pattern === 2) {
    return [2.52*cos(t), 1.56*sin(t)-.6*cos(t), .7*sin(2*t)];
  }
  // A level figure eight. Separate the two central passes in depth.
  return [3*cos(t), 1.26*sin(2*t), 1.35*sin(t)];
}

function renderWeave(grid, time, pattern, pull) {
  const {cols, rows, depth, sx, sy} = grid;
  depth.fill(-10000);
  const samples = 440;
  for (let j = 0; j <= samples; j++) {
    const u = j/samples;
    const t = time - 2*Math.PI*.952*(1-u);
    const [x,y,z] = centerline(t, pattern);
    const [bx,by] = centerline(t+.004, pattern);
    const phase = 4*(t-time);
    const normal = .073*Math.sin(phase)/Math.hypot(bx-x, by-y);
    let ox = x - (by-y)*normal;
    let oy = y + (bx-x)*normal;
    const front = z + .14*Math.cos(phase);
    if (pull) {
      const dx = pull.x - ox, dy = pull.y - oy;
      const force = pull.strength*Math.exp(-(dx*dx+dy*dy)/2.6);
      ox += dx*force;
      oy += dy*force;
    }
    const taper = .07 + .93*Math.sin(Math.min(1,u/.42)*Math.PI/2);
    const head = Math.exp(-(((1-u)*28)**2));
    const radius = (.30 + .018*Math.cos(phase) + .072*head)*taper;
    const gx = cols/2+ox/sx, gy = rows/2+oy/sy;
    const bottom = Math.min(rows-2,Math.floor(gy+radius/sy));
    for (let row=Math.max(1,Math.ceil(gy-radius/sy)); row<=bottom; row++) {
      const chord = radius*radius - ((row-gy)*sy)**2;
      const half = Math.sqrt(Math.max(0,chord))/sx;
      const right = Math.min(cols-2,Math.floor(gx+half));
      for (let col=Math.max(1,Math.ceil(gx-half)); col<=right; col++) {
        const i=row*cols+col;
        const surface = front + Math.sqrt(Math.max(0,chord-((col-gx)*sx)**2));
        if (surface > depth[i]) depth[i]=surface;
      }
    }
  }
  const palette=' .:;-+iox%8#@';
  const lines=[];
  for(let row=0;row<rows;row++) {
    let line='';
    for(let col=0;col<cols;col++) {
      const i=row*cols+col, z=depth[i];
      if (z < -999) {line+=' ';continue;}
      const nx=Math.max(-3,Math.min(3,(depth[i-1]-depth[i+1])/(2*sx)));
      const ny=Math.max(-3,Math.min(3,(depth[i-cols]-depth[i+cols])/(2*sy)));
      const n=1/Math.hypot(nx,ny,1);
      const level=Math.max(.09,Math.min(1,.35+.56*(-.42*nx-.76*ny+.59)*n+.2*(1-n)**3+z*.081));
      line+=palette[Math.round(level*(palette.length-1))];
    }
    lines.push(line);
  }
  return lines;
}
if(typeof module !== 'undefined') module.exports={renderWeave};

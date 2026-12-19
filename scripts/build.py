"""Build the animated README and interactive site from the same public calendar."""
import base64
import json
import random
import re
import subprocess
import sys
from html import escape
from pathlib import Path
from urllib.request import Request, urlopen
from xml.etree import ElementTree
from calendar_data import Calendar, ACCOUNT

here = Path(__file__).resolve().parent
calendar = Calendar()
if len(sys.argv)>1:
    source = Path(sys.argv[1]).read_text(encoding='utf8')
else:
    request = Request(f'https://github.com/users/{ACCOUNT}/contributions',
                      headers={'Accept-Language':'en-US','User-Agent':'Worldline-Profile'})
    with urlopen(request, timeout=30) as response:
        source = response.read().decode('utf8')
calendar.feed(source)
calendar.close()
records = calendar.recent_days()
weekday = [0]*7
for day,count in records:
    weekday[day.weekday()] += count
days = [(day.isoformat(),count) for day,count in records]


def read(filename):
    return (here/filename).read_text(encoding='utf8')


loop = 'M46 14C46 26 35 26 24 14S2 2 2 14S13 26 24 14S46 2 46 14Z'
mark = f'<path class="trace" d="{loop}" pathLength="100" stroke-dasharray="93 7" stroke-width="1.9"/>'
html = read('template.html').replace('DATA_STAMP',json.dumps(days)).replace('INFINITY_MARK',mark)
html = html.replace('SCULPTURE_CODE',read('weave.js')+'\n'+read('swim.js'))
html = html.replace('ANALYTICS_CODE',read('analytics.js'))
licenses = read('serif-OFL.txt')+'\n'+read('mono-OFL.txt')
html = html.replace('</head>','<!--\n'+licenses+'\n-->\n</head>')
sculpture = subprocess.check_output(['node',str(here/'frames.js')],encoding='utf8')
fonts=[]
for face,name,style in [('serif','Instrument','normal'),('italic','Instrument','italic'),('mono','Plex','normal')]:
    encoded=base64.b64encode((here/(face+'-v2.woff2')).read_bytes()).decode()
    html=html.replace(face.upper()+"_FONT",encoded)
    fonts.append(f'@font-face{{font-family:{name};font-style:{style};src:url(data:font/woff2;base64,{encoded})}}')

values=[v for _,v in days]
streak=longest=0
for v in values:
    streak=streak+1 if v else 0
    longest=max(streak,longest)
metrics=[('Contributions',sum(values)),('Active days',sum(v>0 for v in values)),('Longest streak',longest),('Daily high',max(values))]

def render(mobile):
    w,h=(470,1240) if mobile else (1080,858)
    sy=595 if mobile else 438
    cy=880 if mobile else 614
    s=[f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" fill="#f5f5f3" font-family="Plex,monospace" font-size="16">
<title>Xiang Li · GitHub · {sum(values)} contributions</title>
<metadata>{escape(licenses)}</metadata>
<style>
{''.join(fonts)}
@media(prefers-reduced-motion:no-preference){{

.blink{{animation:flash 1.25s steps(1) infinite}}
.trace{{animation:follow 9.52s linear infinite}}
.pop{{animation:rise .75s ease-out backwards}}
.graph{{animation:enter 2s ease-in-out backwards}}
}}

@keyframes flash{{50%{{opacity:0}}}}
@keyframes follow{{to{{stroke-dashoffset:-100}}}}
@keyframes rise{{from{{opacity:0;transform:translateY(16px)}}}}
@keyframes enter{{from{{stroke-dasharray:0 1}}to{{stroke-dasharray:1 1}}}}
</style>
<rect width="100%" height="100%" rx="13" fill="#080808"/>
<g transform="translate(29 18) scale(.875)" fill="none" stroke="white" stroke-linecap="round" stroke-width="1.45">{mark}</g>
<text x="84" y="36">iamyoungHINA</text>
<text x="{w-30}" y="36" text-anchor="end" fill="#ccc" font-size="14">1.048596</text>
<path d="M30 60H{w-30}M30 {sy}H{w-30}M30 {cy-16}H{w-30}" stroke="#393939"/>
<g transform="translate(32 {103 if mobile else 153})"><g class="pop">
<text y="0" fill="#ccc">› whoami</text><rect class="blink" x="83" y="-12" width="8" height="15"/>
<text x="-3" y="{102 if mobile else 157}" font-family="Instrument,serif" font-size="{104 if mobile else 156}" letter-spacing="-4">Xiang <tspan font-style="italic">Li</tspan></text>
</g></g>''']
    rng=random.Random(596)
    for i in range(135):
        x=rng.uniform(28 if mobile else 500,w-28); y=rng.uniform(240 if mobile else 80,sy-16)
        s.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{rng.uniform(.35,1):.1f}" opacity="{rng.uniform(.17,.61):.2f}"/>')
    s.append(f'<g transform="translate({235 if mobile else 790} {405 if mobile else 249}) scale({.83 if mobile else .98})">{sculpture}</g>')
    for i,(label,number) in enumerate(metrics):
        x=30+(i%2)*216 if mobile else 30+i*266
        y=sy+36+(i//2*127 if mobile else 0)
        s.append(f'<g transform="translate({x} {y})"><g class="pop" style="animation-delay:{i*80+230}ms"><text fill="#bbb" font-size="15">{label}</text><text y="{80 if mobile else 90}" font-size="{75 if mobile else 86}" font-family="Instrument,serif">{number}</text></g></g>')
    cw=410 if mobile else 647
    s.append(f'<g transform="translate(30 {cy})"><text y="42" font-size="39" font-family="Instrument,serif">Activity</text><text x="{cw}" y="40" text-anchor="end" fill="#bbb" font-size="14">12 weeks</text>')
    for y in [77,127,177]:s.append(f'<path d="M0 {y}h{cw}" stroke="#444" stroke-dasharray="2 5"/>')
    points=' '.join(f'{cw*i/(len(values)-1):.1f},{177-v*100/max(max(values),1):.1f}' for i,v in enumerate(values))
    s.append(f'<polyline class="graph" fill="none" points="{points}" stroke="white" stroke-linejoin="round" stroke-width="2" pathLength="1"/><text y="210" font-size="14" fill="#bbb">{days[0][0]}</text><text x="{cw}" y="210" font-size="14" text-anchor="end" fill="#bbb">{days[-1][0]}</text></g>')
    tx,ty=(30,1110) if mobile else (738,cy)
    width=410 if mobile else 310
    baseline=83 if mobile else 177
    s.append(f'<g transform="translate({tx} {ty})">')
    if not mobile:
        s.append('<text y="42" font-family="Instrument,serif" font-size="39">Weekdays</text>')
    for i,label in enumerate(['Mon','Tue','Wed','Thu','Fri','Sat','Sun']):
        x=(i+.5)*width/7
        height=max(1,weekday[i]*(65 if mobile else 92)/max(1,max(weekday)))
        s.append(f'<rect x="{x-11:.1f}" y="{baseline-height:.1f}" width="22" height="{height:.1f}" fill="#ddd"/>')
        s.append(f'<text x="{x:.1f}" y="{baseline-height-8:.1f}" text-anchor="middle" font-size="14">{weekday[i]}</text>')
        s.append(f'<text x="{x:.1f}" y="{baseline+26}" text-anchor="middle" fill="#bbb" font-size="14">{label}</text>')
    s.append('</g></svg>')
    result='\n'.join(s)
    ElementTree.fromstring(result)
    return result


assets = here.parent/'assets'
site = here.parent/'docs'
assets.mkdir(exist_ok=True)
site.mkdir(exist_ok=True)
desktop = render(False)
phone = render(True)
def still_image(svg):
    svg = re.sub(r'@media\(prefers-reduced-motion:no-preference\).*?</style>', '</style>', svg, flags=re.S)
    svg = re.sub(r'<text class="frame" style="animation-delay:[1-9]\d*ms">.*?</text>', '', svg)
    ElementTree.fromstring(svg)
    return svg


for name, svg in [('profile', desktop), ('phone', phone)]:
    (assets/f'{name}-still.svg').write_text(still_image(svg),encoding='utf8')
for path,content in [(assets/'profile.svg',desktop),(assets/'phone.svg',phone),(site/'index.html',html)]:
    path.write_text(content,encoding='utf8')
print(days[0][0],days[-1][0],metrics,weekday)

"""Draw the command deck. Run with Python 3.10+ from any directory."""
from math import cos, sin, pi, tau
from pathlib import Path
from random import Random
from xml.etree import ElementTree

OUT = Path(__file__).resolve().parents[1] / 'assets'
ICE = '#64f5ff'
PURPLE = '#ba96ff'
WHITE = '#f1faff'
MUTED = '#b3cce6'


def linear(name, colors, axis=''):
    stops = ''.join(f'<stop offset="{i/(len(colors)-1):.2f}" stop-color="{c}"/>' for i, c in enumerate(colors))
    return f'<linearGradient id="{name}" {axis}>{stops}</linearGradient>'


def halo(name, color, opacity=1):
    return f'<radialGradient id="{name}"><stop stop-color="{color}" stop-opacity="{opacity}"/><stop offset="1" stop-color="{color}" stop-opacity="0"/></radialGradient>'


def ellipse(x, y, w, h, color):
    return f'<ellipse cx="{x}" cy="{y}" rx="{w}" ry="{h}" fill="url(#{color})"/>'


def path(d, color, width=1, attr=''):
    return f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}" {attr}/>'


def txt(x, y, s, size, color=WHITE, spacing=0, anchor='start', font='monospace', weight=400):
    return (f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" font-weight="{weight}"'
            f' letter-spacing="{spacing}" text-anchor="{anchor}" fill="{color}">{s}</text>')


def save(name, title, w, h, body, defs='', css=''):
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img">
<title>{title}</title>
<defs>
{linear('base',['#030a17','#071326','#100c28'],'x2="1" y2=".54"')}
{linear('beam',[ICE,'#538aff','#af64ff'])}
{halo('uv','#6725ff',.65)}{halo('blue','#007df7',.65)}{halo('cyan','#10f6ff',.85)}{halo('hot','#fff')}
<clipPath id="cut"><rect width="{w}" height="{h}" rx="18"/></clipPath>
{defs}
</defs>
<style>
@keyframes turn{{to{{transform:rotate(360deg)}}}}
@keyframes pulse{{to{{opacity:.28}}}}
@keyframes flow{{to{{stroke-dashoffset:-480}}}}
.turn{{animation:turn 32s linear infinite}}
.reverse{{animation:turn 21s linear infinite reverse}}
.pulse{{animation:pulse 2.1s ease-in-out alternate infinite}}
.flow{{animation:flow 12s linear infinite}}
{css.strip()}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
</style>
<g clip-path="url(#cut)">
<rect width="{w}" height="{h}" fill="url(#base)"/>
{body}
</g>
<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="17" fill="none" stroke="#314565" stroke-width="2"/>
</svg>"""
    ElementTree.fromstring(svg)
    (OUT / (name + '.svg')).write_text(svg+'\n', encoding='utf8')


def mark():
    # A six-axis snow crystal with an open hexagonal center.
    arm = 'M0 -7V-26M-7 -21L0 -15 7 -21M-6 -4L0 -7 6 -4'
    return ''.join(path(arm, ICE, 2.6, f'transform="rotate({i*60})"') for i in range(6))


# Original slanted lettering on a 60-unit grid.
GLYPHS = {
    'X': 'M0 0H17L32 20 47 0H64L41 30 64 60H46L32 40 17 60H0L23 30Z',
    'W': 'M0 0H14L20 42 32 11H44L55 42 62 0H76L66 60H48L38 32 28 60H10Z',
    'N': 'M0 60V0H15L48 39V0H62V60H47L14 21V60Z',
    'S': 'M60 0V13H17L14 16V22L17 24H51L61 34V50L51 60H0V47H44L47 44V39L44 36H10L0 26V10L10 0Z',
    'O': 'M12 0H52L64 12V48L52 60H12L0 48V12ZM18 13L14 17V43L18 47H46L50 43V17L46 13Z',
    'Y': 'M0 0H18L33 23 49 0H66L40 36V60H26V36Z',
}


def wordmark():
    result = '<g transform="skewX(-10)" fill-rule="evenodd">'
    for i, (letter, x) in enumerate(zip('XWNSNOWY', [0, 69, 152, 223, 293, 363, 433, 512])):
        result += f'<path transform="translate({x})" fill="url(#{("silver" if i < 3 else "frost")})" d="{GLYPHS[letter]}"/>'
    return result + '</g>'


def circuit():
    result = ''
    for a in range(0, 360, 30):
        result += path('M0 -181V-201L12 -213H37L46 -222V-253', '#4889b9', 1, f'transform="rotate({a})" opacity=".37"')
    return result


def core():
    out = ellipse(0, 0, 316, 262, 'blue') + ellipse(60, 31, 240, 215, 'uv')
    out += circuit()
    for r, c, w, dash, anim in [(201,'#39618b',1,'2 8',''),(187,'#628bb9',1,'136 17 2 5',''),
                                 (181,ICE,4,'54 15 3 44 2 87 90 21','turn'),
                                 (169,'#b396ff',7,'2 6','reverse'),(156,'#6194ce',1,'78 20',''),
                                 (146,'#7fd1ff',1,'2 8','turn')]:
        out += f'<circle r="{r}" fill="none" stroke="{c}" stroke-width="{w}" stroke-dasharray="{dash}" class="{anim}" opacity=".72"/>'
    # Three overlapping wavefronts. Phase shifts make each ribbon twist around the core.
    out += '<g class="turn">'
    for i in range(27):
        phase = i*tau/27
        pts = []
        for j in range(81):
            a = j*tau/80
            radius = 99 + 24*sin(a*3 + phase) + 18*cos(2*a-phase) + 8*sin(a*5)
            pts.append(f'{radius*cos(a):.1f},{radius*sin(a):.1f}')
        out += path('M'+' '.join(pts)+'Z', 'url(#plasma)', 1.4 if i%4 else 2, 'opacity=".81"')
    out += '</g>'
    out += '<g class="reverse">'
    for i in range(3):
        out += f'<g transform="rotate({i*60+18})"><ellipse rx="138" ry="51" fill="none" stroke="#79efff" opacity=".7"/><circle cx="138" r="3" fill="white"/>{ellipse(138,0,15,15,"cyan")}</g>'
    out += '</g>'
    out += ellipse(0,0,90,90,'cyan') + ellipse(0,0,46,46,'hot')
    out += f'<g class="pulse">{ellipse(0,0,265,4,"cyan")}{ellipse(0,0,7,125,"hot")}</g>'
    out += '<circle r="14" fill="#edffff"/>'
    out += path('M-57 0H57M0 -57V57','#efffff',1.3)
    out += '<g transform="rotate(-22)"><ellipse rx="267" ry="59" fill="none" stroke="url(#beam)" stroke-width="1.3"/>'
    out += '<ellipse rx="270" ry="62" fill="none" stroke="#c9ffff" class="flow" stroke-dasharray="70 410" stroke-width="3"/>'
    out += ellipse(-241,26,27,27,'cyan')+'<circle cx="-241" cy="26" r="4" fill="white"/></g>'
    return out


def radar():
    out = '<g stroke="#41c4ec" fill="none" opacity=".7">'
    out += ''.join(f'<circle r="{r}"/>' for r in (14,28,42))
    out += '<path d="M-48 0H48M0 -48V48"/></g><g class="sweep">'
    out += '<path d="M0 0L0 -42A42 42 0 0 1 42 0Z" fill="url(#sweep)"/><path d="M0 0H42" stroke="#70fcff" stroke-width="2"/></g>'
    for x,y in [(8,9),(-24,-15),(10,-31)]:
        out += f'<circle cx="{x}" cy="{y}" fill="{ICE}" r="3" class="pulse"/>'
    return out


def sky(w, h):
    rng = Random(2050)
    result = ''
    for i in range(3):
        chain = ''.join(f'M{rng.randrange(w)} {rng.randrange(h)}h.1' for j in range(120))
        result += path(chain, '#c6edff', i+.7, f'stroke-linecap="round" opacity="{.26+.12*i}"')
    for i in range(22):
        x,y = rng.randrange(w),rng.randrange(h)
        result += f'<g class="dust" style="animation-delay:-{i*.41:.1f}s">'+ellipse(x,y,9,9,'blue')+f'<circle cx="{x}" cy="{y}" r="1.8" fill="{ICE}"/></g>'
    return result


def hero(mobile=False):
    w,h = (700,850) if mobile else (1200,478)
    cx,cy = (350,527) if mobile else (924,230)
    defs = linear('silver',['#ffffff','#e8f7ff','#a8cde4'],'x2="0" y2="1"')
    defs += linear('frost',['#e2ffff','#77f7ff','#27b5ff'],'x2=".15" y2="1"')
    defs += linear('plasma',['#faffff','#42fbff','#288fff','#a15aff','#f1aeff'],'x2="1" y2=".3"')
    defs += '<linearGradient id="sweep"><stop stop-color="#0ff" stop-opacity="0"/><stop offset="1" stop-color="#0ff" stop-opacity=".6"/></linearGradient>'
    defs += '<clipPath id="typing"><rect class="typing" x="0" y="-28" width="520" height="40"/></clipPath>'
    defs += '<pattern id="mesh" width="46" height="46" patternUnits="userSpaceOnUse"><path d="M0 46V0H46" stroke="#429ee4" fill="none" opacity=".16"/></pattern>'
    defs += '<linearGradient id="rim" x2="0" y2="1"><stop stop-color="#2576db"/><stop offset=".08" stop-color="#132a57"/><stop offset=".34" stop-color="#090e21"/><stop offset="1" stop-color="#020710"/></linearGradient>'
    css = """
    @keyframes sweep{to{transform:rotate(360deg)}}
    @keyframes dust{0%{opacity:0}48%{opacity:1}100%{opacity:0;transform:translate(31px,-52px)}}
    @keyframes scan{0%,8%{opacity:0;transform:translateY(-189px)}25%,60%{opacity:.52}75%,100%{opacity:0;transform:translateY(185px)}}
    @keyframes type{0%,5%{width:0}35%,94%{width:520px}100%{width:0}}
    @keyframes start{0%{opacity:.1}100%{opacity:1}}
    .typing{animation:type 11s steps(34) infinite}
    .dust{animation:dust 7s linear infinite}
    .sweep{animation:sweep 5s linear infinite}
    .scan{animation:scan 6s linear infinite}
    .boot{animation:start .7s ease-out backwards}
    """
    body = ellipse(cx-62,cy,510,340,'blue') + ellipse(cx+196,cy+126,385,250,'uv')
    body += f'<rect width="{w}" height="{h}" fill="url(#mesh)"/>'+sky(w,h)
    # Limb of the planet below the projection.
    body += f'<g transform="translate({cx} {h-(111 if mobile else 59)})">'+ellipse(0,0,555,72,'blue')+ellipse(50,0,365,26,'cyan')
    body += '<path d="M-950 223Q0 -223 950 223V300H-950Z" fill="url(#rim)" stroke="url(#plasma)" stroke-width="4"/>'
    body += ellipse(0,0,235,8,'hot')+'</g>'
    body += f'<g transform="translate({cx} {cy})">'+core()+'<g class="scan">'+ellipse(0,0,245,7,'cyan')+path('M-165 0H165',WHITE)+'</g></g>'
    body += '<g transform="translate(65 54)">'+mark()+'</g>'
    body += txt(109,61,'AI COMMAND CENTER',20,ICE,3)+txt(395,61,'/  2050',20,MUTED,2)
    body += path('M47 92H221L232 81H497', '#32516a')+path('M47 92H128',ICE,3)
    body += '<g transform="translate(57 133)">'+wordmark()+'</g>'
    body += txt(49,254,'Nguyen Tien Thanh',44,WHITE,1,font='Arial,sans-serif',weight=600)
    body += '<g transform="translate(50 300)"><g clip-path="url(#typing)">'+txt(0,0,'&gt; Software engineering + AI tools',24,ICE,0)+'<path d="M482 4h14" stroke="#99fbff" stroke-width="4" class="pulse"/></g></g>'
    if mobile:
        body += '<rect y="751" width="700" height="102" fill="#040c1e" opacity=".76"/>'
    by = h-49 if mobile else h-53
    body += f'<g transform="translate(89 {by-7})">'+radar()+'</g>'
    for i, (x,t) in enumerate([(159,'BOOT'),(290,'LINK'),(424,'ONLINE')]):
        body += f'<g class="boot" style="animation-delay:{.2+i*.6}s">'
        body += path(f'M{x} {by-9}l5 5 10 -13',ICE,3) + txt(x+24,by,t,18,WHITE,2)+'</g>'
    body += path(f'M159 {by+18}H542','url(#beam)',2)+path(f'M159 {by+18}H542',WHITE,2,'stroke-dasharray="45 435" class="flow"')
    if not mobile:
        body += txt(w-37,45,'NC / 01',15,MUTED,2,'end') + txt(w-37,h-23,'NEURAL CORE',15,WHITE,3,'end')
    save('hero-mobile' if mobile else 'hero','xwnsnowy · Nguyen Tien Thanh · AI Command Center 2050',w,h,body,defs,css)


def specimen(index, color):
    """Project covers, each illustrated with the same projection and palette."""
    out = ellipse(0,0,101,100,'uv' if index == 1 else 'blue')
    out += '<g transform="scale(1 .42)"><circle r="94" fill="none" stroke="#5172b4" stroke-width="2" stroke-dasharray="2 6" class="turn"/></g>'
    out += '<g class="hover">'
    if index == 0:
        for i in (1, 0, -1):
            out += f'<g transform="translate(0 {i*19})"><path d="M-59 0L0 -28 59 0 0 28Z" fill="#073760" stroke="{color}" stroke-width="2"/>'
            out += path('M-51 0L0 24 51 0','#208ed4',1.8)+'</g>'
        out += path('M-30 -18L0 -33 29 -18 0 -4Z M-30 -18H29 M0 -33V-4',WHITE,1.4)
        for x,y in [(-30,-18),(0,-33),(29,-18),(0,-4)]:
            out += ellipse(x,y,12,12,'cyan')+f'<circle cx="{x}" cy="{y}" r="3.4" fill="white"/>'
    elif index == 1:
        for i in (10,0):
            out += f'<g transform="translate(0 {i})"><path d="M0 -24Q-26 -46 -58 -32V25Q-27 17 0 39Q27 17 58 25V-32Q26 -46 0 -24Z" stroke="{color}" stroke-width="2" fill="#20194f"/></g>'
        out += path('M0 -24V39M-44 -16Q-30 -20 -13 -10 M-44 -4Q-30 -8 -13 2 M-44 8Q-30 4 -13 14', color, 2.5)
        out += path('M13 -3L24 6 45 -20', ICE, 5)
    else:
        for x,y in [(-37,-11),(33,-27),(18,30)]:
            out += path(f'M0 0L{x} {y}',color,3)
            out += f'<g transform="translate({x} {y})"><path d="M-25 -17H25V12H5L-6 21V12H-25Z" fill="#071931" stroke="{color}" stroke-width="2"/>'
            out += path('M-12 -2H14',ICE,5,'stroke-dasharray="5 5"')+'</g>'
    return out+'</g>'


def project(index, mobile=False):
    name, title, description, stack, color = [
        ('migration', 'LangGraph Migration Workbench', 'Review v0.x to v1.0 code changes with citations for each edit.', 'LANGGRAPH   /   RAG   /   PGVECTOR', ICE),
        ('coach', 'TOEIC AI Coach', 'Practice Part 5 and revisit mistakes with Vietnamese explanations.', 'NEXT.JS   /   TYPESCRIPT   /   SUPABASE', PURPLE),
        ('hub', 'XWSHub', 'Chat in real time and summarize long threads with AI.', 'REACT   /   PRISMA   /   CLOUDFLARE', '#78e0ff')
    ][index]
    w, h = (640,230) if mobile else (960,164)
    x = 178 if mobile else 214
    y = 78 if mobile else 81
    body = f'<g transform="translate({x//2} {y})">'+specimen(index,color)+'</g>'
    body += txt(x,40,f'0{index+1}   /   '+['DEVELOPER TOOLS','LANGUAGE LEARNING','TEAM MESSAGING'][index],17,color,2)
    if index == 0 and mobile:
        body += txt(x,84,'LangGraph Migration',33,WHITE,0,'start','Arial,sans-serif',700)
        body += txt(x,121,'Workbench',33,WHITE,0,'start','Arial,sans-serif',700)
    else:
        body += txt(x,91 if mobile else 81,title,34 if mobile else 30,WHITE,0,'start','Arial,sans-serif',700)
    if mobile:
        split = description.rfind(' ',0,45)
        for j,line in enumerate((description[:split],description[split+1:])):
            body += txt(31,169+j*31,line.strip(),24,MUTED,0,'start','Arial,sans-serif')
    else:
        body += txt(x,114,description,21,MUTED,0,'start','Arial,sans-serif')
        body += txt(x,144,stack,15,color,1)
    body += path(f'M{w-64} 50l24 -24m-23 0h23v23',color,3)
    css = '@keyframes hover{to{transform:translateY(-5px)}} .hover{animation:hover 3s ease-in-out infinite alternate}'
    save(name+('-mobile' if mobile else ''), title+' · '+description, w,h,body,css=css)


def stacks():
    icons = [
        ('TypeScript','<rect x="-24" y="-24" width="48" height="48" rx="6" fill="#61ccff"/>'+txt(2,15,'TS',25,'#08192e',0,'middle','Arial,sans-serif',700)),
        ('React',''.join(f'<ellipse rx="29" ry="11" transform="rotate({a})" stroke="{ICE}" stroke-width="2.6" fill="none"/>' for a in [0,60,120])+f'<circle r="5" fill="{ICE}"/>'),
        ('Next.js','<circle r="25" fill="none" stroke="#d8f4ff" stroke-width="2.5"/>'+path('M-10 13V-12L16 21M10 -12V6',WHITE,4)),
        ('Tailwind','<path fill="#4de9ff" d="M-26 -1Q-19 -22 -1 -12Q13 0 26 -13Q20 7 2 -2Q-12 -14 -26 -1M-26 14Q-19 -7 -1 3Q13 15 26 2Q20 22 2 13Q-12 1 -26 14"/>'),
        ('Supabase','<path d="M3 -27L-22 4H-3V27L22 -4H3Z" fill="#62efc5"/>'),
        ('Prisma','<path d="M-21 13L3 -26 22 16 -7 24Z M3 -18L-4 18 16 13Z" fill-rule="evenodd" fill="#bdcaff"/>'),
        ('Git','<g transform="rotate(45)"><rect x="-20" y="-20" width="40" height="40" rx="4" fill="#bd9bff"/>'+path('M-20 -9H9M-9 -9L9 9','#101832',3)+''.join(f'<circle cx="{x}" cy="{y}" r="4" fill="#101832"/>' for x,y in [(-9,-9),(9,-9),(9,9)])+'</g>'),
        ('Node.js',path('M0 -27L23 -14V14L0 27 -23 14V-14Z','#8dfbc3',3)+txt(0,8,'JS',21,'#8dfbc3',0,'middle','Arial,sans-serif',700))
    ]
    for row in range(2):
        group = icons[row*4:row*4+4]
        out = ''
        for i, (name,icon) in enumerate(group):
            x = 59 + i*108
            if i:
                out += path(f'M{x-54} 30v60','#243451')
            out += f'<g transform="translate({x} 46)">{icon}</g>'
            out += txt(x,102,name,17,WHITE,0,'middle','Arial,sans-serif',600)
        save('stack-'+str(row+1),', '.join(t for t,_ in group),442,124,out)


def footer():
    body = ellipse(450,86,350,105,'blue') + sky(900,96)
    body += '<g transform="translate(450 48)">'+mark()+'</g>'
    for transform in ('','translate(900 0) scale(-1 1)'):
        d = 'M0 49H101L115 35H143M158 35H176'
        body += f'<g transform="{transform}">'+path(d,'url(#beam)',2)+path(d,WHITE,2,'class="flow" stroke-dasharray="21 219"')+'</g>'
    body += txt(385,55,'END OF',20,ICE,4,'end')+txt(512,55,'TRANSMISSION',20,ICE,4)
    save('footer','End of transmission',900,96,body)


if __name__ == '__main__':
    for compact in (True, False):
        hero(compact)
        for i in range(3):
            project(i, compact)
    stacks()
    footer()

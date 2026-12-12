"""Build the profile charts from GitHub's public view. Python standard library only."""
from collections import Counter
from datetime import date, timedelta
from hashlib import sha256
from html import escape
import re
import json
from math import log1p
import os
from pathlib import Path
import time
from urllib.request import Request, urlopen
from xml.etree import ElementTree

OUT = Path(__file__).resolve().parents[1] / 'assets'
QUERY = """
query($cursor: String) {
  user(login: "xwnsnowy") {
    contributionsCollection {
      contributionCalendar {
        weeks { contributionDays { date contributionCount } }
      }
    }
    repositories(first: 50, after: $cursor, privacy: PUBLIC, isFork: false, ownerAffiliations: OWNER) {
      pageInfo { endCursor hasNextPage }
      nodes {
        isPrivate isFork stargazerCount
        primaryLanguage { name }
      }
    }
  }
}
"""


def fetch(cursor):
    payload = json.dumps(dict(query=QUERY, variables=dict(cursor=cursor))).encode()
    req = Request('https://api.github.com/graphql', data=payload, headers={
        'Authorization': 'Bearer ' + os.environ['GH_TOKEN'],
        'Content-Type': 'application/json', 'User-Agent': 'xwnsnowy-profile'})
    for attempt in range(3):
        try:
            with urlopen(req, timeout=30) as response:
                result = json.load(response)
            if result.get('errors'):
                raise ValueError([e['message'] for e in result['errors']])
            return result['data']['user']
        except (OSError, ValueError):
            if attempt == 2:
                raise
            time.sleep(3 * (attempt + 1))


def collect(request=fetch):
    cursor = None
    languages = Counter()
    stars = repos = 0
    while True:
        user = request(cursor)
        if cursor is None:
            weeks = user['contributionsCollection']['contributionCalendar']['weeks']
            days = [(date.fromisoformat(d['date']), d['contributionCount'])
                    for week in weeks for d in week['contributionDays']][-365:]
            if len(days) != 365 or any(n < 0 or day != days[0][0] + timedelta(days=i)
                                      for i, (day, n) in enumerate(days)):
                raise ValueError('Incomplete calendar')
        page = user['repositories']
        for repo in page['nodes']:
            if repo['isPrivate'] or repo['isFork']:
                continue
            repos += 1
            stars += repo['stargazerCount']
            if repo['primaryLanguage']:
                languages[repo['primaryLanguage']['name']] += 1
        if not page['pageInfo']['hasNextPage']:
            break
        if not page['pageInfo']['endCursor'] or cursor == page['pageInfo']['endCursor']:
            raise ValueError('Invalid page cursor')
        cursor = page['pageInfo']['endCursor']
    if not repos or not languages.total():
        raise ValueError('No public repository data')
    return days, repos, stars, languages


def streak(values):
    current = best = 0
    for value in values:
        current = current + 1 if value else 0
        best = max(best, current)
    return current, best


ICE, VIOLET, WHITE, MUTED = '#55edff', '#b399ff', '#f2f9ff', '#abc4dc'
COLORS = [ICE, '#608eff', VIOLET, '#fb98e8', '#67f6bd', '#69829c']


def label(x, y, s, size=20, color=WHITE, align='start', font='monospace', weight=400):
    return (f'<text x="{x}" y="{y}" text-anchor="{align}" fill="{color}" font-family="{font}" '
            f'font-size="{size}" font-weight="{weight}">{escape(str(s))}</text>')


def panel(title, h, content, w=900, extra=''):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img">
<title>{escape(title)}</title>
<defs>
<linearGradient id="bg" x2="1" y2="1"><stop stop-color="#071727"/><stop offset=".6" stop-color="#080d20"/><stop offset="1" stop-color="#171032"/></linearGradient>
<linearGradient id="light"><stop stop-color="{ICE}"/><stop offset="1" stop-color="#995dff"/></linearGradient>
{extra}</defs>
<style>@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>
<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="18" fill="url(#bg)" stroke="#283c5c" stroke-width="2"/>
{content}
</svg>"""


def stats(days, repos, stars):
    counts = [n for _, n in days]
    current, best = streak(counts)
    out = label(26, 36, 'PUBLIC REPOS', 18, ICE) + label(416, 36, f'{repos}  /  {stars} stars', 18, WHITE, 'end')
    out += '<path d="M26 56H416" stroke="#2b4560"/>'
    out += label(24, 126, f'{sum(counts):,}', 64, WHITE, 'start', 'sans-serif', 700)
    out += label(416, 99, 'CONTRIBUTIONS', 19, ICE, 'end') + label(416, 126, '365 DAYS', 17, MUTED, 'end')
    for x, title, n in [(26, 'Active days', sum(bool(i) for i in counts)), (177, 'Streak', current), (302, 'Best run', best)]:
        out += label(x, 178, n, 32, VIOLET, weight=700) + label(x, 205, title, 18, MUTED)
    return panel('Public non-forks and 365-day contribution streaks in days', 230, out, 442)


def language_chart(langs):
    entries = sorted(langs.items(), key=lambda item: (-item[1], item[0]))[:5]
    if len(langs) > 5:
        entries.append(('Other', langs.total() - sum(v for _, v in entries)))
    out = label(24, 36, 'TOP LANGUAGES', 18, ICE) + label(417, 36, f'{langs.total()} REPOS', 17, MUTED, 'end')
    left = 24
    for i, (name, n) in enumerate(entries):
        ratio = n / langs.total()
        size = ratio * 394
        out += f'<rect x="{left:.2f}" y="57" width="{size:.2f}" height="13" fill="{COLORS[i]}"/>'
        left += size
        x, y = 24 + 205 * (i // 3), 109 + 43 * (i % 3)
        out += f'<circle cx="{x+5}" cy="{y-6}" r="5" fill="{COLORS[i]}"/>'
        out += label(x + 18, y, name if len(name) <= 11 else name[:10]+'…', 17, WHITE, font='sans-serif')
        out += label(x + 186, y, f'{ratio:.1%}' if ratio >= .0005 else '<0.1%', 16, COLORS[i], 'end')
    return panel('Primary languages of public non-fork repositories with an assigned language', 230, out, 442)


def activity(days):
    counts = [n for _, n in days[-84:]]
    totals = [sum(counts[i:i+7]) for i in range(0, 84, 7)]
    out = label(28, 40, 'ACTIVITY  /  12 WEEKS', 21, ICE)
    out += label(872, 40, f'THROUGH {days[-1][0]}', 19, MUTED, 'end')
    points = []
    for i, value in enumerate(totals):
        x, y = 53 + 72*i, 169 - round(value * 82 / max(1, max(totals)))
        points.append(f'{x},{y}')
        out += f'<path d="M{x} 71V177" stroke="#203047" stroke-dasharray="4 5"/>'
        out += label(x, y-13, value, 19, WHITE, 'middle')
        out += label(x, 208, days[-78+7*i][0].strftime('%d %b'), 15, MUTED, 'middle')
    path = 'M' + ' '.join(points)
    out += f'<path d="{path}V181H53Z" fill="url(#light)" opacity=".13"/><path d="{path}" fill="none" stroke="url(#light)" stroke-width="4"/>'
    for p in points:
        x, y = p.split(',')
        out += f'<circle cx="{x}" cy="{y}" r="5" stroke="{ICE}" stroke-width="2" fill="#112142"/>'
    return panel('Contributions by seven-day period, labeled by ending date', 232, out)


def city(days):
    # Oblique projection. Paint each row from the far edge to the viewer.
    out = label(28, 40, 'CONTRIBUTION CITY', 22, ICE)
    out += label(872, 40, '52 WEEKS  /  7 DAYS', 18, MUTED, 'end')
    peak = max(1, max(n for _, n in days[-364:]))
    out += '<ellipse cx="450" cy="202" rx="438" ry="125" fill="url(#mist)"/>'
    for row in range(7):
        for col in range(52):
            _, n = days[-364 + col*7 + row]
            x, y = 93 + 15*col - 10*row, 177 + row*10 + col
            if not n:
                out += f'<path d="M{x} {y}l13 1 -8 8 -13 -1Z" fill="#1a3050"/>'
                continue
            k = log1p(n)/log1p(peak)
            h = round(5 + 101*k)
            color = ['#4091ff', '#38ddff', '#7d78ff', '#c17aff', '#ff96e9'][min(4, int(5*k))]
            out += (f'<g transform="translate({x} {y-h})" fill="{color}">'
                    f'<path d="M-8 8l13 1v{h}l-13 -1Z" opacity=".45"/>'
                    f'<path d="M5 9l8 -8v{h}l-8 8Z" opacity=".24"/>'
                    f'<path d="M0 0l13 1 -8 8 -13 -1Z" stroke="#d6fbff" stroke-width=".6"/>'
                    f'<path d="M-5 11v{h-3}m5 0v-{h-3}" stroke="{color}" stroke-width="2" stroke-dasharray="2 4"/></g>')
            if k > .82:
                out += f'<circle cx="{x+2}" cy="{y-h+4}" r="12" fill="url(#beacon)"/>'
    out += label(28, 327, days[-364][0], 18, MUTED) + label(872, 327, days[-1][0], 18, MUTED, 'end')
    out += label(450, 327, f'PEAK  /  {max(n for _, n in days[-364:])} IN A DAY', 18, VIOLET, 'middle')
    defs = """<radialGradient id="mist"><stop stop-color="#3145b4" stop-opacity=".47"/><stop offset="1" stop-color="#334a98" stop-opacity="0"/></radialGradient>
<radialGradient id="beacon"><stop stop-color="#fff"/><stop offset="1" stop-color="#d26cff" stop-opacity="0"/></radialGradient>"""
    return panel('Each tower is one day. Height is logarithmic in contributions.', 350, out, extra=defs)


def flight(days):
    # A serpentine route visits each date once. Only active days light up.
    days = days[-182:]
    out = label(28, 38, 'STAR RUN  /  26 WEEKS', 21, ICE)
    out += label(870, 38, 'ONE LIGHT PER ACTIVE DAY', 17, MUTED, 'end')
    frames = []
    for idx in range(182):
        row, step = divmod(idx, 26)
        col = step if row % 2 == 0 else 25-step
        x, y = 50 + 32*col, 71 + 27*row
        if step in (0, 25):
            heading = 180 if row % 2 else 0
            frames.append(f'{idx/2}%{{transform:translate({x}px,{y}px) rotate({heading}deg)}}')
        n = days[col*7+row][1]
        if n:
            color = ICE if n < 5 else VIOLET
            out += f'<circle cx="{x}" cy="{y}" r="{min(8,4+n)}" fill="{color}" style="animation:collect 22s {idx*.11:.2f}s infinite"/>'
        else:
            out += f'<circle cx="{x}" cy="{y}" r="2.8" fill="#2a4260"/>'
    out += '<g id="craft" transform="translate(50 71)"><path d="M-11 -5L-31 0 -11 5" fill="#38dfff"/><path d="M16 0L-12 -11 -7 0 -12 11Z" fill="#f4fbff" stroke="#67cbff"/><path d="M7 0L-6 -3 -4 3Z" fill="#5231cf"/></g>'
    extra = """<style>
    #craft{animation:move 22s linear infinite}
    @keyframes move{%s 0%%,91%%{opacity:1}94%%,100%%{opacity:0}100%%{transform:translate(850px,233px)}}
    @keyframes collect{0%%,91%%{opacity:1}1%%,77%%{opacity:.14}}
    </style>""" % ''.join(frames)
    return panel('Star Run. A spacecraft collects lights from the public calendar.', 266, out, extra=extra)


def render(days, repos, stars, languages):
    return {'stats': stats(days, repos, stars), 'languages': language_chart(languages),
            'activity': activity(days), 'city': city(days), 'flight': flight(days)}


def versioned_readme(text, files):
    """Only change the cache key for a chart whose bytes have changed."""
    for name, content in files.items():
        # github.com/.../raw can drop the query string during redirection.
        raw = 'https://raw.githubusercontent.com/xwnsnowy/xwnsnowy/main/'
        src = f'assets/{name}.svg'
        digest = sha256(content).hexdigest()[:12]
        pattern = rf'src="(?:\./|{re.escape(raw)}){re.escape(src)}(?:\?v=[0-9a-f]+)?"'
        text, count = re.subn(pattern, f'src="{raw}{src}?v={digest}"', text)
        if count != 1:
            raise ValueError(f'Expected one reference to {src}')
    return text


if __name__ == '__main__':
    charts = render(*collect())
    files = {}
    for name, svg in charts.items():
        ElementTree.fromstring(svg)
        files[name] = (svg + '\n').encode('utf-8')
    readme = OUT.parent / 'README.md'
    updated = versioned_readme(readme.read_text(encoding='utf-8'), files)
    OUT.mkdir(exist_ok=True)
    for name, content in files.items():
        (OUT / (name + '.svg')).write_bytes(content)
    readme.write_text(updated, encoding='utf-8')

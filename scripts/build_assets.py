"""Builds the animated SVGs in assets/ (player card, eval arena, Byte Muncher demo, Glitch Runner demo).
Run: python scripts/build_assets.py   (no dependencies)
The hero banner (assets/hero.svg) is hand-written; this script makes the pixel-art ones."""
import os, re, sys, json, urllib.request

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets')
FONT = "'Courier New', Consolas, 'Liberation Mono', monospace"

# ───────────────────────── pixel art helpers
def pixels(rows, pal, size, x0=0, y0=0):
    out = []
    for r, row in enumerate(rows):
        c = 0
        while c < len(row):
            ch = row[c]
            if ch == '.' or ch not in pal:
                c += 1; continue
            run = 1
            while c + run < len(row) and row[c + run] == ch:
                run += 1
            out.append(f'<rect x="{x0 + c * size}" y="{y0 + r * size}" width="{run * size}" height="{size}" fill="{pal[ch]}"/>')
            c += run
    return '\n'.join(out)

# Ammy: purple ponytail, cyan visor, headset, magenta hoodie
AMMY = [
    "....KKKKKK......",
    "...KHHHHHHK..KK.",
    "..KHHhhHHHHK.KHK",
    ".KHHhHHHHHHHKKHK",
    ".KHHHHHHHHHHHHHK",
    "GKHSSSSSSSSHHHK.",
    "GKVVVVVVVVVVHK..",
    "GKVWvVVVWvVVHK..",
    "gKSSSSSSSSSSHK..",
    "GKSSSsSSSsSSK...",
    ".KSSSSMMSSSSK...",
    "..KSSSSSSSSK....",
    "...KKSSSSKK.....",
    "..KPPKSSKPPK....",
    ".KPPPPKKPPPPK...",
    "KPPpPPPPPPpPPK..",
    "KPPpPPgPPPpPPK..",
    "KPPpPPPPPPpPPK..",
]
AMMY_PAL = dict(K='#0b0614', H='#7b3fe4', h='#b07cff', S='#f2c4a0', s='#d99c7a', V='#00f0ff', v='#0090a8',
                W='#ffffff', M='#e0457b', P='#ff2bd6', p='#b0128f', G='#2b2b3a', g='#00ff9c')

# Bitbot: the maze hero (top-down robot, original design)
BITBOT = [
    "...KKKK...",
    "..KCCCCK..",
    ".KCCccCCK.",
    "KCCWKKWCCK",
    "KCCWKKWCCK",
    "KCCCCCCCCK",
    "KCcVVVVcCK",
    ".KCCCCCCK.",
    "..KCCCCK..",
    "...KKKK...",
]
BITBOT_PAL = dict(K='#04121a', C='#00e5ff', c='#7ff8ff', W='#ffffff', V='#ff2bd6')

# Eval monsters (same sprite as the Eval Arena bosses), two frames: eyes and teeth shift
BUG_A = [
    "..K....K..",
    ".KBK..KBK.",
    ".KBBKKBBK.",
    "KBBBBBBBBK",
    "KBWKBBWKBK",
    "KBBBBBBBBK",
    "KBKBKBKBBK",
    "KBBBBBBBBK",
    ".KKBKKBKK.",
]
BUG_B = [
    "..K....K..",
    ".KBK..KBK.",
    ".KBBKKBBK.",
    "KBBBBBBBBK",
    "KBKWBBKWBK",
    "KBBBBBBBBK",
    "KBBKBKBKBK",
    "KBBBBBBBBK",
    "KK.KKBK.KK",
]

# Runner robot, two run frames
RUN_A = [
    "...KKKKK...",
    "..KCCCCCK..",
    "..KCVVVCK..",
    "..KCCCCCK..",
    "...KKKKK...",
    "..KPPPPPK..",
    ".KPPPPPPPK.",
    ".KPPPPPPPK.",
    "..KKPPPKK..",
    "..KK...KK..",
    ".KK.....KK.",
]
RUN_B = [
    "...KKKKK...",
    "..KCCCCCK..",
    "..KCVVVCK..",
    "..KCCCCCK..",
    "...KKKKK...",
    "..KPPPPPK..",
    ".KPPPPPPPK.",
    ".KPPPPPPPK.",
    "..KKPPPKK..",
    "...KK.KK...",
    "...KK.KK...",
]
RUN_PAL = dict(K='#0b0614', C='#00e5ff', V='#ff2bd6', P='#7b3fe4')

def write(name, body):
    with open(os.path.join(OUT, name), 'w', encoding='utf-8') as f:
        f.write(body)
    print('wrote', name, len(body) // 1024, 'KB')

GLOW = '''<filter id="glow" x="-50%" y="-50%" width="200%" height="200%">
  <feGaussianBlur stdDeviation="3" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'''
SCAN = '''<pattern id="scan" width="4" height="4" patternUnits="userSpaceOnUse"><rect width="4" height="2" fill="#000" opacity=".22"/></pattern>'''

# ───────────────────────── player card
def dsa_progress():
    """(solved, planned) from github.com/ammyCodex/dsa-interview-prep. A problem counts as solved once it has a
    test_lcN.cpp (tests are written only after a Pass); planned = distinct 'LC N' in plan.txt. None if offline."""
    hdr = {'User-Agent': 'ammyCodex-profile-build'}
    if os.environ.get('GITHUB_TOKEN'):
        hdr['Authorization'] = 'Bearer ' + os.environ['GITHUB_TOKEN']
    get = lambda u: urllib.request.urlopen(urllib.request.Request(u, headers=hdr), timeout=20).read()
    try:
        files = [f['name'] for f in json.loads(get('https://api.github.com/repos/ammyCodex/dsa-interview-prep/contents/solutions'))]
        plan = get('https://raw.githubusercontent.com/ammyCodex/dsa-interview-prep/main/plan.txt').decode()
    except Exception as e:
        print('dsa_progress: offline, using fallback:', e)
        return None
    solved = {m.group(1) for f in files for m in [re.match(r'test_lc(\d+)', f)] if m}
    planned = set(re.findall(r'LC (\d+)', plan))
    return len(solved), max(len(planned), len(solved), 1)

def player_card():
    W, H = 1000, 380
    prog = dsa_progress() or (12, 180)
    pct = max(3, round(100 * prog[0] / prog[1]))
    bars = [("LLMs · RAG · Agents", 92, '#ff2bd6', '92'), ("Evals · Guardrails", 88, '#ff9f1c', '88'),
            ("PyTorch · Deep Learning", 84, '#b07cff', '84'), ("Cybersecurity", 80, '#00ff9c', '80'),
            ("Backend · APIs", 82, '#00e5ff', '82'), ("C++ · DSA (live)", pct, '#ffd23f', f'{prog[0]}/{prog[1]}')]
    rows = []
    for i, (label, v, col, shown) in enumerate(bars):
        y = 160 + i * 32
        full = 290 if '/' in shown else 330                # leave room for "12/180"
        w = full * v / 100
        rows.append(f'''<text x="420" y="{y}" class="t s">{label}</text>
<rect x="640" y="{y - 13}" width="{full}" height="16" rx="3" fill="#1b1036" stroke="#3a2a6e"/>
<rect x="640" y="{y - 13}" width="{w:.0f}" height="16" rx="3" fill="{col}" filter="url(#glow)" class="bar" style="animation-delay:{.3 + i * .25}s"/>
<text x="975" y="{y}" class="t s" text-anchor="end" fill="#fff">{shown}</text>''')
    moves = "RAG STRIKE · PORT SCAN · HITL SHIELD · AES-256 CLOAK"
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Player card: Amisha Sharma, AI Engineer">
<defs>{GLOW}{SCAN}
<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0d0221"/><stop offset="1" stop-color="#1a0533"/></linearGradient>
<style>
.t{{font-family:{FONT};fill:#cfc6ff;font-weight:700}}
.s{{font-size:15px}}
.h{{font-size:26px;fill:#fff}}
.bar{{transform-box:fill-box;transform-origin:left;animation:fill 1.4s cubic-bezier(.2,.8,.2,1) both}}
@keyframes fill{{from{{transform:scaleX(0)}}to{{transform:scaleX(1)}}}}
.blink{{animation:blink 1s steps(1) infinite}}
@keyframes blink{{50%{{opacity:0}}}}
.bob{{animation:bob 2.4s ease-in-out infinite}}
@keyframes bob{{50%{{transform:translateY(-6px)}}}}
.ring{{transform-origin:200px 195px;animation:spin 12s linear infinite}}
@keyframes spin{{to{{transform:rotate(360deg)}}}}
</style></defs>
<rect width="{W}" height="{H}" rx="18" fill="url(#bg)"/>
<rect x="8" y="8" width="{W - 16}" height="{H - 16}" rx="14" fill="none" stroke="#ff2bd6" stroke-width="2" filter="url(#glow)"/>
<text x="40" y="52" class="t" font-size="18" fill="#00f0ff">◆ SELECT YOUR PLAYER</text>
<text x="{W - 40}" y="52" class="t blink" font-size="18" fill="#ffd23f" text-anchor="end">PLAYER 1 READY</text>
<g class="ring"><circle cx="200" cy="195" r="118" fill="none" stroke="#00f0ff" stroke-width="2" stroke-dasharray="6 10" opacity=".7"/></g>
<circle cx="200" cy="195" r="100" fill="#140a3a" stroke="#7b3fe4" stroke-width="2"/>
<g class="bob">{pixels(AMMY, AMMY_PAL, 9, 200 - 8 * 9, 195 - 9 * 9)}</g>
<text x="200" y="345" class="t" font-size="14" text-anchor="middle" fill="#00ff9c">HP ████████ 100%</text>
<text x="420" y="98" class="t h">AMMY</text>
<text x="510" y="98" class="t s" fill="#ff2bd6">// Amisha Sharma</text>
<text x="420" y="126" class="t s">CLASS <tspan fill="#00f0ff">AI ENGINEER</tspan><tspan dx="22">LVL </tspan><tspan fill="#00f0ff">M.Sc CS</tspan><tspan dx="22">BASE </tspan><tspan fill="#00f0ff">LAS VEGAS</tspan></text>
{chr(10).join(rows)}
<text x="420" y="{160 + 6 * 32 + 2}" class="t" font-size="13" fill="#ffd23f">SPECIAL MOVES: {moves}</text>
<rect width="{W}" height="{H}" rx="18" fill="url(#scan)" pointer-events="none"/>
</svg>'''
    write('player-card.svg', svg)

# ───────────────────────── Byte Muncher (watch-only demo; the playable one is in play/)
MAZE = [
    "###################",
    "#........#........#",
    "#.##.###.#.###.##.#",
    "#.................#",
    "#.##.#.#####.#.##.#",
    "#....#...#...#....#",
    "####.###.#.###.####",
    "#.................#",
    "#.##.#.#####.#.##.#",
    "#........#........#",
    "###################",
]
KEYS = {(1, 1), (17, 1), (1, 9), (17, 9)}
HERO_LOOP = [(1, 1), (8, 1), (8, 3), (10, 3), (10, 1), (17, 1), (17, 5), (14, 5), (14, 7), (17, 7), (17, 9), (12, 9),
             (12, 7), (6, 7), (6, 9), (1, 9), (1, 7), (4, 7), (4, 5), (1, 5), (1, 3), (1, 1)]
BUG_LOOPS = [([(6, 3), (6, 5), (8, 5), (8, 7), (10, 7), (10, 5), (12, 5), (12, 3), (6, 3)], '#ff3860', 0.0),
             ([(4, 1), (1, 1), (1, 5), (4, 5), (4, 1)], '#ff9f1c', 0.3),
             ([(14, 1), (14, 5), (17, 5), (17, 1), (14, 1)], '#c77dff', 0.6)]

def walk(loop):
    """every tile on a waypoint loop, in order, with its distance (in tiles) from the start"""
    seq, d = [], 0
    for (a, b), (c, e) in zip(loop, loop[1:]):
        assert a == c or b == e, 'loops must be axis-aligned'
        n = abs(c - a) + abs(e - b)
        for k in range(n):
            x = a + (c - a) * k // n if n else a
            y = b + (e - b) * k // n if n else b
            assert MAZE[y][x] != '#', f'wall at {(x, y)}'
            seq.append(((x, y), d)); d += 1
    return seq, d

def muncher():
    T, top = 30, 46
    W, H = 19 * T, 11 * T + top
    cx = lambda x: x * T + T / 2
    cy = lambda y: top + y * T + T / 2
    walls = []                                     # neon outline only where a wall faces a corridor
    wall = lambda x, y: not (0 <= y < len(MAZE) and 0 <= x < len(MAZE[0])) or MAZE[y][x] == '#'
    for y, row in enumerate(MAZE):
        for x, ch in enumerate(row):
            if ch != '#':
                continue
            X, Y, i = x * T, top + y * T, 5
            walls.append(f'<rect x="{X}" y="{Y}" width="{T}" height="{T}" fill="#120838" stroke="none"/>')
            if not wall(x, y - 1): walls.append(f'<line x1="{X}" y1="{Y + i}" x2="{X + T}" y2="{Y + i}"/>')
            if not wall(x, y + 1): walls.append(f'<line x1="{X}" y1="{Y + T - i}" x2="{X + T}" y2="{Y + T - i}"/>')
            if not wall(x - 1, y): walls.append(f'<line x1="{X + i}" y1="{Y}" x2="{X + i}" y2="{Y + T}"/>')
            if not wall(x + 1, y): walls.append(f'<line x1="{X + T - i}" y1="{Y}" x2="{X + T - i}" y2="{Y + T}"/>')
    seq, L = walk(HERO_LOOP)
    speed = 4.2                                    # tiles per second
    dur = L / speed
    first = {}
    for t, d in seq:
        first.setdefault(t, d)
    pel = []
    for y, row in enumerate(MAZE):
        for x, ch in enumerate(row):
            if ch != '.':
                continue
            anim = ''
            if (x, y) in first:
                f = first[(x, y)] / L
                a, b = max(0.0, f - 0.002), min(1.0, f + 0.01)
                anim = f'<animate attributeName="opacity" values="1;1;0;0" keyTimes="0;{a:.4f};{b:.4f};1" dur="{dur:.2f}s" repeatCount="indefinite"/>'
            if (x, y) in KEYS:
                pel.append(f'<g transform="translate({cx(x)},{cy(y)})"><g class="pulse"><rect x="-7" y="-7" width="14" height="14" rx="3" fill="#ff2bd6" filter="url(#glow)"/><rect x="-3" y="-3" width="6" height="6" fill="#fff"/></g>{anim}</g>')
            else:
                pel.append(f'<rect x="{cx(x) - 2.5}" y="{cy(y) - 2.5}" width="5" height="5" fill="#7ff8ff">{anim}</rect>')
    path = lambda loop: 'M' + ' L'.join(f'{cx(x)} {cy(y)}' for x, y in loop)
    # bugs turn blue ("patched") for 3 s after each key is eaten
    key_t = sorted(first[k] / L for k in KEYS if k in first)
    vals, kts = ['red'], [0.0]
    for k in key_t:
        vals += ['blue', 'red']; kts += [k, min(0.999, k + 3 / dur)]
    kts.append(1.0); vals.append('red')
    bugs = []
    for loop, col, phase in BUG_LOOPS:
        _, BL = walk(loop)
        bdur = BL / 3.1
        colors = ';'.join(col if v == 'red' else '#3a86ff' for v in vals)
        body = lambda rows: pixels(rows, {'K': '#0b0614', 'B': col, 'W': '#fff'}, 2.8, -14, -13)
        bugs.append(f'''<g><animateMotion path="{path(loop)}" dur="{bdur:.2f}s" begin="-{phase * bdur:.2f}s" repeatCount="indefinite"/>
<g filter="url(#glow)"><g><animate attributeName="opacity" values="1;0" dur=".36s" calcMode="discrete" repeatCount="indefinite"/>{body(BUG_A)}</g>
<g opacity="0"><animate attributeName="opacity" values="0;1" dur=".36s" calcMode="discrete" repeatCount="indefinite"/>{body(BUG_B)}</g></g>
<rect x="-12" y="-12" width="24" height="24" fill="{col}" opacity="0"><animate attributeName="opacity" values="{';'.join('0' if v == 'red' else '.55' for v in vals)}" keyTimes="{';'.join(f'{k:.4f}' for k in kts)}" calcMode="discrete" dur="{dur:.2f}s" repeatCount="indefinite"/><animate attributeName="fill" values="{colors}" keyTimes="{';'.join(f'{k:.4f}' for k in kts)}" calcMode="discrete" dur="{dur:.2f}s" repeatCount="indefinite"/></rect></g>''')
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Byte Muncher: a robot eats bits in a neon maze while eval monsters (Hallucination, Retrieval Miss, Prompt Injection) hunt it">
<defs>{GLOW}{SCAN}<style>
.t{{font-family:{FONT};font-weight:700;font-size:16px}}
.pulse{{animation:pulse .8s ease-in-out infinite alternate}}
@keyframes pulse{{to{{opacity:.35}}}}
.blink{{animation:blink 1s steps(1) infinite}}@keyframes blink{{50%{{opacity:0}}}}
</style></defs>
<rect width="{W}" height="{H}" rx="14" fill="#07021a"/>
<text x="16" y="30" class="t" fill="#00f0ff">BYTE MUNCHER</text>
<text x="{W / 2}" y="30" class="t blink" fill="#ffd23f" text-anchor="middle">◆ DEMO ◆</text>
<text x="{W - 16}" y="30" class="t" fill="#ff2bd6" text-anchor="end">HI 13370</text>
<g stroke="#6b5bff" stroke-width="2.4" stroke-linecap="square" filter="url(#glow)">{''.join(walls)}</g>
{''.join(pel)}
{''.join(bugs)}
<g filter="url(#glow)"><animateMotion path="{path(HERO_LOOP)}" dur="{dur:.2f}s" repeatCount="indefinite"/>{pixels(BITBOT, BITBOT_PAL, 2.6, -13, -13)}</g>
<rect width="{W}" height="{H}" rx="14" fill="url(#scan)"/>
</svg>'''
    write('byte-muncher.svg', svg)

# ───────────────────────── Glitch Runner (watch-only demo)
def runner():
    W, H, G = 1000, 230, 178                       # ground line y
    CYC = 2.4                                      # one obstacle crosses the screen in CYC s
    RX = 160                                       # runner x
    hit = (1000 - RX) / (1000 + 80)                # fraction of CYC when an obstacle reaches the runner
    h2 = (2 * hit) % 1                             # same moment inside the half cycle (two obstacles per CYC)
    j0, jm, j1 = (h2 - .17) * 100, h2 * 100, (h2 + .17) * 100
    def city(seed, n, hmin, hmax, col, win):
        import random
        r = random.Random(seed); out = []; x = 0
        while x < 2000:
            w = r.randint(40, 90); h = r.randint(hmin, hmax)
            out.append(f'<rect x="{x}" y="{G - h}" width="{w}" height="{h}" fill="{col}"/>')
            for wy in range(G - h + 10, G - 10, 16):
                for wx in range(x + 8, x + w - 8, 14):
                    if r.random() < .35:
                        out.append(f'<rect x="{wx}" y="{wy}" width="5" height="7" fill="{win}" opacity=".8"/>')
            x += w + r.randint(4, 18)
        return ''.join(out)
    far = city(1, 0, 40, 110, '#1b0d45', '#ff2bd6')
    near = city(7, 0, 25, 75, '#2a1060', '#00f0ff')
    stars = ''.join(f'<rect x="{(i * 137) % W}" y="{(i * 61) % 110}" width="2" height="2" fill="#fff" opacity="{.3 + (i % 5) / 8}"/>' for i in range(60))
    run_a = pixels(RUN_A, RUN_PAL, 4)
    run_b = pixels(RUN_B, RUN_PAL, 4)
    bug = pixels(BUG_A, {'K': '#0b0614', 'B': '#ff3860', 'W': '#fff'}, 4)
    coin = '<rect x="-9" y="-9" width="18" height="18" rx="4" fill="#ffd23f"/><text x="0" y="5" font-family="monospace" font-weight="700" font-size="13" text-anchor="middle" fill="#0b0614">1</text>'
    firewall = ''.join(f'<rect x="{c * 9}" y="{r * 9}" width="8" height="8" fill="{"#ff6b35" if (r + c) % 2 else "#ffd23f"}"/>' for r in range(4) for c in range(3))
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Glitch Runner: a robot runs through a neon city, jumping over firewalls and the Hallucination monster">
<defs>{GLOW}{SCAN}
<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#090018"/><stop offset="1" stop-color="#2b0a4f"/></linearGradient>
<style>
.t{{font-family:{FONT};font-weight:700;font-size:16px}}
.far{{animation:scroll 24s linear infinite}}.near{{animation:scroll 9s linear infinite}}
@keyframes scroll{{to{{transform:translateX(-1000px)}}}}
.dash{{animation:dash .5s linear infinite}}@keyframes dash{{to{{transform:translateX(-40px)}}}}
.ob{{animation:ob {CYC}s linear infinite}}.ob2{{animation:ob {CYC}s linear infinite;animation-delay:-{CYC / 2}s}}
@keyframes ob{{from{{transform:translateX(1000px)}}to{{transform:translateX(-80px)}}}}
.jump{{animation:jump {CYC / 2}s infinite}}
@keyframes jump{{0%,{j0:.1f}%{{transform:translateY(0);animation-timing-function:cubic-bezier(.2,.7,.4,1)}}{jm:.1f}%{{transform:translateY(-78px);animation-timing-function:cubic-bezier(.6,0,.8,.3)}}{j1:.1f}%,100%{{transform:translateY(0)}}}}
.fa{{animation:fa .24s steps(1) infinite}}.fb{{animation:fb .24s steps(1) infinite}}
@keyframes fa{{50%{{opacity:0}}}}@keyframes fb{{0%{{opacity:0}}50%{{opacity:1}}}}
.coin{{animation:got {CYC}s steps(1) infinite}}.coin2{{animation:got {CYC}s steps(1) infinite;animation-delay:-{CYC / 2}s}}
@keyframes got{{{hit * 100:.1f}%{{opacity:0}}}}
.blink{{animation:blink 1s steps(1) infinite}}@keyframes blink{{50%{{opacity:0}}}}
</style></defs>
<rect width="{W}" height="{H}" rx="14" fill="url(#sky)"/>
{stars}
<circle cx="820" cy="70" r="40" fill="#ff2bd6" opacity=".25" filter="url(#glow)"/>
<g class="far">{far}<g transform="translate(1000 0)">{far}</g></g>
<g class="near">{near}<g transform="translate(1000 0)">{near}</g></g>
<rect x="0" y="{G}" width="{W}" height="{H - G}" fill="#12052b"/>
<line x1="0" y1="{G}" x2="{W}" y2="{G}" stroke="#00f0ff" stroke-width="3" filter="url(#glow)"/>
<g class="dash">{''.join(f'<rect x="{x}" y="{G + 18}" width="20" height="3" fill="#7b3fe4"/>' for x in range(0, W + 80, 40))}</g>
<g class="ob" filter="url(#glow)"><g transform="translate(0 {G - 36})">{firewall}</g><g class="coin" transform="translate(13 {G - 108})">{coin}</g></g>
<g class="ob2" filter="url(#glow)"><g transform="translate(0 {G - 36})">{bug}</g><text x="20" y="{G - 46}" font-family="monospace" font-weight="700" font-size="11" fill="#ff3860" text-anchor="middle">HALLUCINATION</text><g class="coin2" transform="translate(16 {G - 108})">{coin}</g></g>
<g transform="translate({RX} {G - 44})"><g class="jump" filter="url(#glow)"><g class="fa">{run_a}</g><g class="fb">{run_b}</g></g></g>
<text x="16" y="28" class="t" fill="#00f0ff">GLITCH RUNNER</text>
<text x="{W - 16}" y="28" class="t blink" fill="#ffd23f" text-anchor="end">▶ PRESS START</text>
<rect width="{W}" height="{H}" rx="14" fill="url(#scan)"/>
</svg>'''
    write('glitch-runner.svg', svg)

# ───────────────────────── Eval Arena: how every LLM app gets tested before prod (the method, no made-up scores)
BOSS = [
    "..K....K..",
    ".KBK..KBK.",
    ".KBBKKBBK.",
    "KBBBBBBBBK",
    "KBWKBBWKBK",
    "KBBBBBBBBK",
    "KBKBKBKBBK",
    "KBBBBBBBBK",
    ".KKBKKBKK.",
]

def eval_arena():
    W, H = 1000, 400
    bosses = [("HALLUCINATION", '#ff3860', ["faithfulness", "LLM-as-judge", "+ citations"]),
              ("RETRIEVAL MISS", '#ff9f1c', ["recall@k · MRR", "golden Q&amp;A sets", "chunking A/B"]),
              ("PROMPT INJECTION", '#c77dff', ["red-team suite", "adversarial", "prompts"]),
              ("LATENCY", '#00e5ff', ["p95 · TTFT", "tokens / sec", "load tests"]),
              ("REGRESSION", '#00ff9c', ["eval gate in CI", "fail the build", "on any drop"])]
    cards = []
    for i, (name, col, weapon) in enumerate(bosses):
        x, d = 20 + i * 192, i * .7
        cx = x + 91
        lines = ''.join(f'<text x="{cx}" y="{300 + k * 20}" class="t" font-size="13" fill="#cfc6ff" text-anchor="middle">{w}</text>'
                        for k, w in enumerate(weapon))
        sprite = pixels(BOSS, {'K': '#0b0614', 'B': col, 'W': '#fff'}, 7, cx - 35, 118)
        cards.append(f'''<g>
<rect x="{x}" y="70" width="182" height="300" rx="12" fill="#140a3a" stroke="{col}" stroke-width="2"/>
<text x="{cx}" y="98" class="t" font-size="13" fill="{col}" text-anchor="middle">BOSS {i + 1}</text>
<g class="boss" style="animation-delay:{d}s;transform-origin:{cx}px 150px">{sprite}</g>
<text x="{cx}" y="210" class="t" font-size="14" fill="#fff" text-anchor="middle">{name}</text>
<rect x="{x + 16}" y="222" width="150" height="10" rx="3" fill="#2a1a55"/>
<rect x="{x + 16}" y="222" width="150" height="10" rx="3" fill="{col}" class="hp" style="animation-delay:{d}s"/>
<g transform="rotate(-12 {cx} 155)"><text x="{cx}" y="160" class="t ko" font-size="18" fill="#ffd23f" text-anchor="middle" filter="url(#glow)" style="animation-delay:{d}s">DEFEATED</text></g>
<text x="{cx}" y="270" class="t" font-size="12" fill="#9d8fd8" text-anchor="middle">WEAPON</text>
{lines}
</g>''')
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Eval Arena: five failure modes every LLM app is tested against, and how">
<defs>{GLOW}{SCAN}<style>
.t{{font-family:{FONT};font-weight:700}}
.hp{{transform-box:fill-box;transform-origin:left;animation:hp 9s ease-in infinite}}
@keyframes hp{{0%,15%{{transform:scaleX(1)}}40%,92%{{transform:scaleX(0)}}100%{{transform:scaleX(1)}}}}
.boss{{animation:boss 9s infinite}}
@keyframes boss{{0%,18%{{transform:none;opacity:1}}21%{{transform:translateX(-4px)}}25%{{transform:translateX(4px)}}29%{{transform:translateX(-3px)}}33%{{transform:translateX(3px)}}40%,92%{{transform:scale(.85);opacity:.25}}100%{{transform:none;opacity:1}}}}
.ko{{opacity:0;animation:ko 9s steps(1) infinite}}
@keyframes ko{{42%{{opacity:1}}92%{{opacity:0}}}}
.blink{{animation:blink 1s steps(1) infinite}}@keyframes blink{{50%{{opacity:0}}}}
</style></defs>
<rect width="{W}" height="{H}" rx="18" fill="#0d0221"/>
<text x="24" y="46" class="t" font-size="22" fill="#ff2bd6" filter="url(#glow)">⚔ EVAL ARENA</text>
<text x="{W - 24}" y="46" class="t blink" font-size="14" fill="#ffd23f" text-anchor="end">NO SHIP UNTIL ALL BOSSES FALL</text>
{''.join(cards)}
<text x="{W / 2}" y="392" class="t" font-size="12" fill="#00f0ff" text-anchor="middle">evals run on every prompt / model change · humans review the edge cases</text>
<rect width="{W}" height="{H}" rx="18" fill="url(#scan)"/>
</svg>"""
    write('eval-arena.svg', svg)

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    if sys.argv[1:] == ['card']:
        player_card()                              # the daily workflow only refreshes the live card
    else:
        player_card(); eval_arena(); muncher(); runner()

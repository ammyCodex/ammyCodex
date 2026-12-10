"""Builds the animated SVGs in assets/: player card and eval arena (assets/eval-ops.gif is a recording of play/).
Run: python scripts/build_assets.py        (all)
     python scripts/build_assets.py card   (only the player card; the daily workflow does this)
No dependencies. hero.svg and continue.svg are hand-written."""
import os, re, sys, json, urllib.request

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets')
FONT = "'Courier New', Consolas, 'Liberation Mono', monospace"
# cyber blue + red
BG, PANEL, BLUE, RED, TEXT, GOLD, LINE, OK = '#050b18', '#0a1630', '#00b4ff', '#ff2e4c', '#d6ecff', '#ffc400', '#16305e', '#2ee6a6'
MON_COL = {'HALLUCINATION': RED, 'RETRIEVAL MISS': GOLD, 'PROMPT INJECTION': '#ff8a3d', 'LATENCY': BLUE, 'REGRESSION': '#e8f4ff'}

def pixels(rows, pal, size, x0=0, y0=0):
    """pixel art → <rect> runs (one rect per horizontal run of a colour)"""
    out = []
    for r, row in enumerate(rows):
        c = 0
        while c < len(row):
            ch = row[c]
            if ch not in pal:
                c += 1; continue
            run = 1
            while c + run < len(row) and row[c + run] == ch:
                run += 1
            out.append(f'<rect x="{x0 + c * size:.1f}" y="{y0 + r * size:.1f}" width="{run * size:.1f}" height="{size:.1f}" fill="{pal[ch]}"/>')
            c += run
    return '\n'.join(out)

def write(name, body):
    with open(os.path.join(OUT, name), 'w', encoding='utf-8', newline='\n') as f:
        f.write(body)
    print('wrote', name, len(body) // 1024, 'KB')

GLOW = '''<filter id="glow" x="-50%" y="-50%" width="200%" height="200%">
  <feGaussianBlur stdDeviation="3" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'''
SCAN = '<pattern id="scan" width="4" height="4" patternUnits="userSpaceOnUse"><rect width="4" height="2" fill="#000" opacity=".22"/></pattern>'

# Ammy, 16×28 (same pixel art as the game): long wavy black hair, brown eyes, warm skin, blue hoodie, jeans, white sneakers
_AMMY = ["....KKKKKK......".replace('....KKKKKK......', '.....KKKKKK.....'), "...KKHHHHHHKK...", "..KHHHhhHHHHHK..", ".KHHhHHHHHHhHHK.", ".KHHHHHHHHHHHHK.", "KHHHHSSSSSSHHHHK",
    "KHHHSSSSSSSSHHHK", "KHhHSEWSSEWSHHhK", "KHHHSSSSSSSSHHHK", "KhHHSSSSSSSSHHHK", "KHHHHSSMMSSHHHhK", "KHHhHKSSSSKHHHHK", "KHHHKKKSSKKKHhHK", "KHhKPPPPPPPPKHHK",
    "KHHKPPPPPPPPKhHK", ".KHKPPpPPpPPKHK.", ".KhKPPpPPpPPKHK.", "..KSKPPPPPPKSK..", "...KPPPPPPPPK...", "....KJJJJJJK....", "....KJJjjJJK....",
    "....KJJKKJJK....", "....KJJKKJJK....", "....KJJKKJJK....", "....KJJKKJJK....", "....KJJKKJJK....", "...KBBBKKBBBK...", "...KKKK..KKKK..."]
AMMY = [row if r < 5 else ''.join(('h' if (c + r // 2) % 4 == 0 else 'H') if ch in 'Hh' else ch for c, ch in enumerate(row)) for r, row in enumerate(_AMMY)]
AMMY_PAL = dict(K='#02040a', H='#2a2640', h='#5a527e', S='#d9a070', E='#4a2a12', W='#ffffff', M='#b5485a', P='#1a9bff', p='#0f6fc0', J='#3b5b9a', j='#2c4577', B='#f4f8fd')
# eval monsters, two frames
MON = [["..K....K..", ".KBK..KBK.", ".KBBKKBBK.", "KBBBBBBBBK", "KBWKBBWKBK", "KBBBBBBBBK", "KBKBKBKBBK", "KBBBBBBBBK", ".KKBKKBKK."],
       ["..K....K..", ".KBK..KBK.", ".KBBKKBBK.", "KBBBBBBBBK", "KBKWBBKWBK", "KBBBBBBBBK", "KBBKBKBKBK", "KBBBBBBBBK", "KK.KKBK.KK"]]
mon = lambda col, size, x, y, f=0: pixels(MON[f], {'K': BG, 'B': col, 'W': '#fff'}, size, x, y)

# ───────────────────────── live DSA progress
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

# ───────────────────────── player card
def player_card():
    W, H = 1000, 380
    prog = dsa_progress() or (12, 162)
    pct = max(3, round(100 * prog[0] / prog[1]))
    bars = [("LLMs · RAG · Agents", 92, BLUE, '92'), ("Evals · Guardrails", 88, RED, '88'),
            ("PyTorch · Deep Learning", 84, BLUE, '84'), ("Cybersecurity", 80, RED, '80'),
            ("Backend · APIs", 82, BLUE, '82'), ("C++ · DSA (live)", pct, GOLD, f'{prog[0]}/{prog[1]}')]
    rows = []
    for i, (label, v, col, shown) in enumerate(bars):
        y = 160 + i * 32
        full = 290 if '/' in shown else 330
        rows.append(f'''<text x="420" y="{y}" class="t s">{label}</text>
<rect x="640" y="{y - 13}" width="{full}" height="16" rx="3" fill="#0d1d3d" stroke="{LINE}"/>
<rect x="640" y="{y - 13}" width="{full * v / 100:.0f}" height="16" rx="3" fill="{col}" filter="url(#glow)" class="bar" style="animation-delay:{.3 + i * .2}s"/>
<text x="975" y="{y}" class="t s" text-anchor="end" fill="#fff">{shown}</text>''')
    # the player's own sprite from the character pack (play/chars), embedded as-is and scaled with nearest-neighbor
    import base64
    png = base64.b64encode(open(os.path.join(OUT, 'amisha.png'), 'rb').read()).decode()
    av = f'<image href="data:image/png;base64,{png}" x="{200 - 96}" y="{195 - 118}" width="192" height="192" style="image-rendering:pixelated;image-rendering:crisp-edges"/>'
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Player card: Amisha Sharma, AI Engineer at Capgemini, Bellevue">
<defs>{GLOW}{SCAN}
<radialGradient id="halo"><stop offset="0" stop-color="#0b2a55"/><stop offset="1" stop-color="{BG}"/></radialGradient>
<style>
.t{{font-family:{FONT};fill:{TEXT};font-weight:700}}
.s{{font-size:15px}}
.bar{{transform-box:fill-box;transform-origin:left;animation:fill 1.4s cubic-bezier(.2,.8,.2,1) both}}
@keyframes fill{{from{{transform:scaleX(0)}}to{{transform:scaleX(1)}}}}
.blink{{animation:blink 1s steps(1) infinite}}@keyframes blink{{50%{{opacity:0}}}}
.bob{{animation:bob 2.6s ease-in-out infinite}}@keyframes bob{{50%{{transform:translateY(-6px)}}}}
.ring{{transform-origin:200px 195px;animation:spin 14s linear infinite}}@keyframes spin{{to{{transform:rotate(360deg)}}}}
</style></defs>
<rect width="{W}" height="{H}" rx="18" fill="{BG}"/>
<rect x="8" y="8" width="{W - 16}" height="{H - 16}" rx="14" fill="none" stroke="{BLUE}" stroke-width="2" filter="url(#glow)"/>
<text x="40" y="52" class="t" font-size="18" fill="{BLUE}">◆ SELECT YOUR PLAYER</text>
<text x="{W - 40}" y="52" class="t blink" font-size="18" fill="{RED}" text-anchor="end">PLAYER 1 READY</text>
<g class="ring"><circle cx="200" cy="195" r="126" fill="none" stroke="{RED}" stroke-width="2" stroke-dasharray="6 10" opacity=".8"/></g>
<circle cx="200" cy="195" r="110" fill="url(#halo)" stroke="{BLUE}" stroke-width="3"/>
<g class="bob">{av}</g>
<rect x="150" y="316" width="100" height="24" rx="6" fill="{BLUE}"/><text x="200" y="333" class="t" font-size="12" fill="{BG}" text-anchor="middle">P1 · AMMY</text>
<text x="420" y="98" class="t" font-size="26" fill="#fff">AMMY</text>
<text x="510" y="98" class="t s" fill="{RED}">// Amisha Sharma</text>
<text x="420" y="126" class="t s">CLASS <tspan fill="{BLUE}">AI ENGINEER</tspan><tspan dx="18">GUILD </tspan><tspan fill="{BLUE}">CAPGEMINI</tspan><tspan dx="18">BASE </tspan><tspan fill="{BLUE}">BELLEVUE</tspan></text>
{chr(10).join(rows)}
<text x="420" y="354" class="t" font-size="13" fill="{GOLD}">SPECIAL MOVES: RAG STRIKE · EVAL GATE · PORT SCAN · AES-256 CLOAK</text>
<rect width="{W}" height="{H}" rx="18" fill="url(#scan)"/>
</svg>'''
    write('player-card.svg', svg)

# ───────────────────────── Eval Arena: the five failure modes and how each is tested
def eval_arena():
    W, H = 1000, 400
    bosses = [("HALLUCINATION", ["faithfulness", "LLM-as-judge", "+ citations"]),
              ("RETRIEVAL MISS", ["recall@k · MRR", "golden Q&amp;A sets", "chunking A/B"]),
              ("PROMPT INJECTION", ["red-team suite", "adversarial", "prompts"]),
              ("LATENCY", ["p95 · TTFT", "tokens / sec", "load tests"]),
              ("REGRESSION", ["eval gate in CI", "fail the build", "on any drop"])]
    cards = []
    for i, (name, weapon) in enumerate(bosses):
        col, x, d = MON_COL[name], 20 + i * 192, i * .7
        cx = x + 91
        lines = ''.join(f'<text x="{cx}" y="{300 + k * 20}" class="t" font-size="13" fill="{TEXT}" text-anchor="middle">{w}</text>' for k, w in enumerate(weapon))
        cards.append(f'''<g>
<rect x="{x}" y="70" width="182" height="300" rx="12" fill="{PANEL}" stroke="{col}" stroke-width="2"/>
<text x="{cx}" y="98" class="t" font-size="13" fill="{col}" text-anchor="middle">BOSS {i + 1}</text>
<g class="boss" style="animation-delay:{d}s;transform-origin:{cx}px 150px">{mon(col, 7, cx - 35, 118)}</g>
<text x="{cx}" y="210" class="t" font-size="14" fill="#fff" text-anchor="middle">{name}</text>
<rect x="{x + 16}" y="222" width="150" height="10" rx="3" fill="{LINE}"/>
<rect x="{x + 16}" y="222" width="150" height="10" rx="3" fill="{col}" class="hp" style="animation-delay:{d}s"/>
<g transform="rotate(-12 {cx} 155)"><text x="{cx}" y="160" class="t ko" font-size="18" fill="{GOLD}" text-anchor="middle" filter="url(#glow)" style="animation-delay:{d}s">DEFEATED</text></g>
<text x="{cx}" y="270" class="t" font-size="12" fill="#7f9cc4" text-anchor="middle">WEAPON</text>
{lines}
</g>''')
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Eval Arena: five failure modes every LLM app is tested against, and how">
<defs>{GLOW}{SCAN}<style>
.t{{font-family:{FONT};font-weight:700}}
.hp{{transform-box:fill-box;transform-origin:left;animation:hp 9s ease-in infinite}}
@keyframes hp{{0%,15%{{transform:scaleX(1)}}40%,92%{{transform:scaleX(0)}}100%{{transform:scaleX(1)}}}}
.boss{{animation:boss 9s infinite}}
@keyframes boss{{0%,18%{{transform:none;opacity:1}}21%{{transform:translateX(-4px)}}25%{{transform:translateX(4px)}}29%{{transform:translateX(-3px)}}33%{{transform:translateX(3px)}}40%,92%{{transform:scale(.85);opacity:.25}}100%{{transform:none;opacity:1}}}}
.ko{{opacity:0;animation:ko 9s steps(1) infinite}}@keyframes ko{{42%{{opacity:1}}92%{{opacity:0}}}}
.blink{{animation:blink 1s steps(1) infinite}}@keyframes blink{{50%{{opacity:0}}}}
</style></defs>
<rect width="{W}" height="{H}" rx="18" fill="{BG}"/>
<text x="24" y="46" class="t" font-size="22" fill="{BLUE}" filter="url(#glow)">⚔ EVAL ARENA</text>
<text x="{W - 24}" y="46" class="t blink" font-size="14" fill="{RED}" text-anchor="end">NO SHIP UNTIL ALL BOSSES FALL</text>
{''.join(cards)}
<text x="{W / 2}" y="392" class="t" font-size="12" fill="{BLUE}" text-anchor="middle">evals run on every prompt / model change · humans review the edge cases</text>
<rect width="{W}" height="{H}" rx="18" fill="url(#scan)"/>
</svg>'''
    write('eval-arena.svg', svg)

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    if sys.argv[1:] == ['card']:
        player_card()
    else:
        player_card(); eval_arena()

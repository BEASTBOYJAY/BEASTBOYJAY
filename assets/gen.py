"""Pixel-game profile art. Stdlib only, pure static SVG (GitHub <img> = no JS, no external fonts).

  python assets/gen.py                 -> final SVGs into assets/ (uses WORLD / PALETTE below)
  python assets/gen.py preview <dir>   -> every world x palette + preview.html to compare
"""
import random
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

STATS_MID = 'wide'          # abilities | achievements | wide
STATS_BARS = 'none'       # full | keep | none
WORLD = 'platformer'    # arcade | rpg | platformer
PALETTE = 'pico'    # neon | gameboy | pico

# k=bg p=panel d=dim f=text a/b/c=accents r=ok/green s=skin
PALETTES = {
    'neon':    dict(k='#0b0b14', p='#16162e', d='#34345c', f='#e8e8ff', a='#00f0ff', b='#ff2bd6', c='#ffe600', r='#39ff14', s='#ffb38a'),
    'gameboy': dict(k='#0f380f', p='#0f380f', d='#306230', f='#9bbc0f', a='#9bbc0f', b='#306230', c='#8bac0f', r='#8bac0f', s='#8bac0f'),
    'pico':    dict(k='#000000', p='#1d2b53', d='#5f574f', f='#fff1e8', a='#29adff', b='#ff004d', c='#ffec27', r='#00e436', s='#ffccaa'),
}

FONT = {  # 5x7, rows separated by spaces
    ' ': '..... ..... ..... ..... ..... ..... .....',
    'A': '.###. #...# #...# ##### #...# #...# #...#', 'B': '####. #...# #...# ####. #...# #...# ####.',
    'C': '.###. #...# #.... #.... #.... #...# .###.', 'D': '####. #...# #...# #...# #...# #...# ####.',
    'E': '##### #.... #.... ####. #.... #.... #####', 'F': '##### #.... #.... ####. #.... #.... #....',
    'G': '.###. #...# #.... #.### #...# #...# .####', 'H': '#...# #...# #...# ##### #...# #...# #...#',
    'I': '##### ..#.. ..#.. ..#.. ..#.. ..#.. #####', 'J': '..### ...#. ...#. ...#. #..#. #..#. .##..',
    'K': '#...# #..#. #.#.. ##... #.#.. #..#. #...#', 'L': '#.... #.... #.... #.... #.... #.... #####',
    'M': '#...# ##.## #.#.# #.#.# #...# #...# #...#', 'N': '#...# #...# ##..# #.#.# #..## #...# #...#',
    'O': '.###. #...# #...# #...# #...# #...# .###.', 'P': '####. #...# #...# ####. #.... #.... #....',
    'Q': '.###. #...# #...# #...# #.#.# #..#. .##.#', 'R': '####. #...# #...# ####. #.#.. #..#. #...#',
    'S': '.#### #.... #.... .###. ....# ....# ####.', 'T': '##### ..#.. ..#.. ..#.. ..#.. ..#.. ..#..',
    'U': '#...# #...# #...# #...# #...# #...# .###.', 'V': '#...# #...# #...# #...# #...# .#.#. ..#..',
    'W': '#...# #...# #...# #.#.# #.#.# #.#.# .#.#.', 'X': '#...# #...# .#.#. ..#.. .#.#. #...# #...#',
    'Y': '#...# #...# .#.#. ..#.. ..#.. ..#.. ..#..', 'Z': '##### ....# ...#. ..#.. .#... #.... #####',
    '0': '.###. #...# #..## #.#.# ##..# #...# .###.', '1': '..#.. .##.. ..#.. ..#.. ..#.. ..#.. .###.',
    '2': '.###. #...# ....# ...#. ..#.. .#... #####', '3': '##### ...#. ..#.. ...#. ....# #...# .###.',
    '4': '...#. ..##. .#.#. #..#. ##### ...#. ...#.', '5': '##### #.... ####. ....# ....# #...# .###.',
    '6': '..##. .#... #.... ####. #...# #...# .###.', '7': '##### ....# ...#. ..#.. .#... .#... .#...',
    '8': '.###. #...# #...# .###. #...# #...# .###.', '9': '.###. #...# #...# .#### ....# ...#. .##..',
    '.': '..... ..... ..... ..... ..... .##.. .##..', ',': '..... ..... ..... ..... .##.. .##.. .#...',
    ':': '..... .##.. .##.. ..... .##.. .##.. .....', '/': '....# ....# ...#. ..#.. .#... #.... #....',
    '-': '..... ..... ..... .###. ..... ..... .....', '_': '..... ..... ..... ..... ..... ..... #####',
    '!': '..#.. ..#.. ..#.. ..#.. ..#.. ..... ..#..', '?': '.###. #...# ....# ...#. ..#.. ..... ..#..',
    '@': '.###. #...# #.### #.#.# #.### #.... .####', '+': '..... ..#.. ..#.. ##### ..#.. ..#.. .....',
    '#': '.#.#. .#.#. ##### .#.#. ##### .#.#. .#.#.', '>': '.#... ..#.. ...#. ....# ...#. ..#.. .#...',
    '<': '...#. ..#.. .#... #.... .#... ..#.. ...#.', '·': '..... ..... ..... .##.. .##.. ..... .....',
    '▶': '#.... ##... ###.. ####. ###.. ##... #....', '✔': '..... ....# ...## #.##. ###.. .#... .....',
    '◆': '..#.. .###. ##### ##### .###. ..#.. .....', '∞': '..... ..... .#.#. #.#.# .#.#. ..... .....',
    '🏆': '##### ##### .###. ..#.. ..#.. .###. .....',
    '☕': '.#.#. #.#.. ..... ####. ####. ####. .##..', '♪': '..##. ..#.# ..#.. ..#.. .##.. ###.. .#...',
}

# --- sprites (one char per pixel, char = palette class, '.' = transparent) ---
HERO = ['....dddddd....', '...dddddddd...', '...ddssssdd...', '...ssksskss...', '...ssssssss...',
        '....ssssss....', '...bbbbbbbb...', '..bbbbbbbbbb..', '.bbbbbbbbbbbb.', '.bbaaaaaaaabb.',
        '.bsaaaaaaaasb.', '.bsaaaaaaaasb.', '..ffffffffff..', '..bbbbbbbbbb..', '..ddd....ddd..',
        '..ddd....ddd..', '..ddd....ddd..', '.ffff....ffff.']
SHIP = ['..ff..........', '..ffa.........', '..aaaf........', '..aaaaff......', '.aaaaaaafbbb..',
        'aaaaaaaaafffbb', '.aaaaaaafbbb..', '..aaaaff......', '..aaaf........', '..ffa.........', '..ff..........']
FLAME = (['..c', 'bcc', '..c'], ['.bc', 'bbc', '.bc'])
_BUG = ['...b...b...', '....b.b....', '....aaa....', '{0}', '..bbbcbbb..', '{1}', '..bbbcbbb..', '{1}', '....bbb....']
BUG = ([r.format('.b.bbbbb.b.', '.b.bbcbb.b.') for r in _BUG], [r.format('b..bbbbb..b', 'b..bbcbb..b') for r in _BUG])
BOOM = ['c...b...c', '.c..c..c.', '...c.c...', 'bc.....cb', '...c.c...', '.c..c..c.', 'c...b...c']
_RUN = ['....ddddd...', '...dddddddd.', '...ddsssk...', '...dsssss...', '....ssss....', '...bbbbbb...',
        '..bbbbbbbs..', '..bbbbbb....', '..sbbbbb....', '...bbbbb....', '...dd.dd....']
RUN = (_RUN + ['..dd...dd...', '.dd.....dd..', 'ff.......ff.'], _RUN + ['....ddd.....', '....dd......', '....fff.....'])
TORCH = ['.ddd.', '..d..', '..d..', '..d..']
TFLAME = (['..c..', '.cc..', '.cbc.', 'cbbbc', '.cbc.'], ['..c..', '..cc.', '.cbc.', 'cbbbc', '.cbc.'])
MOON = ['..cccc..', '.ccdccc.', 'cccccccc', 'ccccccdc', 'cdcccccc', 'cccccccc', '.cccccc.', '..cccc..']
CLOUD = ['....dddd........', '..dddddddd......', '.dddddddddddd...', 'dddddddddddddddd', '.dddddddddddddd.']

BASE_CSS = (
    '@keyframes flip{0%{opacity:1}50%{opacity:0}}'
    '@keyframes scroll{to{transform:translateX(-1200px)}}'
    '.blink{animation:flip 1.2s steps(1) infinite}'
    '.fa,.fb{animation:flip .6s steps(1) infinite}.fb{opacity:0;animation-delay:-.3s}'
    '.scroll{animation:scroll 60s linear infinite}'
    '@media (prefers-reduced-motion:reduce){*{animation:none!important}}'
)
SCAN = ('<pattern id="sl" width="4" height="4" patternUnits="userSpaceOnUse">'
        '<rect width="4" height="2" fill="#000" fill-opacity=".25"/></pattern>')

P = PALETTES[PALETTE]
USED = set()


def runs(rows):
    """{char: svg path d} with horizontal runs merged."""
    assert len({len(r) for r in rows}) == 1, f'ragged sprite: {rows}'
    out = {}
    for y, row in enumerate(rows):
        x = 0
        while x < len(row):
            c, n = row[x], 1
            while x + n < len(row) and row[x + n] == c:
                n += 1
            if c != '.':
                out.setdefault(c, []).append(f'M{x} {y}h{n}v1h-{n}z')
            x += n
    return {c: ''.join(d) for c, d in out.items()}


def g(cls, inner, style=''):
    """Wrapper group: CSS transforms must never sit on an element that has a transform attribute."""
    return f'<g class="{cls}"' + (f' style="{style}"' if style else '') + f'>{inner}</g>'


def sprite(rows, x, y, sc=1, anim=None):
    anim = anim or {}
    body = ''.join(f'<path class="{c + " " + anim[c] if c in anim else c}" d="{d}"/>' for c, d in runs(rows).items())
    return f'<g transform="translate({x} {y}) scale({sc})">{body}</g>'


def text(s, x, y, sc=2, cls='f', anchor='start'):
    s = s.upper()
    missing = set(s) - FONT.keys()
    assert not missing, f'no glyph for {missing}'
    USED.update(s)
    w = (len(s) * 6 - 1) * sc
    x = round(x - {'start': 0, 'middle': w / 2, 'end': w}[anchor])
    uses = ''.join(f'<use href="#g{ord(c)}" x="{i * 6}"/>' for i, c in enumerate(s) if c != ' ')
    return f'<g class="{cls}" transform="translate({x} {y}) scale({sc})">{uses}</g>'


def title(s, x, y, sc, cls, shadow, anchor='start'):
    o = sc // 2
    return text(s, x + o, y + o, sc, shadow, anchor) + text(s, x, y, sc, cls, anchor)


def svg(w, h, body, label, css='', defs=''):
    glyphs = ''.join(f'<path id="g{ord(c)}" d="{runs(FONT[c].split()).get("#", "")}"/>' for c in sorted(USED) if c != ' ')
    USED.clear()
    pal = ''.join(f'.{k}{{fill:{v}}}.s{k}{{stroke:{v}}}' for k, v in P.items())
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'role="img" aria-label="{label}" shape-rendering="crispEdges"><title>{label}</title>'
            f'<style>{pal}{BASE_CSS}{css}</style><defs>{glyphs}{SCAN}{defs}</defs>'
            f'<rect width="{w}" height="{h}" class="k"/>{body}'
            f'<rect width="{w}" height="{h}" fill="url(#sl)"/>'
            f'<rect x="2" y="2" width="{w - 4}" height="{h - 4}" fill="none" class="sd" stroke-width="4"/></svg>')


def looped(pts, make, w=1200):
    """Draw pts twice (x and x+w) so a -w translate loops seamlessly."""
    return ''.join(make(x + o, y) for x, y in pts for o in (0, w))


# ---------------------------------------------------------------- heroes (1200x420)
NAME_ALT = 'Jay Sinha — AI Engineer · FullStack Developer · Founding Engineer @ Jouleworx'


def hero_arcade():
    rnd = random.Random(1)
    b = ''
    for n, size, cls, dur in ((70, 2, 'd', 90), (40, 3, 'f', 45), (16, 4, 'a', 20)):
        pts = [(rnd.randrange(0, 1200, 4), rnd.randrange(52, 412, 4)) for _ in range(n)]
        stars = looped(pts, lambda x, y: f'<rect x="{x}" y="{y}" width="{size}" height="{size}"/>')
        b += g('scroll', f'<g class="{cls}" opacity="{.5 if cls == "f" else 1}">{stars}</g>', f'animation-duration:{dur}s')
    b += text('1UP', 40, 24, 3, 'b') + text('000000', 112, 24, 3, 'f')
    b += text('HI-SCORE ∞', 600, 24, 3, 'c', 'middle') + text('CREDIT 01', 1160, 24, 3, 'f', 'end')
    b += title('JAY SINHA', 64, 84, 10, 'a', 'b')
    b += text('AI ENGINEER · FULLSTACK DEV', 66, 180, 3, 'f')
    b += text('FOUNDING ENGINEER @ JOULEWORX', 66, 212, 3, 'c')
    b += text('ENGINEER. RESEARCHER. BUILDER.', 66, 244, 2, 'b')
    # bug swarm, marching; bottom-left bug is the one getting shot
    swarm = ''
    for j, cls in enumerate('bcra'):
        for i in range(5):
            x, y = 820 + i * 68, 120 + j * 48
            bug = g('fa', sprite([r.replace('b', cls) for r in BUG[0]], x, y, 4)) + \
                g('fb', sprite([r.replace('b', cls) for r in BUG[1]], x, y, 4))
            swarm += g('tgt', bug) if (i, j) == (0, 3) else bug
    swarm += g('boom', sprite(BOOM, 820, 266, 5))
    b += g('march', swarm)
    ship = sprite(SHIP, 60, 264, 4) + g('fa', sprite(FLAME[0], 48, 280, 4)) + g('fb', sprite(FLAME[1], 48, 280, 4))
    b += g('shot', '<rect x="124" y="284" width="24" height="4" class="c"/>') + g('bob', ship)
    b += g('blink', text('INSERT COIN', 600, 372, 3, 'c', 'middle'))
    css = ('@keyframes march{50%{transform:translateX(-16px)}}.march{animation:march 2.4s steps(1) infinite}'
           '@keyframes bob{50%{transform:translateY(-4px)}}.bob{animation:bob 1.2s steps(1) infinite}'
           '@keyframes shot{0%{transform:translateX(0);opacity:1}70%{transform:translateX(668px);opacity:1}'
           '70.1%,100%{transform:translateX(668px);opacity:0}}.shot{animation:shot 1.2s linear infinite}'
           '@keyframes boom{0%,69.9%{opacity:0}70%,92%{opacity:1}92.1%,100%{opacity:0}}.boom{opacity:0;animation:boom 1.2s linear infinite}'
           '@keyframes tgt{0%,69.9%{opacity:1}70%,100%{opacity:0}}.tgt{animation:tgt 1.2s linear infinite}')
    return svg(1200, 420, b, NAME_ALT, css)


def ridge(rnd, base, step=20):
    h, half = base, []
    for _ in range(1200 // step // 2):
        h = max(base - 60, min(base + 40, h + rnd.choice((-8, 0, 0, 8, 16, -16))))
        half.append(h)
    cols = half + half[::-1]  # mirrored = periodic, loops without a seam
    d = 'M0 420' + ''.join(f'V{c}h{step}' for c in cols) + 'V420Z'
    return f'<path d="{d}"/><path transform="translate(1200 0)" d="{d}"/>'


def hero_rpg():
    rnd = random.Random(2)
    b = ''
    for _ in range(90):
        x, y, sz = rnd.randrange(0, 1200, 4), rnd.randrange(40, 300, 4), rnd.choice((2, 2, 4))
        star = f'<rect x="{x}" y="{y}" width="{sz}" height="{sz}" class="f"/>'
        b += g('tw', star, f'animation-delay:-{rnd.random() * 3:.2f}s') if rnd.random() < .35 else star
    b += sprite(MOON, 1060, 40, 6)
    b += g('scroll', f'<g class="d" opacity=".35">{ridge(rnd, 290)}</g>', 'animation-duration:160s')
    b += g('scroll', f'<g class="d" opacity=".75">{ridge(rnd, 350)}</g>', 'animation-duration:80s')
    # cliff + hero
    b += '<rect x="100" y="300" width="200" height="120" class="p"/><rect x="100" y="300" width="200" height="6" class="r"/>'
    b += ''.join(f'<rect x="{x}" y="{y}" width="8" height="4" class="d"/>' for x, y in ((120, 330), (180, 352), (244, 324), (150, 390), (260, 380)))
    b += sprite(HERO, 150, 174, 7, {'a': 'glow'})
    b += title('JAY SINHA', 600, 36, 10, 'c', 'b', 'middle')
    b += text('LV.99 · AI ENGINEER · FULLSTACK DEV', 600, 126, 3, 'f', 'middle')
    b += text('FOUNDING ENGINEER @ JOULEWORX', 600, 160, 2, 'a', 'middle')
    # menu window
    b += ('<rect x="722" y="198" width="386" height="156" class="p sf" stroke-width="4"/>'
          '<rect x="730" y="206" width="370" height="140" fill="none" class="sd" stroke-width="2"/>')
    for i, item in enumerate(('NEW GAME', 'CONTINUE', 'OPTIONS')):
        b += text(item, 790, 224 + i * 44, 4, 'f')
    b += g('mc', text('▶', 752, 224, 4, 'c'))
    for tx in (668, 1126):
        b += sprite(TORCH, tx, 250, 6) + g('fa', sprite(TFLAME[0], tx, 220, 6)) + g('fb', sprite(TFLAME[1], tx, 220, 6))
    b += g('blink', text('PRESS START', 600, 384, 3, 'f', 'middle'))
    css = ('.tw{animation:flip 2.4s steps(1) infinite}'
           '@keyframes glow{50%{opacity:.6}}.glow{animation:glow 1.6s steps(1) infinite}'
           '@keyframes mc{33.33%{transform:translateY(44px)}66.67%{transform:translateY(88px)}}'
           '.mc{animation:mc 4.5s steps(1) infinite}')
    return svg(1200, 420, b, NAME_ALT, css)


def hero_platformer(mobile=False):
    # mobile: 480 wide, name stacked, the world (same 1200px loop, just cropped) shifted down by dy
    W, H, dy, rx = (480, 520, 100, 100) if mobile else (1200, 420, 0, 260)
    rnd = random.Random(3)
    b = ''
    clouds = [(rnd.randrange(0, 1200, 4), rnd.randrange(40, 240, 4)) for _ in range(5)]
    b += g('scroll', f'<g opacity=".6">{looped(clouds, lambda x, y: sprite(CLOUD, x, y, 6))}</g>', 'animation-duration:120s')
    if mobile:
        b += text('SCORE 015000', 24, 20, 2, 'f') + text('◆X15', 456, 20, 2, 'c', 'end')
        b += title('JAY', 240, 52, 10, 'a', 'b', 'middle') + title('SINHA', 240, 136, 10, 'a', 'b', 'middle')
        b += text('AI ENGINEER', 240, 226, 3, 'f', 'middle') + text('FULLSTACK DEV', 240, 254, 3, 'f', 'middle')
    else:
        b += text('SCORE 015000', 40, 24, 3, 'f') + text('◆X15', 420, 24, 3, 'c')
        b += text('WORLD 1-1', 700, 24, 3, 'f') + text('TIME ∞', 1160, 24, 3, 'f', 'end')
        b += title('JAY SINHA', 600, 70, 10, 'a', 'b', 'middle')
        b += text('AI ENGINEER · FULLSTACK DEV', 600, 156, 3, 'f', 'middle')
    # the world: everything here scrolls 1200px per 12s (100px/s)
    world = ('<rect x="0" y="356" width="2400" height="8" class="r"/>'
             '<rect x="0" y="364" width="2400" height="56" fill="url(#brick)"/>')
    blocks = [(140, 'PY'), (188, 'RAG'), (236, 'LLM'), (560, 'CV'), (940, 'NLP'), (988, 'GPU')]
    world += looped(blocks, lambda x, lbl: f'<rect x="{x + 2}" y="192" width="44" height="44" class="p sc" stroke-width="4"/>'
                    + text(lbl, x + 24, 207, 2, 'c', 'middle'))
    world += looped([(690, 0)], lambda x, _: f'<rect x="{x + 71}" y="300" width="8" height="56" class="d"/>'
                    f'<rect x="{x + 2}" y="274" width="146" height="30" class="p sc" stroke-width="4"/>'
                    + text('JOULEWORX >', x + 75, 282, 2, 'c', 'middle'))
    css = ''
    for i, x0 in enumerate((330, 370, 410, 620, 1060, 1100)):
        hit = ((x0 - rx - 20) / 100) % 12      # seconds until this token reaches the runner
        p1, p2 = hit / 12 * 100, (hit + 3) / 12 * 100
        kf = (f'0%{{opacity:1}}{p1:.3f}%{{opacity:0}}{p2:.3f}%{{opacity:1}}' if p2 <= 100 else
              f'0%{{opacity:0}}{p2 - 100:.3f}%{{opacity:1}}{p1:.3f}%{{opacity:0}}')
        css += f'@keyframes tk{i}{{{kf}}}.tk{i}{{animation:tk{i} 12s steps(1) infinite}}'
        world += looped([(x0, 0)], lambda x, _: g(f'tk{i}', g('spin', text('◆', x, 300, 4, 'c'))))
    b += (f'<g transform="translate(0 {dy})">' + g('scroll', world, 'animation-duration:12s')
          + g('jump', g('fa', sprite(RUN[0], rx, 286, 5)) + g('fb', sprite(RUN[1], rx, 286, 5))) + '</g>')
    brick = ('<pattern id="brick" width="32" height="32" patternUnits="userSpaceOnUse">'
             '<rect width="32" height="32" class="p"/><rect y="14" width="32" height="2" class="d"/>'
             '<rect y="30" width="32" height="2" class="d"/><rect x="16" width="2" height="14" class="d"/>'
             '<rect x="4" y="16" width="2" height="14" class="d"/></pattern>')
    css += ('@keyframes jump{0%,60%,100%{transform:translateY(0)}70%,78%{transform:translateY(-46px)}88%{transform:translateY(0)}}'
            '.jump{animation:jump 2.4s infinite}'
            '@keyframes spin{50%{transform:scaleX(.2)}}.spin{animation:spin .8s steps(2) infinite;transform-box:fill-box;transform-origin:center}')
    return svg(W, H, b, NAME_ALT, css, brick)


# ---------------------------------------------------------------- stats panel (1200x600)
ABILITIES = [('◆', 'CV', 'EYES OF THE MACHINE', 'a'), ('◆', 'NLP', 'SPEAKS FLUENT TOKEN', 'b'),
             ('◆', 'GENAI', 'SUMMONS NEW CONTENT', 'c'), ('◆', 'RAG', 'RECALLS ANY SCROLL', 'r'),
             ('◆', 'AGENTS', 'AUTOPILOT MINIONS', 'a'), ('◆', 'FULLSTACK', 'BUILDS THE WHOLE THING', 'b'),
             ('◆', 'DEVOPS', 'SHIPS IT TO PROD', 'c')]
ACHIEVEMENTS = [('🏆', 'TRIPLE INTERN', '3 AI INTERNSHIPS CLEARED', 'c'), ('🏆', 'BUILDER', '15+ PROJECTS BUILT', 'c'),
                ('🏆', 'PROD DEPLOY', 'AGENTS LIVE IN PROD', 'c'), ('🏆', 'FROM SCRATCH', 'TRAINED A GPT IN PYTORCH', 'c'),
                ('🏆', 'PAPER TO PROD', 'RESEARCH INTO REAL CODE', 'c'), ('🏆', 'FOUNDER MODE', 'FOUNDING ENGINEER', 'c')]
BARS = {'full': [('HP', 1, 'r', 'MAX'), ('MP', 1, 'a', 'MAX'), ('XP', 1, 'c', '15+')],
        'keep': [('HP', 1, 'r', 'MAX'), ('MP', .85, 'a', '85'), ('XP', .62, 'c', '15+')],
        'none': [('STATUS', 'DEEP WORK', 'r'), ('QUEST', 'SHIP AI AGENTS', 'a'), ('BASE', 'INDIA', 'c')]}
ITEMS = [('PY', 'PYTHON - MAIN WEAPON'), ('TORCH', 'PYTORCH +10 TENSOR DMG'), ('TF', 'TENSORFLOW - OLD RELIABLE'),
         ('HF', 'HUGGING FACE - MODEL CHEST'), ('LC', 'LANGCHAIN - AGENT SUMMON'), ('FAPI', 'FASTAPI - SPEED BOOTS'),
         ('NEXT', 'NEXT.JS - VIBE-CODED ARMOR'), ('TS', 'TYPESCRIPT - TYPE SHIELD'), ('PG', 'POSTGRES - DATA VAULT'),
         ('DCKR', 'DOCKER - PORTABLE CASTLE'), ('AWS', 'AWS - CLOUD ISLAND'), ('GCP', 'GCP - SKY FORTRESS'),
         ('FLTR', 'FLUTTER - MOBILE SPELL'), ('REDIS', 'REDIS - QUICK CACHE POUCH'), ('KAFKA', 'KAFKA - EVENT STREAM WAND')]
QUESTS = [('✔', '2024', 'WYR.AI', 'AI ENGINEER INTERN', 'REAL-TIME OBJECT DETECTION'),
          ('✔', '2025', 'MAGURE INC.', 'AI RESEARCH INTERN', 'ANPR · MULTI-CAM TRACKING · RAG'),
          ('✔', '2026', 'JOULEWORX', 'TECH GENERALIST INTERN', 'LLM AGENTS IN PROD · CI/CD · GCP'),
          ('▶', 'NOW', 'JOULEWORX', 'FOUNDING ENGINEER', 'SHIPPING THE FIRST MVP')]


def window(x, y, w, h, label):
    tw = (len(label) * 6 - 1) * 3
    return (f'<rect x="{x + 2}" y="{y + 2}" width="{w - 4}" height="{h - 4}" class="p sf" stroke-width="4"/>'
            f'<rect x="{x + 10}" y="{y + 10}" width="{w - 20}" height="{h - 20}" fill="none" class="sd" stroke-width="2"/>'
            f'<rect x="{x + 20}" y="{y - 12}" width="{tw + 20}" height="25" class="k sf" stroke-width="4"/>'
            + text(label, x + 30, y - 10, 3, 'c'))


def bar(x, y, w, frac, cls):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="14" class="k sd" stroke-width="2"/>'
            f'<rect x="{x + 3}" y="{y + 3}" width="{round((w - 6) * frac)}" height="8" class="{cls}"/>'
            f'<rect x="{x + 3}" y="{y + 3}" width="{w - 6}" height="8" fill="url(#tick)"/>')


def hero_card(wide, bars):
    b = window(30, 80, 570 if wide else 390, 300, 'HERO')
    if wide:  # bigger portrait + text, buffs move to the right of the bars
        b += '<rect x="50" y="104" width="132" height="168" class="k sd" stroke-width="2"/>' + sprite(HERO, 60, 116, 8)
        b += text('JAY SINHA', 202, 110, 4, 'f') + text('AI ENGINEER', 202, 150, 3, 'c') + text('FULLSTACK DEV', 202, 178, 3, 'c')
        b += text('LV 99', 202, 214, 3, 'a') + text('GUILD: JOULEWORX', 202, 242, 3, 'f')
        y0, bw, buffs = 290, 190, ((350, 290), (350, 314))  # buffs end at x=578, inside the 590 border
    else:
        b += '<rect x="50" y="104" width="104" height="136" class="k sd" stroke-width="2"/>' + sprite(HERO, 60, 118, 6)
        b += text('JAY SINHA', 170, 110, 3, 'f') + text('AI ENGINEER', 170, 142, 2, 'c') + text('FULLSTACK DEV', 170, 164, 2, 'c')
        b += text('LV 99', 170, 192, 2, 'a') + text('GUILD: JOULEWORX', 170, 214, 2, 'f')
        y0, bw, buffs = 250, 220, ((50, 326), (50, 348))
    for i, row in enumerate(BARS[bars]):
        y = y0 + i * 24
        if bars == 'none':
            lbl, val, cls = row
            b += text(lbl + ':', 50, y, 2, 'f') + text(val, 50 + (len(lbl) + 2) * 12, y, 2, cls)
        else:
            lbl, frac, cls, val = row
            b += text(lbl, 50, y, 2, 'f') + bar(90, y, bw, frac, cls) + text(val, 102 + bw, y, 2, cls)
    b += text('☕ BLACK COFFEE X2', *buffs[0], 2, 'b') + text('♪ LO-FI + SYNTHWAVE', *buffs[1], 2, 'b')
    return b


def middle(mid):
    if mid == 'wide':
        return ''
    rows = ABILITIES if mid == 'abilities' else ACHIEVEMENTS
    b = window(440, 80, 360, 300, mid.upper())
    step = 266 // len(rows)
    for r, (icon, head, sub, cls) in enumerate(rows):
        y = 104 + r * step
        assert len(sub) <= 24, sub
        b += g('seg', text(icon, 460, y, 2, cls) + text(head, 484, y, 2, cls) + g('dim', text(sub, 484, y + 18, 2, 'f')),
               f'animation-delay:{r * .25:.2f}s')
    return b


def inventory(wx, ww, sw, dsc, cols=5):
    """Cursor walks the grid; the description line follows it. Window grows with the row count."""
    n, per = len(ITEMS), 1.5
    desc_y = 106 + -(-n // cols) * 66 + 26
    b = window(wx, 80, ww, desc_y - 30, 'INVENTORY')
    x0 = wx + (ww - (cols * (sw + 4) - 4)) // 2
    kf = ''
    for i, (lbl, desc) in enumerate(ITEMS):
        x, y = x0 + i % cols * (sw + 4), 106 + i // cols * 66
        b += f'<rect x="{x}" y="{y}" width="{sw}" height="62" class="k sd" stroke-width="2"/>' + text(lbl, x + sw // 2, y + 24, 2, 'abcr'[i % 4], 'middle')
        kf += f'{i * 100 / n:.3f}%{{transform:translate({x - x0}px,{y - 106}px)}}'
        assert len(desc) <= 26, desc
        b += g('dsc', text(desc, wx + 20, desc_y, dsc, 'f'), f'animation-delay:{i * per - n * per:.1f}s' + (';opacity:1' if i == 0 else ''))
    b += g('cur', f'<rect x="{x0 - 2}" y="104" width="{sw + 4}" height="66" fill="none" class="sc" stroke-width="4"/>')
    css = (f'@keyframes cur{{{kf}}}.cur{{animation:cur {n * per}s steps(1) infinite}}'
           f'@keyframes show{{0%{{opacity:1}}{100 / n:.3f}%{{opacity:0}}}}.dsc{{opacity:0;animation:show {n * per}s steps(1) infinite}}')
    return b, css


def stats(mid=None, bars=None):
    mid, bars = mid or STATS_MID, bars or STATS_BARS
    wide = mid == 'wide'
    b = text('PLAYER STATUS', 40, 26, 4, 'a') + text('SAVE 01 · BEASTBOYJAY', 1160, 33, 2, 'b', 'end')
    b += hero_card(wide, bars) + middle(mid)
    inv, css = inventory(620, 550, 100, 3) if wide else inventory(820, 350, 62, 2)
    b += inv
    # quest log
    b += window(30, 410, 1140, 170, 'QUEST LOG')
    for i, (icon, year, org, role, desc) in enumerate(QUESTS):
        y, cls = 440 + i * 34, 'a' if icon == '▶' else 'f'
        b += g('blink', text(icon, 50, y, 2, 'c')) if icon == '▶' else text(icon, 50, y, 2, 'r')
        b += text(year, 80, y, 2, cls) + text(org, 170, y, 2, cls) + text(role, 390, y, 2, cls) + (text(desc, 680, y, 2, 'c') if cls == 'a' else g('dim', text(desc, 680, y, 2, 'f')))
        if icon == '▶':
            b += g('blink', text('_', 680 + len(desc) * 12 + 6, y, 2, 'a'))
    css += STATS_CSS
    return svg(1200, 600, b, STATS_ALT, css, TICK)


TICK = ('<pattern id="tick" width="8" height="8" patternUnits="userSpaceOnUse">'
        '<rect x="6" width="2" height="8" class="k"/></pattern>')
STATS_CSS = '.dim{opacity:.55}@keyframes pop{from{opacity:0}}.seg{animation:pop .2s steps(1) backwards}'
STATS_ALT = 'Player stats: hero card, inventory (tech stack) and quest log (work history)'


def stats_mobile():
    """480 wide, everything stacked: hero card, 3-column inventory, 2-line quest entries."""
    b = text('PLAYER STATUS', 240, 26, 4, 'a', 'middle')
    b += f'<g transform="translate(15 0)">{hero_card(False, STATS_BARS)}</g>'   # narrow card (30..420) centred
    inv, css = inventory(45, 390, 100, 2, cols=3)                               # window 80..512
    b += f'<g transform="translate(0 330)">{inv}</g>'                           # -> 410..842
    qy = 872
    b += window(45, qy, 390, 30 + len(QUESTS) * 52 + 6, 'QUEST LOG')
    for i, (icon, year, org, role, _) in enumerate(QUESTS):
        y, active = qy + 30 + i * 52, icon == '▶'
        b += g('blink', text(icon, 65, y, 2, 'c')) if active else text(icon, 65, y, 2, 'r')
        b += text(f'{year} · {org}', 95, y, 2, 'a' if active else 'f')
        b += text(role, 95, y + 20, 2, 'c') if active else g('dim', text(role, 95, y + 20, 2, 'f'))
        if active:
            b += g('blink', text('_', 95 + len(role) * 12 + 6, y + 20, 2, 'a'))
    return svg(480, qy + 30 + len(QUESTS) * 52 + 36, b, STATS_ALT, css + STATS_CSS, TICK)


# ---------------------------------------------------------------- section headers + buttons
def continue_hdr(w=1200):
    sc = 6 if w > 600 else 5
    cw = (9 * 6 - 1) * sc                      # width of 'CONTINUE?'
    x = (w - cw - 11 * sc) // 2
    b = text('CONTINUE?', x, 22, sc, 'f')
    for k in range(10):
        b += g('cd', text(str(9 - k), x + cw + 6 * sc, 22, sc, 'c'), f'animation-delay:{k - 10}s' + (';opacity:1' if k == 0 else ''))
    b += g('blink', text('PRESS A BUTTON BELOW', w // 2, 74, 2, 'a', 'middle'))
    css = '@keyframes cd{0%{opacity:1}10%{opacity:0}}.cd{opacity:0;animation:cd 10s steps(1) infinite}'
    return svg(w, 100, b, 'continue? — reach me', css)


def activity_hdr(w=1200):
    sc = 6 if w > 600 else 4
    b = text('BONUS STAGE', w // 2, 16, 3, 'c', 'middle') + title('GITHUB ACTIVITY', w // 2, 46, sc, 'a', 'b', 'middle')
    return svg(w, 100, b, 'github activity')


LINKS = [('linkedin', 'IN', 'LINKEDIN'), ('email', '@', 'EMAIL'), ('portfolio', '◆', 'PORTFOLIO'),
         ('blog', '#', 'BLOG'), ('x', 'X', 'X'), ('reddit', 'R', 'REDDIT')]


def button(key, label, mobile=False):
    if mobile:  # 112x48 so three fit in one row on a ~360px phone
        label = 'SITE' if label == 'PORTFOLIO' else label
        return svg(112, 48, text(label, 56, 17, 2, 'a', 'middle'), label.lower())
    b = ('<rect x="12" y="10" width="28" height="28" class="a"/>' + text(key, 26, 17, 2, 'k', 'middle')
         + text(label, 52, 17, 2, 'f'))
    return svg(180, 48, b, label.lower())


# ---------------------------------------------------------------- output
HEROES = {'arcade': hero_arcade, 'rpg': hero_rpg, 'platformer': hero_platformer}


def write(path, content):
    ET.fromstring(content)  # well-formed or die
    assert 'href="http' not in content and 'url(http' not in content, f'{path}: external ref'
    Path(path).write_text(content, encoding='utf-8')


def build(out, pal, suffix=''):
    global P
    P = PALETTES[pal]
    write(out / f'stats{suffix}.svg', stats())
    write(out / f'continue{suffix}.svg', continue_hdr())
    write(out / f'activity{suffix}.svg', activity_hdr())
    # -m = phone versions, picked by <picture> in the README below 600px
    write(out / f'stats-m{suffix}.svg', stats_mobile())
    write(out / f'continue-m{suffix}.svg', continue_hdr(480))
    write(out / f'activity-m{suffix}.svg', activity_hdr(480))
    for name, key, label in LINKS:
        write(out / f'btn-{name}{suffix}.svg', button(key, label))
        write(out / f'btn-{name}-m{suffix}.svg', button(key, label, mobile=True))


def preview(out):
    global P
    out.mkdir(parents=True, exist_ok=True)
    html = ['<!doctype html><meta charset="utf-8"><title>pixel profile preview</title><style>'
            'body{background:#0d1117;color:#e6edf3;font:14px monospace;margin:24px}img{width:100%;display:block}'
            '.g{display:grid;grid-template-columns:repeat(3,1fr);gap:16px;margin-bottom:24px}p{margin:4px 0}'
            '.btns img{width:auto;height:40px;display:inline-block;margin:2px}</style>'
            '<h2>HERO: rows = world, columns = palette</h2><div class="g">']
    for world, fn in HEROES.items():
        for pal in PALETTES:
            P = PALETTES[pal]
            write(out / f'hero-{world}-{pal}.svg', fn())
            html.append(f'<div><p>{world} · {pal}</p><img src="hero-{world}-{pal}.svg"></div>')
    html.append('</div><h2>STATS / HEADERS / BUTTONS per palette</h2><div class="g">')
    for pal in PALETTES:
        build(out, pal, f'-{pal}')
        btns = ''.join(f'<img src="btn-{n}-{pal}.svg">' for n, _, _ in LINKS)
        html.append(f'<div><p>{pal}</p><img src="stats-{pal}.svg"><br><img src="continue-{pal}.svg">'
                    f'<p class="btns">{btns}</p><img src="activity-{pal}.svg"></div>')
    html.append('</div>')
    (out / 'preview.html').write_text(''.join(html), encoding='utf-8')
    print(out / 'preview.html')


if __name__ == '__main__':
    here = Path(__file__).parent
    if sys.argv[1:2] == ['preview']:
        preview(Path(sys.argv[2]))
    elif sys.argv[1:2] == ['stats']:  # compare stats-panel layouts in the chosen palette
        out = Path(sys.argv[2])
        out.mkdir(parents=True, exist_ok=True)
        cells = ''
        for m in ('abilities', 'achievements', 'wide'):
            for bb in BARS:
                write(out / f'stats-{m}-{bb}.svg', stats(m, bb))
                cells += f'<div><p>{m} · bars: {bb}</p><img src="stats-{m}-{bb}.svg"></div>'
        (out / 'stats.html').write_text('<!doctype html><meta charset="utf-8"><style>body{background:#0d1117;color:#e6edf3;'
                                        'font:14px monospace;margin:24px}img{width:100%}.g{display:grid;grid-template-columns:'
                                        'repeat(3,1fr);gap:16px}</style><h2>rows = middle column, columns = HP/MP/XP bars</h2>'
                                        f'<div class="g">{cells}</div>', encoding='utf-8')
        print(out / 'stats.html')
    else:
        P = PALETTES[PALETTE]
        write(here / 'hero.svg', HEROES[WORLD]())
        if WORLD == 'platformer':  # ponytail: only the platformer has a phone layout; add one per world if you switch
            write(here / 'hero-m.svg', hero_platformer(mobile=True))
        build(here, PALETTE)
        print('wrote', WORLD, PALETTE)

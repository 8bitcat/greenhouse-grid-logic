# -*- coding: utf-8 -*-
"""Bokstäver med accenter för spelets 15 språk (en sv de fr es it pt nl nb da fi pl tr id cs) och några skiljetecken.
Läggs på efter font_*_data.accents (fonts.load). Versalhöjd, baslinje och radhöjd ändras inte: accenterna ligger i
de två raderna ovanför versaltoppen (stora typsnittet trycker ihop versalen 1 px, som Ä Ö Ü É redan gör) och
svansarna (ç ş ą ę) i raderna under baslinjen.

Tecknen i EXTRA läggs sist i remsan, så att de gamla tecknens platser i remsan inte flyttas."""

EXTRA = ('ÀÁÂÃÆÇÈÊËÌÍÎÏÑÒÓÔÕØŒÙÚÛÝŸĄĆĘŁŃŚŹŻĞİŞČĎĚŇŘŠŤŮŽ'
         'àáâãæçèêëìíîïñòóôõøœùúûýÿßąćęłńśźżğışčďěňřšťůž'
         '¿¡„“”‚‘’—·€')

# accentformer per typsnitt: (versal, gemen). Varje form = rader.
ACC = {
    'font_small': {
        'acute': ['..#', '.#.'], 'grave': ['#..', '.#.'], 'circ': ['.#.', '#.#'], 'caron': ['#.#', '.#.'],
        'tilde': ['.##', '##.'], 'diaer': ['#.#'], 'dot': ['#'], 'breve': ['#.#', '.##'], 'ring': ['.#.', '#.#'],
    },
    'font_med': {
        'acute': ['..#', '.#.'], 'grave': ['#..', '.#.'], 'circ': ['.#.', '#.#'], 'caron': ['#.#', '.#.'],
        'tilde': ['.#.#', '#.#.'], 'diaer': ['#.#'], 'dot': ['#'], 'breve': ['#..#', '.##.'], 'ring': ['.#.', '#.#'],
    },
    'font_big': {
        'acute': ['..##', '.##.'], 'grave': ['##..', '.##.'], 'circ': ['.###.', '##.##'], 'caron': ['##.##', '.###.'],
        'tilde': ['.##..#', '#..##.'], 'diaer': ['##.##', '##.##'], 'dot': ['##', '##'], 'breve': ['#....#', '.####.'],
        'ring': ['.##.', '#..#'],
    },
}
# svansar under baslinjen
TAIL = {
    'font_small': {'ced': ['.#.', '#..'], 'ogo': ['.#.', '..#']},
    'font_med': {'ced': ['.#.', '##.'], 'ogo': ['.#.', '.##']},
    'font_big': {'ced': ['..##', '###.'], 'ogo': ['##..', '.###']},
}
ABOVE = {
    'À': 'A grave', 'Á': 'A acute', 'Â': 'A circ', 'Ã': 'A tilde', 'È': 'E grave', 'Ê': 'E circ', 'Ë': 'E diaer',
    'Ì': 'I grave', 'Í': 'I acute', 'Î': 'I circ', 'Ï': 'I diaer', 'Ñ': 'N tilde', 'Ò': 'O grave', 'Ó': 'O acute',
    'Ô': 'O circ', 'Õ': 'O tilde', 'Ù': 'U grave', 'Ú': 'U acute', 'Û': 'U circ', 'Ý': 'Y acute', 'Ÿ': 'Y diaer',
    'Ć': 'C acute', 'Ń': 'N acute', 'Ś': 'S acute', 'Ź': 'Z acute', 'Ż': 'Z dot', 'Ğ': 'G breve', 'İ': 'I dot',
    'Č': 'C caron', 'Ď': 'D caron', 'Ě': 'E caron', 'Ň': 'N caron', 'Ř': 'R caron', 'Š': 'S caron', 'Ť': 'T caron',
    'Ů': 'U ring', 'Ž': 'Z caron',
    'à': 'a grave', 'á': 'a acute', 'â': 'a circ', 'ã': 'a tilde', 'è': 'e grave', 'ê': 'e circ', 'ë': 'e diaer',
    'ì': 'ı grave', 'í': 'ı acute', 'î': 'ı circ', 'ï': 'ı diaer', 'ñ': 'n tilde', 'ò': 'o grave', 'ó': 'o acute',
    'ô': 'o circ', 'õ': 'o tilde', 'ù': 'u grave', 'ú': 'u acute', 'û': 'u circ', 'ý': 'y acute', 'ÿ': 'y diaer',
    'ć': 'c acute', 'ń': 'n acute', 'ś': 's acute', 'ź': 'z acute', 'ż': 'z dot', 'ğ': 'g breve',
    'č': 'c caron', 'ě': 'e caron', 'ň': 'n caron', 'ř': 'r caron', 'š': 's caron', 'ů': 'u ring', 'ž': 'z caron',
}
BELOW = {'Ç': 'C ced', 'Ş': 'S ced', 'ç': 'c ced', 'ş': 's ced', 'Ą': 'A ogo', 'Ę': 'E ogo', 'ą': 'a ogo', 'ę': 'e ogo'}

HAND = {
    'font_small': {
        'ß': (0, ['.##.', '#..#', '#.#.', '#..#', '#.#.']),
        '€': (0, ['..##', '.#..', '###.', '.#..', '..##']),
        'ø': (1, ['.##', '#.#', '#.#', '##.']),
        'Ø': (0, ['.###', '#.##', '#..#', '##.#', '###.']),
        'ł': (0, ['.#.', '.#.', '.##', '##.', '.#.']),
        'Ł': (0, ['.#..', '.#..', '.##.', '##..', '.###']),
    },
    'font_med': {
        'ß': (0, ['.##.', '#..#', '#..#', '#.#.', '#..#', '#..#', '#.#.']),
        '€': (0, ['..###', '.#...', '####.', '.#...', '####.', '.#...', '..###']),
        'ł': (0, ['.#..', '.#..', '.#..', '.##.', '##..', '.#..', '..#.']),
        'Ł': (0, ['.#...', '.#...', '.#...', '.##..', '##...', '.#...', '.####']),
    },
    'font_big': {
        'ß': (0, ['.####..', '######.', '##..##.', '##..##.', '##.##..', '##.###.', '##..###', '##...##', '##...##', '##.####', '##.###.']),
        '€': (0, ['...#####', '..######', '.##.....', '######..', '######..', '.##.....', '######..', '######..', '.##.....', '..######', '...#####']),
        'ł': (0, ['.##...', '.##...', '.##...', '.##.#.', '.####.', '####..', '#.##..', '.##...', '.##...', '.#####', '..####']),
        'Ł': (0, ['.##.....', '.##.....', '.##.....', '.##.#...', '.####...', '####....', '#.##....', '.##.....', '.##.....', '.#######', '.#######']),
    },
}


def _center(rows, w, shift=0):
    aw = len(rows[0]); l = max(0, min(w - aw, (w - aw) // 2 + shift))
    return ['.' * l + r + '.' * (w - aw - l) for r in rows]


def _blank(r):
    return set(r) <= set('.')


DROP_BIG = {'R': 3, 'S': 3, 'Z': 5}   # versaler utan två lika rader i följd


def _drop_row(rows, ch=''):
    """Stora typsnittet: raden som tas bort när en versal trycks ihop 1 px (en rad som är lik raden ovanför, nära mitten)."""
    if ch in DROP_BIG:
        return DROP_BIG[ch]
    best = None
    for i in range(2, len(rows) - 2):
        if rows[i] == rows[i - 1]:
            if best is None or abs(i - 4) < abs(best - 4):
                best = i
    if best is None:
        for i in range(1, len(rows)):
            if rows[i] == rows[i - 1]:
                best = i
    if best is None:
        raise ValueError('ingen rad att ta bort')
    return best


def _slash(rows, thick):
    """Snedstreck genom o/O (ø Ø): nedifrån vänster upp till höger."""
    hh, w = len(rows), len(rows[0]); out = [list(r) for r in rows]
    for y in range(hh):
        x = round((hh - 1 - y) / (hh - 1) * (w - thick))
        for k in range(thick):
            out[y][x + k] = '#'
    return [''.join(r) for r in out]


def _join(g, a, b):
    """Ligatur (æ œ Æ Œ): b:s första kolumn läggs över a:s sista."""
    (da, ra), (db, rb) = g[a], g[b]
    top = min(da, db); bot = max(da + len(ra), db + len(rb))
    wa, wb = len(ra[0]), len(rb[0]); out = []
    for y in range(top, bot):
        la = ra[y - da] if da <= y < da + len(ra) else '.' * wa
        lb = rb[y - db] if db <= y < db + len(rb) else '.' * wb
        mid = '#' if '#' in (la[-1], lb[0]) else '.'
        out.append(la[:-1] + mid + lb[1:])
    return (top, out)


def apply(name, g):
    acc, tail, big = ACC[name], TAIL[name], name == 'font_big'
    for ch, v in HAND[name].items():
        g[ch] = v
    if 'ø' not in g:
        g['ø'] = (g['o'][0], _slash(g['o'][1], 2 if big else 1))
    if 'Ø' not in g:
        g['Ø'] = (g['O'][0], _slash(g['O'][1], 2 if big else 1))
    # ı = i utan prick
    dy, rows = g['i']; b = next(k for k, r in enumerate(rows) if _blank(r))
    g['ı'] = (dy + b + 1, rows[b + 1:])
    g['æ'] = _join(g, 'a', 'e'); g['œ'] = _join(g, 'o', 'e'); g['Æ'] = _join(g, 'A', 'E'); g['Œ'] = _join(g, 'O', 'E')

    for ch, spec in ABOVE.items():
        base, kind = spec.split()
        dy, rows = g[base]; rows = list(rows); a = acc[kind]
        upper = base.isupper()
        if upper:
            if big:
                del rows[_drop_row(rows, base)]; dy += 1
            top = -2
        else:
            # gemener: accenten precis ovanför bokstaven med 1 px luft, men aldrig ovanför remsan
            top = max(-2, dy - 1 - len(a))
        w = max(len(rows[0]), len(a[0]))
        rows = _center(rows, w); a = _center(a, w)
        gap = dy - (top + len(a))
        if gap < 0:
            # trångt (små typsnittets versaler har bara två rader ovanför): korta accenten nedifrån
            a = a[:len(a) + gap]; gap = 0
        g[ch] = (top, a + ['.' * w] * gap + rows)
    for ch, spec in BELOW.items():
        base, kind = spec.split()
        dy, rows = g[base]; w = len(rows[0]); tl = tail[kind]
        if kind == 'ogo':
            tl = ['.' * (w - len(r)) + r for r in tl] if len(tl[0]) <= w else tl
        else:
            tl = _center(tl, w)
        g[ch] = (dy, list(rows) + tl)
    # ď ť: apostrof uppe till höger
    ap = ['##', '##', '#.'] if big else ['#', '#']
    for ch, base in (('ď', 'd'), ('ť', 't')):
        dy, rows = g[base]; aw = len(ap[0]); top0 = 0 - dy     # apostrofen börjar vid versaltoppen
        out = []
        for k, r in enumerate(rows):
            j = k - top0
            out.append(r + '.' + (ap[j] if 0 <= j < len(ap) else '.' * aw))
        g[ch] = (dy, out)
    # skiljetecken
    for ch, src in (('¿', '?'), ('¡', '!')):
        dy, rows = g[src]; g[ch] = (dy + 2, rows[::-1])
    g['’'] = g["'"]; g['‘'] = (g["'"][0], [r[::-1] for r in g["'"][1]][::-1] if len(g["'"][1][0]) > 1 else g["'"][1])
    g['”'] = g['"']; g['“'] = g['"']
    g['‚'] = g[',']
    dy, rows = g[',']; g['„'] = (dy, [r + '.' + r for r in rows])
    dy, rows = g['–']; g['—'] = (dy, [r + r[-1] * (len(r) // 2 + 1) for r in rows])
    t = 2 if big else 1
    mid = {'font_small': 2, 'font_med': 3, 'font_big': 5}[name]
    g['·'] = (mid, ['#' * t] * t)
    return g

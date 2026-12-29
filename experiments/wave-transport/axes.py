"""Which symmetries does a calibrated direction actually break?

The wave-side controls are physical in the stated *two-channel model*.
A paired target action is a separate hypothesis. There are no such
observations in the dataset. All positive rank certificates use integer
rows reduced modulo 1009. No inference is drawn from a zero residue.
"""
from collections import deque
from itertools import combinations, product
from math import comb, prod

from coordinates import B, G, WORDS, check, det, eye, mm, transpose, times
from seeds import MOD, launches

I = eye(4)
W = [[5, 0, 0, 0], [0, 3, -4, 0], [0, 4, 3, 0], [0, 0, 0, 5]]
K = [[5, 3, 0, 0], [3, 5, 0, 0], [0, 0, 4, 0], [0, 0, 0, 4]]
Q = [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1], [0, 0, -1, 0]]
CTRL = dict(W=W, K=K, Q=Q)
SCALE = dict(W=5, K=4, Q=1)
WAVE = [[(1 if i == 0 else -1)*x for x in r] for i, r in enumerate(I)]
SPLIT = [[(1 if i in (0, 3) else -1)*x for x in r] for i, r in enumerate(I)]


def pull(a, metric):
    return mm(transpose(a), mm(metric, a))


def action(path):
    m = I
    for letter in path:
        m = mm(CTRL[letter], m)
    return m


def lane(w):
    a, b, c, d = w
    f, r = a*a+b*b, c*c+d*d
    return [f+r, 2*(a*c+b*d), 2*(a*d-b*c), f-r]


def vector(rows):
    v = [1]
    for row in rows:
        v = [x*y % MOD for x in v for y in row]
    return v


def pivot(pivots, values):
    """Exact normalized row pivot. Ignore the leading zeros of older rows."""
    for j in range(len(values)):
        a = values[j] % MOD
        if not a:
            continue
        if j not in pivots:
            s = pow(a, -1, MOD)
            pivots[j] = [(s*x) % MOD for x in values[j:]]
            return True
        tail = values[j:]
        values[j:] = [x-a*y for x, y in zip(tail, pivots[j])]
    return False


def span_from(shots, controls, stop=256):
    todo = deque((j, '', shot) for j, shot in enumerate(shots))
    pivots, log = {}, []
    while todo and len(pivots) < stop:
        j, path, shot = todo.popleft()
        if pivot(pivots, vector(shot)):
            log.append((j, path))
            for letter in controls:
                todo.append((j, path+letter, mm(shot, transpose(CTRL[letter]))))
    return log


def catalan(n):
    return comb(2*n, n)//(n+1)


def orbit():
    data = {}
    shots = [[lane(w) for w in shot] for shot in launches(856, 14)]
    for controls, lower, params in [('WK', catalan(4), catalan(8)),
                                     ('WQ', catalan(4), catalan(8)),
                                     ('WKQ', catalan(2)**2, catalan(4)**2)]:
        a = span_from(shots[:lower-1], controls, 255)
        b = span_from(shots[:lower], controls)
        check((len(a), len(b)) == (255, 256), (controls, len(a), len(b)))
        data[controls] = dict(minimum_pairs=lower, parameters=params,
                              ranks=[len(a), len(b)], longest=max(len(t) for _, t in b))
    # One shot, independent settings on each lane. The product of
    # the four local spans is the full tensor space.
    local = []
    for v in shots[0]:
        seq = span_from([[v]], 'WKQ', 4)
        m = [mm([v], transpose(action(t)))[0] for _, t in seq]
        check(len(m) == 4 and det(m) % MOD, 'local basis')
        local.append([t for _, t in seq])
    data['independent'] = dict(local=local, minimum_pairs=1, parameters=1)
    return data


def directions():
    check(pull(B, G) == times(-2, SPLIT), 'split pairing')
    flags = {}
    for k, ctrl in CTRL.items():
        check(pull(ctrl, WAVE) == times(SCALE[k]**2, WAVE), 'wave metric')
        flags[k] = pull(ctrl, SPLIT) == times(SCALE[k]**2, SPLIT)
    check(flags == {'W': True, 'K': True, 'Q': False}, 'common forms')
    # Confirm amplitudes in the +/- basis for a passive device. Q rotates
    # the plus mode by i, K halves the minus amplitude. Remove denominators.
    n = 0
    for w in product(range(-2, 3), repeat=4):
        a, b, c, d = w
        so = lane(w)
        iq = [a-c-b-d, b-d+a+c, c-a-b-d, d-b+a+c]
        ik = [3*a+c, 3*b+d, a+3*c, b+3*d]
        check(lane(iq) == times(4, mm([so], transpose(Q)))[0] and
              lane(ik) == times(2, mm([so], transpose(K)))[0], 'mode control')
        n += 1
    return dict(gain_removed=flags, amplitude_pairs=n)


def settings(plan, stop):
    pivots, history = {}, []
    for paths in plan:
        blocks = [action(p)[:3] for p in paths]
        for rows in product(*blocks):
            pivot(pivots, vector(rows))
        history.append(len(pivots))
        if len(pivots) >= stop:
            break
    return history


# Six planar settings, listed by lane. A shared right rotation below
# makes the first acquisition the ordinary power basis.
MENU = [(0, 1, 2, 3, 4, 5), (0, 2, 5, 3, 1, 4),
        (0, 4, 1, 3, 5, 2), (0, 5, 4, 3, 2, 1)]
A, BETA, DEN = 16, 63, 65


def triple(i, a=A, b=BETA, den=DEN):
    """Scaled proper rotation. Its missing axis is the final row."""
    s = -1 if i % 2 else 1
    mat = [[den, 0, 0], [0, b, -s*a], [0, s*a, b]]
    for _ in range(i//2):
        mat = [r[1:]+r[:1] for r in mat]
    check(a*a+b*b == den**2 and det(mat) == den**3 and
          pull(mat, eye(3)) == times(den**2, eye(3)), 'proper rotation')
    return mat


def frames():
    first = transpose(triple(0))
    frames = []
    for i in range(6):
        rot = mm(triple(i), first)
        shape = [[DEN**2, 0, 0, 0]]+[[0]+r for r in rot]
        frames.append(shape)
    check(frames[0] == times(DEN**2, I), 'base frame')
    return frames


def six_ranks():
    controls = frames()
    piv, log = {}, []
    for seq in zip(*MENU):
        for rows in product(*(controls[i][:3] for i in seq)):
            pivot(piv, vector(rows))
        log.append(len(piv))
    check(log[-1] == 256 and 5*2**4 < 3**4, 'six settings')
    return log


def sparse_six():
    """96 by 81 purely spatial design. Undo the one common basis change.
    Scale the first row in each pair back to a unit coordinate."""
    banks = []
    for i in range(6):
        r = triple(i)
        banks.append([[v//DEN for v in r[0]], r[1]])
    for seq in zip(*MENU):
        for rows in product(*(banks[i] for i in seq)):
            yield [prod(row[j] for row, j in zip(rows, w))
                   for w in product(range(3), repeat=4)]


def audit():
    physical = directions()
    common = {}
    for group, extra, goal in [('WQ', ['QWQ', 'WQWQ'], 243),
                               ('WKQ', ['KWQ', 'QWQ', 'WKWQ'], 255)]:
        words = ['', 'Q', 'WQ', 'WWQ']+extra
        ranks = settings([[w]*4 for w in words], goal)
        check(ranks[-1] == goal, 'common controls')
        common[group] = dict(words=words, ranks=ranks)
    masks = settings(product(['', 'Q'], repeat=4), 256)
    check(masks[-1] == 256 and masks[-2] < 256, 'binary choices')
    return dict(physical=physical, common=common, masks=masks, independent=six_ranks(),
                schedule=[list(m) for m in MENU], triple=[A, BETA, DEN], paired=orbit())

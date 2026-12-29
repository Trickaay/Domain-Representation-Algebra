"""Test independent calibrated mode mixers before power-only acquisition."""
from itertools import product
from functools import reduce
from math import pi
import numpy as np

import axes
from coordinates import check
from learner import joint
from seeds import launches
from spin_trials import PAULI


def maxnorm(x):
    return float(np.max(abs(x)))


def unitary(r):
    # Columns v and w are the new orthonormal basis in old coordinates.
    x, y, z = np.einsum('ij,jkl->ikl', r, PAULI)
    v = np.linalg.eigh(z)[1][:, -1]
    w = x@v
    u = np.stack([v.conj(), w.conj()])
    check(maxnorm(u.conj().T@u-np.eye(2)) < 1e-13 and
          maxnorm(u.conj().T@PAULI@u-np.array([x, y, z])) < 1e-13, 'two-mode analyser')
    return u


def design(u, v, den, menu):
    first = np.array(axes.triple(0, u, v, den)).T
    frames, dev = [], []
    for i in range(6):
        r = np.array(axes.triple(i, u, v, den))@first/den**2
        block = np.eye(4)
        block[1:, 1:] = r
        frames.append(block[:3])
        dev.append(unitary(r))
    y = np.vstack([reduce(np.kron, [frames[j] for j in settings])
                   for settings in zip(*menu)])
    return y, dev


def schedule():
    # Source-only finite comparison. Among these alternatives maximize
    # the smallest singular value. A tie uses candidate order.
    menus = [list(range(6))]*4, axes.MENU
    shapes = [(3, 4, 5), (28, 45, 53), (7, 24, 25), (9, 40, 41), (16, 63, 65)]
    scores = []
    for i, menu in enumerate(menus):
        for j, triple in enumerate(shapes):
            m, unit = design(*triple, menu)
            singular = np.linalg.svd(m, compute_uv=False)
            rank = int(sum(singular > 1e-10))
            check((rank == 256) == bool(i), 'full and common rotations')
            scores.append(dict(plan=i, triple=triple, rank=rank,
                               condition=float(singular[0]/singular[-1]) if rank == 256 else None,
                               smallest=float(singular[-1]) if rank == 256 else 0.))
    choice = max(scores, key=lambda r: r['smallest'])
    check(choice['plan'] == 1 and choice['triple'] == (axes.A, axes.BETA, axes.DEN),
          'design winner')
    return scores, choice


def raw(probes):
    a, b, c, d = np.array(probes, dtype=float).T
    modes = np.stack([(a+1j*b).T, (c+1j*d).T], axis=-1)
    return modes/np.linalg.norm(modes, axis=2, keepdims=True)


def observe(fields, instruments, speed, freq, menu):
    # Only three powers per lane. No phase cross product is fed to the fit.
    gaps = speed/freq*np.array([0., .25, .125])
    phases = np.exp(2j*pi*freq*gaps/speed)
    outputs = []
    for setting in zip(*menu):
        modes = np.einsum('pij,spj->spi', [instruments[k] for k in setting], fields)
        z = phases*modes[:, :, 0:1]+phases.conj()*modes[:, :, 1:2]
        o, q, e = np.moveaxis(abs(z)**2, -1, 0)
        outputs.append(joint_small(np.stack([.5*(o+q), .5*(o-q), e-.5*(o+q)], axis=-1)))
    return np.vstack(outputs)


def joint_small(cols):
    a, b, c, d = cols.transpose(1, 0, 2)
    return np.einsum('ia,ib,ic,id->iabcd', a, b, c, d).reshape(len(a), 81).T


def spatial(t):
    n = np.sum(abs(t)**2, -1, keepdims=True)
    v = np.einsum('spi,kij,spj->spk', t.conj(), PAULI, t)
    return joint(np.concatenate([n, v.real], axis=-1))


def test():
    scores, best = schedule()
    m, devices = design(*best['triple'], axes.MENU)
    inverse = np.linalg.pinv(m)
    check(maxnorm(inverse@m-np.eye(256)) < 1e-12, 'left inverse')
    # Pure cases, generic products and nearest rival ensembles.
    shots = [[[1, 0, 0, 0]]*4, [[1, 0, 1, 0]]*4, [[1, 0, 1, 1]]*4]
    shots += list(launches(1309, 40))
    for parity in (0, 1):
        for bits in product([0, 1], repeat=4):
            if sum(bits) % 2 == parity:
                shots.append([[1-k, 0, k, 0] for k in bits])
    fields = raw(shots)
    want = spatial(fields)
    # Every column of weights is a separate, fixed mixture, replayed unchanged.
    weights = np.random.default_rng(590).uniform(size=(len(shots), 24))
    weights[:, -2:] = 0
    weights[-16:-8, -2] = 1
    weights[-8:, -1] = 1
    weights /= weights.sum(axis=0)
    target = want@weights
    check(abs(target[-1, -2]-target[-1, -1]-2) < 1e-13 and
          maxnorm(target[:-1, -2]-target[:-1, -1]) < 1e-13, 'parity pair')
    # Five-setting kernel: take a null vector in the purely spatial part.
    spatial_ids = [j for j, w in enumerate(axes.WORDS) if 0 not in w]
    null = np.linalg.svd(m[:-81, spatial_ids], full_matrices=False)[2][-1]
    hidden = np.zeros(256)
    hidden[spatial_ids] = null
    hidden /= np.sum(abs(hidden))
    # This is a signed sum of parity ensembles on the selected axes.
    gap = maxnorm(m[-81:]@hidden)
    check(maxnorm(m[:-81]@hidden) < 1e-12 and gap > .002, 'sixth necessary')
    result = {}
    for name, speed, base in [('sound', 343., 1000.), ('light', 299792458., 299792458./550e-9)]:
        worst, mixture, noisy, wrong = 0., 0., 0., 0.
        rng = np.random.default_rng(737)
        for q, f in product([1., 1.375, 1.75], [.25, .735, 1., 1.423, 2.]):
            y = observe(fields, devices, speed/q, base*f, axes.MENU)
            b = y@weights
            check(maxnorm(y-m@want) < 1e-12 and maxnorm(b[:81, -1]-b[:81, -2]) < 1e-12,
                  'coherent acquisition')
            worst = max(worst, maxnorm(inverse@y-want))
            mixture = max(mixture, maxnorm(inverse@b-target))
            disturbed = b+rng.uniform(-1e-6, 1e-6, size=b.shape)
            noisy = max(noisy, maxnorm(inverse@disturbed-target))
            broken = b.copy()
            broken[-81:] = b[-162:-81]
            wrong = max(wrong, maxnorm(broken-m@(inverse@broken)))
        check(max(worst, mixture) < 2e-12 and noisy < .0002 and wrong > .005, 'six settings')
        result[name] = dict(conditions=15, pure=len(shots), mixtures=weights.shape[1],
                            pure_error=worst, mixture_error=mixture, noisy_error=noisy,
                            repeated_last_residual=wrong)
    return dict(scores=scores, medium=result)

"""Paired positive controls. Every target reply in this file is synthetic."""
import os
for key in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ[key] = '1'

from itertools import permutations
from math import tau, prod
import json
import numpy as np
from coordinates import B, coefficients, check
from paths import KAPPA, phase_steps, visits, wave
from seeds import BLOCKS, launches, materialize, select
import learner as learn


def maximum(x):
    return float(np.max(abs(x)))


def sensors(probes, medium, index=1.375, drive=1.0):
    """One pressure or coherent scalar optical mode. Use independent simulated ports."""
    sound = medium == 'sound'
    check(sound or medium == 'light', 'modality')
    speed = (343. if sound else 299792458.)/index
    frequency = (1000. if sound else 299792458./550e-9)*drive
    length = speed/frequency
    a, b, c, d = np.array(probes, float).T
    f, r = (a+1j*b).T, (c+1j*d).T
    scale = np.sqrt(abs(f)**2+abs(r)**2)
    f, r = f/scale, r/scale

    def at(gap):
        z = np.exp(1j*tau*frequency*gap/speed)
        return f*z+r*z.conjugate()
    o, q, h, e = (at(length*t) for t in (0, .25, .5, .125))
    n = (abs(o)**2+abs(q)**2)/2
    x = (abs(o)**2-abs(q)**2)/2
    y = abs(e)**2-n
    z = (o.conj()*q).imag
    observed = np.stack([n, x, y, z], axis=-1)
    direct = np.stack([abs(f)**2+abs(r)**2, 2*(f.conj()*r).real,
                       2*(f.conj()*r).imag, abs(f)**2-abs(r)**2], axis=-1)
    check(maximum(observed-direct) < 1e-12 and maximum(o+h) < 1e-12
          and maximum(y-(o.conj()*q).real) < 1e-12, 'independent pickup audit')
    return learn.joint(observed), length


def polar_frames(z):
    # Generate the target action independently from the real half-angle factors.
    u = np.angle(z)/2
    r = np.array([[np.cos(u), -np.sin(u)], [np.sin(u), np.cos(u)]])
    return np.kron(r, r)


def planted_local():
    # This period-frame map is a test fixture. Never supplied to either learner.
    return np.array([[2, 3, -4, 1], [1, 4, 3, -3],
                     [-1, 4, 3, 3], [2, -3, 4, 1]], float)/4


def planted_joint():
    """Dense mixing inside equal weights. Conjugate blocks give a real map."""
    d = learn.spectral()
    rng = np.random.default_rng(7425)
    a = np.eye(256, dtype=complex)
    for b in BLOCKS:
        noise = rng.uniform(-1, 1, (2, len(b), len(b)))
        a[np.ix_(b, b)] += .3*(noise[0]+1j*noise[1])/len(b)
    # Real averaging acts by conjugation and exchange of the signed weights.
    mix = (d.conj().T @ a @ d).real
    check(np.linalg.norm(mix-np.eye(256), 2) < .5, 'invertible hidden map')
    model = learn.fourth(np.array(B)/np.sqrt(2)) @ mix
    # A product of four local maps has rank one across the first lane cut.
    cut = model.reshape([4]*8).transpose(0, 4, 1, 2, 3, 5, 6, 7).reshape(16, -1)
    check(np.linalg.matrix_rank(cut, tol=1e-9) > 1, 'nonproduct control')
    return model


def local_control(phases):
    # Both poles, both equators, a duplicate and the remaining two poles.
    menu = np.array([[1, 0, 0, 1], [1, 0, 0, -1], [1, 1, 0, 0], [1, 1, 0, 0],
                     [1, 0, -1, 0], [1, 0, 1, 0], [1, -1, 0, 0]], float)
    local = planted_local()
    rows, ids, rank = learn.local_plan(phases, menu)
    check(rank == [10, 14, 16], 'local independent equations')
    check(learn.local_fit(rows[:-(4*len(ids))], np.empty((0, 4))) is None,
          'abstain on transport alone')
    observed = menu[ids] @ local.T
    learned = learn.local_fit(rows, observed)
    check(learned is not None and maximum(local-learned) < 2e-11, 'local training')
    changed = observed.copy()
    changed[1, 2] += .25
    check(learn.local_fit(rows, changed) is None, 'inconsistent paired data')
    alt = np.array(B) @ np.diag([1, 1, 1, -1])
    worst = 0.
    for _, _, _, _, base, _ in phase_steps(visits()):
        for m in range(-8, 9):
            z = base**m
            w, h = np.array(wave(z.real, z.imag)), polar_frames(z)
            worst = max(worst, maximum(h@learned-learned@w),
                        maximum(h@alt-alt@w), maximum(h@np.array(B)-np.array(B)@w))
    check(worst < 2e-11, 'path interference')
    return dict(ranks=rank, paired=menu[ids].astype(int).tolist(), paths=14892,
                conflict_rejected=True, no_pairs='underdetermined',
                max_deviation=worst)


def unobserved(a, x):
    """An explicit rank-one rival, calculated without the planted block labels."""
    # Real orthogonal projection onto the weight-zero sector.
    op = sum(learn.fourth(wave(np.cos(t), np.sin(t))) for t in tau*np.arange(9)/9)/9
    z = op @ x
    q, _ = np.linalg.qr(z[:, :-1])
    u = z[:, -1]-q@(q.T@z[:, -1])
    u /= np.linalg.norm(u)
    twin = a + .25*np.outer(a@u, u)
    err = maximum((twin-a) @ x[:, :-1])
    gap = maximum((twin-a) @ x[:, -1])
    check(err < 1e-10 and gap > 1e-5, '69 paired controls')
    return twin, err, gap


def serial_holdout(hold, estimate, hidden):
    """Use the independent walk in both directions and all chart orders."""
    groups = {}
    for route, rev, k, i, z, _ in phase_steps(visits()):
        if route == 'kag':
            groups.setdefault((rev, i), {})[k] = z**(1+i % 8)
    error, count = 0., 0
    replies = hidden @ hold
    for layers in groups.values():
        for order in permutations(KAPPA):
            h = np.eye(4)
            for k in order:
                h = polar_frames(layers[k]) @ h
            z = prod(layers[k] for k in order)
            prediction = estimate @ (learn.fourth(wave(z.real, z.imag)) @ hold)
            error = max(error, maximum(prediction-learn.fourth(h) @ replies))
            count += hold.shape[1]
    check(error < 5e-10 and count == 14400, 'composed Kagome response')
    return count, error


def media_run(name, design, baseline, phases, hidden):
    x, wavelength = sensors(materialize(design), name)
    base, _ = sensors(materialize(baseline), name)
    y = hidden @ x
    a = learn.fit(x, y, phases)
    check(a is not None and maximum(a-hidden) < 2e-10, 'full map recovery')
    direct, cond = learn.dense_fit(x, y, phases)
    check(maximum(direct-a) < 2e-10, 'direct real orbit comparison')
    check(learn.dense_fit(x[:, :-1], y[:, :-1], phases) is None, 'direct fit 69')
    check(learn.fit(x[:, :-1], y[:, :-1], phases) is None, 'missing last anchor')
    check(learn.fit(x, y, [1]*9) is None, 'only flat settings')
    repeat = [0, *range(69)]
    check(learn.fit(x[:, repeat], y[:, repeat], phases) is None, 'duplicate seed')
    wrong = y.copy()
    wrong[14, 3] += .05
    check(learn.fit(x, wrong, phases) is None, 'incompatible planted data')
    buddy, err, gap = unobserved(a, x)
    hold, _ = sensors(list(launches(13942, 12)), name, 1.625, .735)
    serial_n, serial_error = serial_holdout(hold, a, hidden)
    worst, difference, count = 0., 0., 0
    for route, rev, k, i, z, _ in phase_steps(visits()):
        if route != 'kag':
            continue
        # Alternate the angular order on independent test prefixes.
        z = z**(1+i % 8)
        w = learn.fourth(wave(z.real, z.imag))
        h = learn.fourth(polar_frames(z))
        worst = max(worst, maximum(a @ (w @ hold)-h @ (hidden @ hold)))
        difference = max(difference, maximum(buddy @ (w @ x[:, :-1])-h @ y[:, :-1]))
        count += hold.shape[1]
    check(max(worst, difference) < 5e-10 and count == 7200, 'held-out Kagome response')
    # Failure on deliberately mismatched direction for a non-real target phase.
    phase = phases[1]
    flip = maximum(a @ (learn.fourth(wave(phase.real, -phase.imag)) @ hold) -
                   learn.fourth(polar_frames(phase)) @ (hidden @ hold))
    check(flip > .001, 'source-only reversal')
    # Acquisition of the projected coefficients using only the required columns.
    c = np.array(coefficients(B), dtype=float)
    used = np.flatnonzero(np.any(c != 0, axis=0))
    sparse = c[:, used] @ hold[used]
    check(maximum(sparse-c@hold) < 1e-12, 'projection support')
    temp = np.random.default_rng(9712).uniform(-1, 1, y.shape)
    noisy = learn.fit(x, y+1e-7*temp, phases, tolerance=1e-5)
    check(noisy is not None and maximum(noisy-hidden) < 1e-4, 'bounded perturbation')
    return dict(quarter_in_m=wavelength/4, unseen_products=count,
                max_matrix_error=maximum(a-hidden), kagome_error=worst,
                real_solve_gap=maximum(direct-a), real_solve_condition=cond,
                serial_trials=serial_n, serial_error=serial_error,
                signed_control_error=flip, invisible_69=err, invisible_on_walks=difference,
                disagreement_70=gap, conditioning=max(learn.conditions(x)),
                first_fit_conditioning=max(learn.conditions(base)),
                perturbed_error=maximum(noisy-hidden))


def run():
    design = select()
    baseline = select(greedy=False)
    chosen = learn.path_design()
    phases = [z for *_, z in chosen]
    check(len(phases) == 9 and len(learn.path_design(0)) == 1, 'phase planning')
    v = learn.vandermonde(phases)
    report = dict(pairs_from_instruments=0, basis='normalized real frame',
                  triangle=[[k, t, int(rev)] for k, t, rev, _ in chosen],
                  phase_condition=float(np.linalg.cond(v)), local=local_control(phases))
    import geometry_trials
    import prediction
    import period_fit
    import flux_trials
    import spin_trials
    import ring_trials
    import lift_trials
    import depth_trials
    import torus_trials
    import unwind_trials
    import quarter_trials
    import overlay_trials
    import vortex_trials
    import mix_trials
    import loop_trials
    import cap_trials
    import harmonic_trials
    import axis_trials
    report['geometry9'] = geometry_trials.test()
    report['prediction'] = prediction.test()
    report['axes'] = axis_trials.test()
    report['dirac'] = spin_trials.test()
    report['annulus'] = ring_trials.test()
    report['lift'] = lift_trials.test()
    report['harmonics'] = harmonic_trials.test()
    report['caps'] = cap_trials.test()
    report['depth'] = depth_trials.test()
    report['torus'] = torus_trials.test()
    report['unwind'] = unwind_trials.test()
    report['quarter'] = quarter_trials.test()
    report['overlay'] = overlay_trials.test()
    report['resonance'] = vortex_trials.test()
    report['interaction'] = mix_trials.test()
    report['loops'] = loop_trials.test()
    report['two_modes'] = flux_trials.experiment()
    report['period_example'] = period_fit.evaluate(sensors)
    hidden = planted_joint()
    for name in ['sound', 'light']:
        report[name] = media_run(name, design, baseline, phases, hidden)
    return report


if __name__ == '__main__':
    print(json.dumps(run(), sort_keys=True, indent=2))

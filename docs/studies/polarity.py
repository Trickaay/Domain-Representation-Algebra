"""Exploratory follow-up. Invert the pickup before any downstream sensor memory."""
import numpy as np
from observer import predict, clocks
from substrate import B, D, V, alt


def spatial_design(y, odd, noise):
    X, Z = (A.reshape(-1, 6) for A in (y, odd))
    R = Z-X@np.linalg.lstsq(X, Z, rcond=.02)[0]
    _, s, vt = np.linalg.svd(R, full_matrices=False)
    return vt[0] if s[0] > 3*noise*sum(np.sqrt(R.shape)) else None


def trial(seed, case):
    noise = .001
    rng = np.random.default_rng(seed)
    wiring = rng.permutation(np.eye(6))*rng.choice([-1, 1], 6)
    tau = [3., 14., 14. if case in ('same_clock', 'locked') else 38.]
    a = np.exp(-1/np.array(tau))
    t = np.arange(96)

    def noisy(x):
        return x+rng.normal(scale=noise, size=x.shape)

    def release(n, weights=None):
        z = np.zeros((n, 3))
        for block in rng.normal(size=(20, n, 3)):
            z = a**8*z + (1-a**8)*block
        if case in ('even_sensor', 'odd_sensor', 'absent'):
            z[:, 2] = 0
        if case == 'locked':
            z[:, 2] = .7*z[:, 1]
        q = (z[:, None, :]*a[None, :]**t[:, None]) @ V
        d = q @ D.T/2 @ wiring
        bias = np.zeros_like(d)
        if case in ('even_sensor', 'odd_sensor'):
            # Confound with the exact spatial pattern on the pickup bank.
            offset = rng.normal(size=(n, 1))*np.exp(-t/38.)
            pattern = offset[:, :, None]*(alt @ wiring)
            if case == 'even_sensor':
                bias = pattern
            else:
                d += pattern
        if weights is not None:
            d, bias = d @ weights, bias @ weights
        plus, minus = noisy(d+bias), noisy(-d+bias)
        return q, noisy(q @ B.T/2), (plus-minus)/2, (plus+minus)/2

    _, y, odd, even = release(24)
    w = spatial_design(y, odd, noise)
    q, old, retained, _ = release(144, w if w is not None else np.zeros(6))
    obs = old if w is None else np.dstack([old, retained])
    rank, times = clocks(obs[:48], noise)
    labels = noisy(q[:48, 8:32, 0])
    truth = q[48:, 8:32, 0]

    def error(X):
        pred = predict(X[:48], labels, X[48:, :8, :])
        return float(np.linalg.norm(pred-truth)/np.linalg.norm(truth))

    return dict(case=case, seed=seed, installed=w is not None,
                even_rms=float(np.sqrt(np.mean(even**2))), rank=rank, times=times,
                old=error(old), selected=error(obs))


def run():
    summary, trials = [], []
    for case in ('hidden', 'absent', 'same_clock', 'even_sensor', 'odd_sensor', 'locked'):
        rows = [trial(seed, case) for seed in range(101, 113)]
        trials.extend(rows)
        stats = {k: float(np.median([r[k] for r in rows]))
                 for k in ('old', 'selected', 'even_rms', 'rank')}
        summary.append(dict(case=case, count=len(rows),
                            installs=sum(r['installed'] for r in rows),
                            improved=sum(r['selected'] < .1 and r['selected'] < .5*r['old']
                                         for r in rows), **stats))
    return dict(summary=summary, trials=trials)

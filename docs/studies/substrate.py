"""Synthetic history generator, restricted measurements and scoring."""
import numpy as np
import sympy as sp
from observer import design, clocks, predict

S = np.roll(np.eye(6), 1, axis=1)
B, D = np.eye(6)+S, np.eye(6)-S
j = np.arange(6)
alt = (-1.)**j / np.sqrt(6)
V = np.stack([np.ones(6)/np.sqrt(6), np.cos(np.pi*j/3)/np.sqrt(3), alt])


def exact():
    P = sp.Matrix(S.astype(int))
    a = sp.Matrix([(-1)**i for i in range(6)])
    J = sp.eye(6)+P
    L = sp.eye(6)-P
    M = J.col_join(a.T*L/2)
    G = sp.diag(P, -1)
    assert J*a == sp.zeros(6, 1) and J.rank() == 5 and M.rank() == 6
    assert a.T*L/2 == a.T and M*P == G*M
    assert M*(2*sp.eye(6)-P-P.T) == (2*sp.eye(7)-G-G.T)*M
    assert all(M*P**i == G**i*M for i in range(1, 13))
    assert (M[6,:]*a)[0] == 6 and (M[6,:]*(-a))[0] == -6
    energy = (L*a).dot(L*a)/(12*a.dot(a))
    assert energy == sp.Rational(1, 3)
    # A signed local edge suffices too.
    assert J.col_join(L[:1, :]).rank() == 6
    return dict(pair_rank=5, augmented_rank=6, edge_energy=str(energy),
                normalized_opposites=[1, -1], shift_eigenvalue=-1)


def trial(seed, noise, case):
    rng = np.random.default_rng(seed)
    wiring = rng.permutation(np.eye(6))*rng.choice([-1, 1], 6)
    tau = np.array([3., 14., 14. if case == "same_clock" else 38.])
    a = np.exp(-1/tau)

    def releases(n):
        z = np.zeros((n, 3))
        for block in rng.normal(size=(20, n, 3)):
            z = a**8*z + (1-a**8)*block
        if case in ("absent", "instrument"):
            z[:, 2] = 0
        q = (z[:, None, :]*a[None, :]**np.arange(96)[:, None]) @ V
        y = q @ B.T/2
        d = q @ D.T/2 @ wiring
        if case == "instrument":
            # A persistent filter on one sensor, uncoupled from the witness.
            d[:, :, 0] += rng.normal(size=(n, 1))*np.exp(-np.arange(96)/38.)
        return q, y, d

    def noisy(x):
        return x + rng.normal(scale=noise, size=x.shape)

    _, old, pilot = releases(24)
    w, r, strength = design(noisy(old), noisy(pilot), noise)
    q, y, d = releases(48+96)
    observed = noisy(y)
    arms = {"old": observed,
            "copy": np.dstack([observed, noisy(y[:, :, 0])]),
            "one_edge": np.dstack([observed, noisy(d[:, :, 0])])}
    arms["selected"] = observed if w is None else np.dstack([observed, noisy(d @ w)])
    # No test labels / later test inputs available to design, clock estimation or fit.
    rank, times = clocks(arms["selected"][:48], noise)
    labels = noisy(q[:48, 8:32, 0])
    truth = q[48:, 8:32, 0]
    errors = {}
    for key, X in arms.items():
        pred = predict(X[:48], labels, X[48:, :8, :])
        errors[key] = float(np.linalg.norm(pred-truth)/np.linalg.norm(truth))
    alignment = abs(float(alt @ wiring @ w)) if w is not None else None
    passed = bool(w is not None and r == 2 and rank == 3 and len(times) == 3
                  and abs(times[-1]/38-1) < .1 and alignment > .98
                  and errors['selected'] < min(.10, errors['old']))
    return dict(seed=seed, noise=noise, case=case, pilot_rank=r, rank=rank,
                clock=times, strength=strength, alignment=alignment, errors=errors,
                installed=w is not None, pass_primary_rule=passed,
                weights=None if w is None else w.tolist())


def summarize(rows):
    def median(values):
        values = [v for v in values if v is not None]
        return float(np.median(values)) if values else None
    return dict(case=rows[0]['case'], noise=rows[0]['noise'], count=len(rows),
                installs=sum(r['installed'] for r in rows),
                passes=sum(r['pass_primary_rule'] for r in rows),
                slow=median([r['clock'][-1] for r in rows if len(r['clock']) == 3]),
                alignment=median([r['alignment'] for r in rows]),
                errors={k: median([r['errors'][k] for r in rows]) for k in rows[0]['errors']})


def run():
    summary, trials = [], []
    for case, noise in [('hidden', .001), ('hidden', .01), ('absent', .001),
                        ('same_clock', .001), ('instrument', .001)]:
        rows = [trial(seed, noise, case) for seed in range(41, 53)]
        summary.append(summarize(rows))
        trials.extend(rows)
    return dict(exact=exact(), summary=summary, trials=trials)

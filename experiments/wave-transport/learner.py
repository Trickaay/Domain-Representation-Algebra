"""Learners receive source readings, declared frame actions and paired responses.

They have no access to the planted matrices. Transported copies of a response
are consequences of the model, not additional independent measurements.
"""
from math import prod
import numpy as np
from paths import equations, paired_rows, phase_steps, target, visits, wave
from seeds import BLOCKS


def fourth(m):
    k = np.kron(m, m)
    return np.kron(k, k)


def joint(columns):
    a, b, c, d = columns.transpose(1, 0, 2)
    return np.einsum('ia,ib,ic,id->iabcd', a, b, c, d).reshape(len(a), 256).T


def spectral():
    d = np.eye(4, dtype=complex)
    d[1, 1:3] = np.array([1, 1j])/np.sqrt(2)
    d[2] = d[1].conj()
    return fourth(d)


def path_design(m=1):
    """Use triangle prefixes only. Add a phase maximizing the next Vandermonde factor."""
    candidates = [(k, i, rev, z**m) for name, rev, k, i, z, _ in phase_steps(visits())
                  if name == 'tri']
    chosen = [(0, 0, False, 1+0j)]
    while len(chosen) < len(BLOCKS):
        def volume(x):
            return round(abs(prod(x[3]-v[3] for v in chosen)), 10)
        best = max(candidates, key=volume)
        if volume(best) < 1e-9:
            break
        chosen.append(best)
    return chosen


def local_plan(actions, candidates):
    """The point of a pair is its new independent equations, regardless of its value."""
    rows = np.vstack([equations(wave(z.real, z.imag), target(z.real, z.imag))
                      for z in actions])
    rank = np.linalg.matrix_rank(rows, tol=1e-9)
    kept, history = [], [int(rank)]
    while rank < 16:
        best = None
        for j, col in enumerate(candidates):
            if j in kept:
                continue
            test = np.vstack([rows, paired_rows([col])])
            new = np.linalg.matrix_rank(test, tol=1e-9)
            if new > rank and (best is None or new > best[0]):
                best = int(new), j, test
        if best is None:
            break
        rank, j, rows = best
        kept.append(j)
        history.append(rank)
    return rows, kept, history


def local_fit(rows, values):
    if np.linalg.matrix_rank(rows, tol=1e-9) != 16:
        return None
    y = np.concatenate([np.zeros(len(rows)-values.size), values.ravel()])
    a, *_ = np.linalg.lstsq(rows, y, rcond=1e-10)
    if np.max(abs(rows@a-y)) > 1e-8:
        return None
    return a.reshape(4, 4)


def vandermonde(phases):
    return np.array(phases, dtype=complex)[:, None] ** np.arange(-4, 5)


def conditions(x):
    v = spectral() @ x
    return [float(np.linalg.cond(v[block])) for block in BLOCKS]


def fit(x, y, phases, tolerance=1e-8):
    """Return the whole linear map in real coordinates or abstain.

    A seed yields one vector in each weight block. Separate the nine powers by
    interpolation, then solve for the columns in each block by least squares.
    """
    if x.shape != y.shape or x.shape[0] != 256 or x.shape[1] < max(map(len, BLOCKS)):
        return None
    phases = list(phases)
    v = vandermonde(phases)
    if len(phases) != 9 or np.linalg.matrix_rank(v, tol=1e-9) != 9:
        return None
    rotated = [fourth(target(z.real, z.imag)) @ y for z in phases]
    responses = np.linalg.solve(v, np.stack(rotated).reshape(9, -1)).reshape(9, *y.shape)
    d = spectral()
    seeds = d @ x
    answer = np.zeros((256, 256), complex)
    for part, block in zip(responses, BLOCKS):
        columns, _, rank, _ = np.linalg.lstsq(seeds[block].T, part.T, rcond=1e-10)
        if rank < len(block):
            return None
        answer[:, block] = columns.T
    real = answer @ d
    if np.max(abs(real.imag)) > tolerance or np.max(abs(real.real @ x-y)) > tolerance:
        return None
    return real.real

def dense_fit(x, y, phases):
    """A second solve using only the two real orbit matrices, no weight basis."""
    left = np.column_stack([fourth(wave(z.real, z.imag)) @ x for z in phases])
    right = np.column_stack([fourth(target(z.real, z.imag)) @ y for z in phases])
    transpose, _, rank, sv = np.linalg.lstsq(left.T, right.T, rcond=1e-10)
    if rank < 256 or np.max(abs(transpose.T @ left-right)) > 1e-8:
        return None
    return transpose.T, float(sv[0]/sv[-1])

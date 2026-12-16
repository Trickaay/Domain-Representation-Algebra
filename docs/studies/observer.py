"""Receiver design from measurements. No geometry, latent clock or trial labels here."""
import numpy as np


def span(releases, noise):
    # Each column is one time trace at a port on a release.
    X = releases.transpose(1, 0, 2).reshape(releases.shape[1], -1)
    u, s, _ = np.linalg.svd(X, full_matrices=False)
    cutoff = 3*noise*sum(np.sqrt(X.shape))
    return u[:, s > cutoff]


def design(old, pilots, noise):
    U = span(old, noise)
    projected = pilots - np.einsum("tk,skj->stj", U, np.einsum("tk,stj->skj", U, pilots))
    X = projected.reshape(-1, pilots.shape[2])
    _, s, vt = np.linalg.svd(X, full_matrices=False)
    limit = 3*noise*sum(np.sqrt(X.shape))
    w = vt[0] if s[0] > limit else None
    if w is not None:
        w = w*np.sign(w[np.argmax(abs(w))])
    return w, U.shape[1], float(s[0]/limit)


def clocks(measured, noise):
    U = span(measured, noise)
    F = np.linalg.lstsq(U[:-1], U[1:], rcond=None)[0]
    roots = np.linalg.eigvals(F)
    times = sorted(float(-1/np.log(r.real)) for r in roots if abs(r.imag) < 1e-8 and 0 < r.real < 1)
    return U.shape[1], times


def predict(train, labels, first_eight):
    X = train[:, :8, :].reshape(len(train), -1)
    M = np.linalg.lstsq(X, labels, rcond=0.02)[0]
    return first_eight.reshape(len(first_eight), -1) @ M

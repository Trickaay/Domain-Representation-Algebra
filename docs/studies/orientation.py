"""Optional 512-bit interval replay. Requires python-flint. No integration or network."""
from pathlib import Path
import argparse
from hashlib import sha256
import json
from flint import acb, arb, ctx
from marking import C

ROOT = Path(__file__).resolve().parent


def calculate():
    if not __debug__:
        raise RuntimeError("Run without -O")
    ctx.prec = 512
    data = (ROOT / "orientation-input.json").read_bytes().replace(b"\r\n", b"\n")
    u = [acb(arb(z["real"]), arb(z["imaginary"])) for z in json.loads(data)["u"]]
    T = [u[3]/u[0]+3, u[2]/u[0]+1]
    assert T[0].overlaps(-T[1].conjugate()) and all(t.imag > 0 for t in T)
    # C9 split marking. Do not replace the fourth entry with a predicted product.
    target = [sum(int(C[i, j])*u[i] for i in range(4)) for j in range(4)]
    assert u[0].real < 0 and u[0].imag.contains(0)
    r = (-140721+arb(19796399841).sqrt())/64
    d = -9*arb(140625)*r/32
    P = r**4+8*r**3+30*r**2+36*r+9
    Q = P+r**3
    alpha = -3*P/(r**4*(r+3)**2)
    gamma = 2*(r**2-6*r-3)*Q/(r**6*(r+3)**3)
    pi = P**3/(27*r**6*(r+3)**3*(3*r+1))
    sigma = 2*(3*r**4+40*r**3+90*r**2+108*r+27)/(27*r**3)
    w = pi/(pi-sigma+1)
    L = alpha/(-27*w)
    m = gamma/(54*w)
    eta = m/L
    assert d > 0 and m < 0 and eta < 0
    assert (eta**3-m).contains(0) and (eta**2-L).contains(0)
    im = acb(0, 1)
    root = im*(-m).sqrt()
    # Adjoint on forms, C8 degree and C3 pullback with the twist.
    scale = (144/(-8*im))*(-4*eta/root)/d.sqrt()/48
    assert scale.real > 0 and scale.imag.contains(0)
    omega = []
    for tau, sign in zip(T, (1, -1)):
        J = acb(sigma, sign*(4*pi-sigma**2).sqrt())/2
        a, b = -3*J/(J-1), -2*J/(J-1)
        g2, g3 = tau.elliptic_invariants()
        om = (3*g3/(2*g2)).sqrt()
        assert om.real > 0
        assert (g2/om**4+4*a).contains(0) and (g3/om**6+4*b).contains(0)
        assert (tau.modular_j()-1728*J).contains(0)
        omega.append(om)
    assert omega[0].overlaps(omega[1].conjugate())
    Z = scale*2*omega[0]*2*omega[1]
    periods = [Z, Z*T[1], Z*T[0], Z*T[0]*T[1]]
    assert Z.real > 0
    tests = []
    for f in (1, -1):  # first pair of cycles
        for g in (1, -1):  # second pair
            for b in (1, -1):  # root of m
                for h in (1, -1):  # root of d
                    alt = (144/(-8*im))*(-4*eta/(b*root))/(h*d.sqrt())/48
                    O = [2*f*omega[0], 2*f*omega[0]*T[0]]
                    V = [2*g*omega[1], 2*g*omega[1]*T[1]]
                    predicted = [alt*x*y for x in O for y in V]
                    hits = [[a.overlaps(j*t) for a,t in zip(predicted, target)] for j in (1, -1)]
                    assert sum(map(all, hits)) == 1 and sum(map(sum, hits)) == 4
                    tests.append(dict(signs=[f,g,b,h], plus=sum(hits[0]), minus=sum(hits[1])))
    # Publish coarse bounds verified by strict comparisons, independent of printer precision.
    assert abs(Z+target[0]) < arb("1e-40") and abs(Z-target[0]) > arb("0.85")
    assert all(abs(z+t) < arb("1e-40") and abs(z-t) > arb("0.65")
               for z,t in zip(periods, target))
    def box(z):
        k = 10**14
        vals = [int(float(a)*k) for a in [z.real, z.imag]]
        assert all(abs(a*k-n) < 2 for a,n in zip([z.real,z.imag], vals))
        return vals
    return dict(input_sha256=sha256(data).hexdigest(), bits=ctx.prec,
                box_units="1e-14", box_radius_per_axis=2, K=box(scale),
                first_dx_over_y=[box(2*o) for o in omega],
                product_transport=[box(z) for z in periods], C_transpose_u=[box(t) for t in target],
                max_abs_sum_below="1e-40", min_abs_difference_above="0.65",
                sign_order=["first pair", "second pair", "sqrt(m)", "sqrt(d)"], tests=tests)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--check", action="store_true")
    dest = ROOT / "orientation.json"
    result = calculate()
    if cli.parse_args().check:
        if json.loads(dest.read_text("utf8")) != result:
            raise SystemExit("Interval result changed")
    else:
        dest.write_text(json.dumps(result, indent=1)+"\n", encoding="utf8", newline="\n")
    print("PASS | 4 transported periods across 16 sign assignments", result["tests"][0])

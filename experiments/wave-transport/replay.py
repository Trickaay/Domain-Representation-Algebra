"""Reproduce the wave transport study from the published, local inputs.

Default: run the standard-library checks and inspect the archived compiler
receipt. Add --simulate and --waves for the two NumPy runs and --lean PATH to
actually compile every theorem and reject the deliberate counterclaims.
"""
import argparse
from hashlib import sha256
import json
from math import isclose
from pathlib import Path
import subprocess
import sys

from coordinates import HERE, check, checks_on_target
from curves import arithmetic
from paths import transport, serial
from projection import orbit_ranks, compression
from orders import survey
from seeds import select, exact_family
import axes
import six
import annulus
import lift
import harmonics
import caps
import depth
import overlay
import torus
import unwind
import quarter
import dynamics
import matcheck
import certificates
import cone
import density
import dirac
import feasibility
import geometry9
import homology
import kernel
import moments
import period
import pathsign
import planar
import seven


def exact():
    """Rebuild discrete outputs. Phase roundoff checks are separate diagnostics."""
    powers = json.loads((HERE/'waves/summary.json').read_bytes())
    counts = [r['sweep'] for r in powers['media'].values()]
    trials = {tag: sum(n[tag]['trials'] for n in counts) for tag in ('clean', 'noisy')}
    check(trials == {'clean': 600, 'noisy': 152}, 'expected wave archive')
    check(powers['clock']['1']['edge'] is None and powers['clock']['24']['sign'] == [1]*3,
          'observable vs withheld sign')
    result = dict(inputs={p.name: sha256(p.read_bytes()).hexdigest()
                          for p in sorted((HERE/'inputs').iterdir()) if p.is_file()},
                  stored_wave_trials=trials, target=checks_on_target(), arithmetic=arithmetic(),
                  periods=period.audit(), planar=planar.audit(), dirac=dirac.audit(),
                  axes=axes.audit(), six=six.audit(), annulus=annulus.audit(), lift=lift.audit(),
                  harmonics=harmonics.audit(), caps=caps.audit(),
                  depth=depth.audit(), overlay=overlay.audit(), torus=torus.audit(),
                  unwind=unwind.verify(), quarter=quarter.audit(), pathsign=pathsign.audit(),
                  geometry9=geometry9.audit(),
                  matrix_check=matcheck.audit(), dynamics=dynamics.audit(),
                  paths=transport(), serial=serial(), orders=survey(), space=orbit_ranks(),
                  projection=compression(), cone=cone.boundary(), feasibility=feasibility.audit(),
                  witness=seven.boundary(), collisions=certificates.audit(),
                  hom=homology.audit(), moments=moments.audit(), density=density.audit(),
                  probes=select(),
                  analytic=exact_family())
    check([list(menu) for menu in result['collisions']['minimal']] ==
          result['witness']['supplements'], 'seven-word schedules')
    check(all(set(menu) <= set(result['projection']['word_menu'])
              for menu in result['collisions']['minimal']), 'projection covers both schedules')
    check(result['space']['multiplicities'] == result['probes']['ranks'] and
          result['analytic']['maximum'] == result['target']['central'], 'calibration rank')
    check(result['paths']['empirical_pairs'] == 0 and
          result['paths']['recovered_empirical_map'] is None, 'unmeasured pairing')
    return result


def packed(report):
    return (json.dumps(report, sort_keys=True, indent=2, allow_nan=False,
                       ensure_ascii=False)+'\n').encode()


def compare(actual, expected, path='simulation'):
    if isinstance(expected, dict):
        check(type(actual) is dict and set(actual) == set(expected), path)
        for key, value in expected.items():
            compare(actual[key], value, path+'/'+key)
    elif isinstance(expected, list):
        check(type(actual) is list and len(actual) == len(expected), path)
        for i, (a, b) in enumerate(zip(actual, expected, strict=True)):
            compare(a, b, path+'/'+str(i))
    elif type(expected) is float:
        # Roundoff varies by BLAS. The simulator also checks independent
        # tolerances, including a nonzero gap for the 69-pair rival.
        check(type(actual) is float and isclose(actual, expected, rel_tol=2e-7, abs_tol=2e-10),
              (path, actual, expected))
    else:
        check(type(actual) is type(expected) and actual == expected, (path, actual, expected))


def verify_manifest(folder=HERE):
    listing = folder/'SHA256SUMS'
    seen = set()
    for row in listing.read_text('utf8').splitlines():
        digest, name = row.split('  ', 1)
        p = folder/name
        check(name not in seen and p.resolve().is_relative_to(folder.resolve()) and p.is_file(),
              'invalid manifest path '+name)
        check(sha256(p.read_bytes()).hexdigest() == digest, 'file changed '+name)
        seen.add(name)
    files = {p.relative_to(folder).as_posix() for p in folder.rglob('*')
             if p.is_file() and p != listing and '__pycache__' not in p.parts
             and p.name not in {'.DS_Store', 'Thumbs.db'}}
    check(files == seen, ('unlisted or missing files', files ^ seen))
    print('Digest check:', len(seen), 'files')


def reports(name, data, dest=None):
    snapshot = packed(data)
    if dest:
        with (dest/name).open('xb') as stream:
            stream.write(snapshot)
    elif name == 'exact.json':
        check(snapshot == (HERE/'results'/name).read_bytes(), 'exact report mismatch')
    else:
        compare(json.loads(snapshot), json.loads((HERE/'results'/name).read_bytes()))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--simulate', action='store_true', help='fit synthetic paired examples (NumPy)')
    ap.add_argument('--waves', action='store_true', help='replay prior wave acquisition (NumPy)')
    ap.add_argument('--lean', type=str, metavar='PATH', help='run installed Lean 4.36.0')
    ap.add_argument('--write-new', type=Path, metavar='DIRECTORY',
                    help='generate reports in a new directory instead of comparing saved reports')
    args = ap.parse_args()
    if args.write_new:
        args.write_new.mkdir(parents=True, exist_ok=False)
    else:
        verify_manifest()
    result = exact()
    reports('exact.json', result, args.write_new)
    print('Power words 81 | additional direct words for witness 7, coefficients 43, full table 175')
    print('Transport: 256 ambient, 70 central, 4 fixed | no measured pairs, map undetermined')
    print('Orders: 83,521 candidates, 256 clock matches, 16 after a curved prefix', flush=True)
    print('Power settings: shared rotations 243, shared with gain 255, six independent 256')
    print('Free Dirac profiles: same local bilinears, coflow and counterflow both possible')
    print('Phase lift: one ring 81, common latitudes 189, independent endpoints 256')
    print('Free phase gradient: identified when scalar is nonzero, equatorial control ambiguous')
    print('Harmonics: joint 256, diagonal 25, 27 coupled columns with nonzero projection')
    print('Caps: 648 labels, 514 glued sites, 289 planar sites, 2 of 56 apex matches per cap')
    print('Three cube turns: 35, 69, 81. Tied depths: 66 + 15. Two-loop cap signatures: 33')
    print('Degree eight at 48/52: raw Kagome 81, coarse 54, clock 9. Unknots 80 and 81')
    print('Winding with nine required marks: signed 9, squared 25 on saved walks, 17 on rivals')
    print('Quarter steps: 36 phase addresses. Nine native angles plus two further phases give rank 11')
    print('Winding: 32 exact polygon checks. Winding sign and local half-phase vary independently')
    print('Register 9: three geometric labels on 36 phases. Angular probe 0-1-3, order 7, seven extra sites.')
    if args.simulate:
        from simulation import run
        sim = run()
        reports('simulation.json', sim, args.write_new)
        for name in ['sound','light']:
            r = sim['geometry9'][name]
            print(name, 'chart lines', r['lines'], 'wrong or missing',r['wrong_or_missing'],
                  'lines needing a second gap',r['gap_retries'])
            forecast=sim['prediction'][name]
            print(name,'held-out signed returns',forecast['signed_returns'],
                  'maximum error',forecast['max_return_error'],'independent angles',forecast['withheld_pickups'])
        for m in ['sound', 'light']:
            print(m, 'synthetic paired control, maximum held-out error',
                  max(sim[m]['kagome_error'], sim[m]['serial_error']))
    elif not args.write_new:
        sim = json.loads((HERE/'results/simulation.json').read_bytes())
        check(sim['pairs_from_instruments'] == 0 and sim['local']['no_pairs'] == 'underdetermined',
              'interpretation of paired control')
    if args.waves:
        subprocess.run([sys.executable, '-B', '-u', str(HERE/'waves/experiment.py')], check=True)
    if args.write_new and args.lean:
        kernel.verify(args.lean, args.write_new/'lean.json')
    elif not args.write_new:
        kernel.verify(args.lean)
    print('New reports generated.' if args.write_new else 'Requested checks passed.')


if __name__ == '__main__':
    main()

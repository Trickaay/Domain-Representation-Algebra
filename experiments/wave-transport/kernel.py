"""Compile the proof inventory in a clean folder. Check every dependency line.

Accept negative examples only when Lean's decision procedure proves falsity
at the expected lines. Timeouts and syntax, import or tactic failures do not count.
"""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

from coordinates import check, HERE

FLAGS = ['-j1', '-M2100', '-DwarningAsError=true']
SEQUENCE = ['Waves', 'Products', 'Rivals', 'Schedule', 'Pivot', 'Limit', 'Trace', 'Interior',
            'GoodPlace', 'Reconstruction', 'AllLengths', 'Fixed', 'Bridge', 'Cone',
            'Counting', 'Orders', 'Interpolation', 'Covariance', 'FiniteActions', 'Walk',
            'Threshold', 'Corners', 'Seven', 'Moments', 'Homology', 'Orbit', 'RationalGrid', 'Periods',
            'Planar', 'Dirac', 'Gordon', 'Axes', 'Six', 'Annulus', 'Beat',
            'Hopf', 'Fibre', 'Latitude', 'LiftClock', 'Visibility',
            'HarmonicGram', 'Angular', 'Coupling', 'Caps',
            'Depth', 'Exposure', 'Overlay', 'BlockInverse', 'Resonance', 'Interaction', 'Torus', 'Unwind', 'Quarter', 'PathSign', 'Geometry9', 'AngularSample', 'Predict']
CONTROLS = {'WaveFalse': 16, 'FixedFalse': 6, 'ProjectorFalse': 8, 'TransportFalse': 12,
            'BoundaryFalse': 8, 'HomFalse': 4, 'OrbitFalse': 6, 'PeriodFalse': 6, 'PlanarFalse': 8,
            'DiracFalse': 9, 'AxesFalse': 8, 'AnnulusFalse': 14, 'FibreFalse': 16,
            'AngularFalse': 17, 'DepthFalse': 26, 'UnwindFalse': 10, 'QuarterFalse': 12, 'PathSignFalse': 4, 'Geometry9False': 12, 'AngularSampleFalse': 8, 'PredictFalse': 4}
PATH = HERE/'results/lean.json'


def digest(f):
    return sha256(f.read_bytes()).hexdigest()


def inventory():
    goods = [HERE/'proofs'/f'{n}.lean' for n in SEQUENCE]
    bad = [HERE/'controls'/f'{n}.lean.txt' for n in CONTROLS]
    check(set((HERE/'proofs').glob('*.lean')) == set(goods), 'unlisted proof')
    check(set((HERE/'controls').glob('*.txt')) == set(bad), 'unlisted negative control')
    pin = HERE/'lean-toolchain'
    check(pin.read_text().strip() == 'leanprover/lean4:v4.36.0', 'unexpected pin')
    hashes = {f.relative_to(HERE).as_posix(): digest(f) for f in [pin, *goods, *bad]}
    names, denied, available = [], {}, {'Std'}
    for f in [*goods, *bad]:
        code = f.read_text('utf8')
        imports = re.findall(r'^import (.+)$', code, re.M)
        check(imports and set(imports) <= available, ('imports', f.name, imports))
        check(not re.search(r'\b(sorry|admit|unsafe|axiom|native_decide|partial|implemented_by|'
                            r'run_tac|extern|implementedBy|sorryAx)\b', code), f.name)
        if f in goods:
            available.add(f.stem)
            group = [f.stem+'.'+s for s in re.findall(r'^theorem (\S+)', code, re.M)]
            check(re.findall(r'^#print axioms (\S+)', code, re.M) == group,
                  ('declaration inventory', f.name))
            names.extend(group)
        else:
            name = f.name.split('.')[0]
            denied[name] = [i for i, s in enumerate(code.splitlines(), 1) if s.startswith('theorem ')]
            check(len(denied[name]) == CONTROLS[name], f.name)
    check(len(names) == len(set(names)), 'duplicate name')
    return goods, bad, hashes, names, denied


def inspect(receipt, inv):
    _, _, hashes, names, denied = inv
    check(receipt['source_sha256'] == hashes, 'Lean source digest')
    check(receipt['accepted'] == len(names) and receipt['denied'] == sum(CONTROLS.values()),
          'wrong theorem totals')
    check('version 4.36.0,' in receipt['version'] and receipt['flags'] == FLAGS, 'version flags')
    check(len(receipt['dependencies']) == len(names), 'unexpected compiler output')
    for name, line in zip(names, receipt['dependencies'], strict=True):
        check(line.startswith("'"+name+"' "), (name, line))
        desc = line.split("' ", 1)[1]
        if desc != 'does not depend on any axioms':
            deps = re.fullmatch(r'depends on axioms: \[([a-zA-Z., ]+)\]', desc)
            check(deps and set(deps[1].split(', ')) <= {'propext', 'Quot.sound', 'Classical.choice'},
                  line)
    check(set(receipt['controls']) == set(denied), 'control inventory')
    for name, expected in denied.items():
        text = '\n'.join(receipt['controls'][name])
        pattern = (r'^'+name+r'\.lean:(\d+):\d+: error: Tactic `decide` proved that the proposition'
                   r'\n.+?\nis false$')
        reported = list(map(int, re.findall(pattern, text, re.M | re.S)))
        check(reported == expected and text.count('error') == len(expected),
              ('unexpected control failure', name, reported, text[:900]))


def live(executable, inv):
    binary = shutil.which(executable)
    check(binary, 'Pass an installed Lean 4.36.0 executable with --lean')
    binary = str(Path(binary).resolve())
    goods, bad, hashes, names, denied = inv
    with tempfile.TemporaryDirectory(prefix='DraWave_') as folder:
        env = {k: v for k, v in os.environ.items() if not k.startswith('LEAN_')}
        env['LEAN_PATH'] = folder
        shutil.copyfile(HERE/'lean-toolchain', Path(folder)/'lean-toolchain')

        def run(*args, ok=True):
            p = subprocess.run([binary, *args], cwd=folder, env=env, encoding='utf8',
                               stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=360)
            check((p.returncode == 0) == ok, (p.returncode, p.stdout[:1400]))
            return p.stdout.strip()

        version = run('--version')
        check('version 4.36.0,' in version, version)
        lines, controls = [], {}
        for src in goods:
            shutil.copyfile(src, Path(folder)/src.name)
            out = run(*FLAGS, '-o', src.stem+'.olean', src.name)
            lines.extend(out.splitlines())
            print(src.name, len(out.splitlines()), flush=True)
        for src in bad:
            name = src.name.split('.')[0]
            shutil.copyfile(src, Path(folder)/(name+'.lean'))
            controls[name] = run(*FLAGS, name+'.lean', ok=False).splitlines()
            print(name, 'checking rejection locations', flush=True)
    check(hashes == inventory()[2], 'proof files changed while the compiler was running')
    evidence = dict(version=version, executable_sha256=digest(Path(binary)), flags=FLAGS,
                    accepted=len(lines), denied=sum(map(len, denied.values())), dependencies=lines,
                    controls=controls, source_sha256=hashes)
    inspect(evidence, inv)
    return evidence


def verify(lean=None, write=None):
    inv = inventory()
    if write:
        receipt = live(lean or 'lean', inv)
        with Path(write).open('xb') as out:
            out.write((json.dumps(receipt, indent=2, sort_keys=True, ensure_ascii=False)+'\n').encode())
    else:
        receipt = json.loads(PATH.read_bytes())
        inspect(receipt, inv)
        if lean:
            current = live(lean, inv)
            for k in ['flags', 'source_sha256', 'accepted', 'denied', 'dependencies']:
                check(receipt[k] == current[k], 'compiler replay mismatch at '+k)
    print('Lean', 'fresh run' if lean or write else 'saved evidence only',
          receipt['accepted'], 'theorems and', receipt['denied'], 'false claims rejected')


if __name__ == '__main__':
    arg = argparse.ArgumentParser(description=__doc__)
    arg.add_argument('--lean', help='Lean binary or command name')
    arg.add_argument('--write', type=Path, help='run and save to a new file, never overwrite')
    a = arg.parse_args()
    verify(a.lean, a.write)

"""Offline checks for the DRA research edition. Run with Python 3.10+."""
from hashlib import sha256
from html.parser import HTMLParser
from itertools import product
from pathlib import Path
from urllib.parse import unquote, urlsplit
import json
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
STUDIES = ROOT/'docs/studies'
CLOSURE = ROOT/'experiments/closure'
if not __debug__ or sys.version_info < (3, 10):
    raise SystemExit('Run with Python 3.10+ and assertions enabled.')


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


class Links(HTMLParser):
    def __init__(self, source):
        super().__init__()
        self.refs = []
        self.ids = set()
        self.feed(source)
        self.close()

    def handle_starttag(self, tag, attrs):
        for name, value in attrs:
            if name == 'id':
                assert value not in self.ids, ('Duplicate HTML ID', value)
                self.ids.add(value)
            if name in ('href', 'src'):
                self.refs.append(value)


def check_links():
    # Restrict the check to this edition. Local scratch files should not affect it.
    tracked = ['case-studies', 'contracts', 'docs', 'evidence', 'examples',
               'experiments', 'research', 'tests']
    pages = list(ROOT.glob('*.md'))
    for name in tracked:
        pages.extend((ROOT/name).rglob('*.md'))
        pages.extend((ROOT/name).rglob('*.html'))
    html = {p: Links(p.read_text('utf8')) for p in pages if p.suffix == '.html'}
    errors, count = [], 0
    for p in pages:
        refs = html[p].refs if p in html else re.findall(r'\]\(([^)\n]+)\)', p.read_text('utf8'))
        for href in refs:
            uri = urlsplit(href)
            if uri.scheme or uri.netloc:
                assert uri.scheme == 'https', (p, href)
                prefix = '/Trickaay/Domain-Representation-Algebra/'
                if uri.netloc != 'github.com' or not uri.path.startswith(prefix):
                    continue
                m = re.match(r'(?:blob|tree)/main/(.+)', uri.path[len(prefix):])
                if not m:
                    continue
                target = ROOT/unquote(m[1])
            else:
                target = (p.parent/unquote(uri.path)).resolve() if uri.path else p
                if p in html:
                    assert target.is_relative_to(ROOT/'docs'), (p, href)
            count += 1
            if not target.is_relative_to(ROOT) or not target.exists():
                errors.append((str(p.relative_to(ROOT)), href))
            elif target in html and uri.fragment and uri.fragment not in html[target].ids:
                errors.append((str(p.relative_to(ROOT)), href))
            elif target.name not in {x.name for x in target.parent.iterdir()}:
                errors.append((str(p.relative_to(ROOT)), href))
    assert not errors, errors
    print(f'Checked {count} repository links across {len(pages)} pages')


def check_examples():
    assert digest(ROOT/'contracts/ternary-fields/TVA_TERNARY_FIELD_CONTRACT_v0_1.md') == (
        '620d7784602ab2b7c37f4cf4df2f7d9be8bada1afa1f4cc5c3fcb785e332bbb3')
    for name in ['docs/verify.py', 'experiments/closure/observe.py',
                 'docs/paired/transport.py', 'docs/paired/build.py', 'docs/unpaired/build.py',
                 'docs/uncertainty/clock_check.py', 'docs/uncertainty/build.py',
                 'docs/curvature/build.py', 'docs/exchange/build.py']:
        subprocess.run([sys.executable, '-B', str(ROOT/name)], check=True)
    triples = json.loads((ROOT/'docs/triples.json').read_text('utf8'))
    inputs = json.loads((CLOSURE/'inputs.json').read_text('utf8'))
    assert inputs['differences'] == [r['d'] for r in triples['rows']]
    x = (1, -2, 4)
    L = ((2, -2, 0), (-2, 5, -3), (0, -3, 3))
    edge = sum(w*(a-b)**2 for w, a, b in zip((2, 3), x, x[1:]))
    matrix = sum(x[i]*L[i][j]*x[j] for i,j in product(range(3), repeat=2))
    assert edge == matrix == 2*63
    for modulus in (5, 15):
        assert next(k for k in range(1, 6) if pow(2, k, modulus) == 1) == 4
    saved = json.loads((CLOSURE/'results.json').read_text('utf8'))
    assert saved['transport']['nullities'] == [9, 1, 1]
    assert saved['transport']['trace_two_failures'] == 230
    assert saved['transport']['sign_detected_total'] == {'1': [10, 10], '2': [0, 45]}
    assert saved['five']['errors_detected_total']['4'] == [3280, 3360]
    assert saved['three']['errors_detected_total']['2'] == [0, 12]
    assert saved['cyclic']['sign_projection_rejected'] == 6
    chart = saved['split']['searches']
    assert [chart[k]['hits'] for k in ('original_1', 'original_2', 'shear_1', 'shear_2')] == [1, 2, 0, 1]
    assert chart['shear_2']['primitive'] == [{'u0*u1':'1', 'u1*u2':'-2', 'u2*u3':'1'}]
    assert (ROOT/'docs/.nojekyll').is_file()
    entries = (STUDIES/'SHA256SUMS').read_text('utf8').splitlines()
    assert len(entries) == 52
    for line in entries:
        h, name = line.split('  ')
        assert Path(name).name == name and digest(STUDIES/name) == h, name


if __name__ == '__main__':
    check_examples()
    check_links()
    print('PASS | core computations, field identity, study files and links')

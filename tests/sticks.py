"""Check the STICKS reader against the shipped manuscripts. Uses the standard library."""
import hashlib
import json
from pathlib import Path
from collections import Counter
import re

ROOT = Path(__file__).resolve().parents[1]
READER = ROOT / 'docs/sticks'
PAPERS = {'wave': ('Wave-Transport', 33), 'ring': ('Ring-Transport', 15),
          'fibre': ('Fibre-Transport', 33)}


def check_reader():
    if not __debug__:
        raise SystemExit('Enable Python assertions to check the reader.')
    text = (READER / 'content.js').read_text('utf8').strip()
    prefix = 'globalThis.STICKS_READER = '
    assert text.startswith(prefix) and text.endswith(';')
    data = json.loads(text[len(prefix):-1])
    assert data['schema'] == 'dra-reader/1'
    assert (READER / 'STICKS-DRA-Guide.pdf').read_bytes().startswith(b'%PDF-')
    assert [p['id'] for p in data['papers']] == list(PAPERS)
    questions = data['questions']
    ids = {x['id'] for x in questions}
    assert len(ids) == len(questions) and {'dra-polynomial', 'dra-sigmoid', 'dra-sigma',
        'dra-start', 'dra-hodge', 'dra-lean', 'dra-anchor'} <= ids
    assert len({x['question'].casefold() for x in questions}) == len(ids)
    assert Counter(x['action'] for x in questions) == data['actions']
    for row in questions:
        assert re.fullmatch('dra-[a-z0-9-]+', row['id'])
        assert row['section'] == 'dra' and row['keywords'] and row['reply'].strip()
        assert row['followUps'] and set(row['followUps']) <= ids - {row['id']}
        assert len(set(row['followUps'])) == len(row['followUps'])
        assert row['paper'] in PAPERS and 1 <= row['page'] <= PAPERS[row['paper']][1]
        assert row['detail'] and row['action'] in data['actions']
    expected = set()
    for p in data['papers']:
        pid = p['id']
        stem, n = PAPERS[pid]
        assert p['pdf'] == '../transport/files/' + stem + '.pdf'
        path = READER / p['pdf']
        assert hashlib.sha256(path.read_bytes()).hexdigest() == p['sha256']
        assert len(p['pages']) == n
        for i, page in enumerate(p['pages'], 1):
            assert page['title'] and page['reply'] and page['detail']
            assert page['ask'] and set(page['ask']) <= ids
            image = READER / f'pages/{pid}/{i:02}.webp'
            expected.add(image)
            raw = image.read_bytes()
            assert raw[:4] == b'RIFF' and raw[8:12] == b'WEBP'
            assert hashlib.sha256(raw).hexdigest() == page['sha256'], image
    assert expected == {p for p in (READER / 'pages').rglob('*') if p.is_file()}
    for step in data['tour']:
        assert step in ids
    assert len(set(data['tour'])) == len(data['tour']) == 12
    assert len(data['quiz']) == 6 and len(questions) == 41
    for item in data['quiz']:
        assert item['topic'] in ids and item['question'] and item['why']
        assert len(set(item['choices'])) == len(item['choices']) >= 2
        assert 0 <= item['answer'] < len(item['choices'])
    assert data['entry'] in ids and data['home'] == '../index.html'
    assert not any(p.is_symlink() for p in READER.rglob('*'))
    print(f'STICKS reader verified | {len(questions)} questions, {len(expected)} pages, '
          f'{len(data["papers"])} source PDFs')


if __name__ == '__main__':
    check_reader()

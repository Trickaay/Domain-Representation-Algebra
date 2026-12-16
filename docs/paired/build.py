"""Render the saved controls, or check them without writing."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
if not __debug__:
    raise SystemExit('Enable assertions.')
data = json.loads((ROOT/'results.json').read_text('utf8'))
assert (len(data['changed']), len(data['controls']), len(data['quadrics'])) == (24,12,24)
assert (data['test_per_direction'], data['positive'], data['negative']) == (98,8,8)
for name, action in [('changed', 'expand'), ('controls', 'retain')]:
    for game in data[name]:
        assert len(game['directions']) == 2
        for d in game['directions']:
            assert d['decision'] == action and d['unseen_errors'] == 0
            assert d['dimension'] == len(d['learned']) == 2+int(action == 'expand')
            assert (d['replies'][0] == d['replies'][1]) == (action == 'retain')
            if action == 'expand':
                assert d['extra'][0] != d['extra'][1] and d['no_new_channel'] == 'refuse'
for game in data['quadrics']:
    assert game['reciprocal'] and game['reversed_pair_also_passes']
    a, b = game['directions']
    assert a['ternary_inadequate'] != b['ternary_inadequate']
    for d in (a,b):
        assert d['single_reply_faults_detected'] == 4
        assert d['independent_bit_separates'] and d['shared_sign_error_misleads']
        assert d['extra_check_id'] not in d['training_ids']
assert data['quadrics'][0]['directions'][0]['matrix'][0] == ['1','0','2','0']
embed = json.dumps({k:data[k] for k in ('changed','controls')}, separators=(',',':'))
assert '<' not in embed
page = (ROOT/'page.in').read_text('utf8')
assert page.count('@@TRIALS@@') == 1
result = page.replace('@@TRIALS@@', embed)
out = ROOT/'index.html'
if '--write' in sys.argv:
    out.write_text(result, encoding='utf8', newline='\n')
else:
    assert out.read_text('utf8') == result, 'Page and results differ'
print('PASS | paired observer page and saved trials')

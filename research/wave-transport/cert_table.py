"""Typeset the exact launch templates from the replay input."""
from pathlib import Path
import json

HERE = Path(__file__).resolve().parent
data = HERE.parents[1]/'experiments/wave-transport/inputs/witnesses.json'


def build(path=data):
    records = json.loads(path.read_bytes())['cases']
    if len(records) != 4 or [len(r['rows']) for r in records] != [6, 13, 13, 21]:
        raise ValueError('Unexpected launch table')
    blocks = []
    for i, group in enumerate(records, 1):
        name = ', '.join(group['differ'])
        out = [r'\begin{tabular*}{\linewidth}{@{\extracolsep{\fill}}lr@{}}',
               r'\toprule',
               rf'\multicolumn{{2}}{{@{{}}l}}{{\sffamily\bfseries\color{{sea}}{i}\quad {name}}}\\',
               r'Rays & Weight\\\midrule']
        rows = group['rows']
        if sum(w for w, _ in rows) != group['weight']:
            raise ValueError('Bad mass')
        for w, letters in rows:
            out.append(rf'\texttt{{{letters}}}&{w:,}\\')
        out += [r'\midrule', 'Total & '+format(group['weight'], ',')+r'\\',
                r'\bottomrule', r'\end{tabular*}']
        blocks.append('\n'.join(out))
    return ('\n\\hfill%\n'.join(
        '\\begin{minipage}[t]{.29\\linewidth}\n\\vspace{0pt}\n'+v+'\n\\end{minipage}%'
        for v in (blocks[0]+'\n\\par\\vspace{9pt}\n'+blocks[1], blocks[2], blocks[3])) + '\n')


if __name__ == '__main__':
    (HERE/'launches.tex').write_bytes(build().encode())

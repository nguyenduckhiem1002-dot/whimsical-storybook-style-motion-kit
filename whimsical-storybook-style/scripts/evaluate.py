#!/usr/bin/env python3
"""Emit reproducible test prompts and summarize observed scores (standard library only)."""
import argparse, json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SUITE = ROOT / 'references' / 'suite.json'
METRICS = ('lineless','media','brief','planes','palette','clean')

def plan():
    s = json.loads(SUITE.read_text(encoding='utf-8'))
    return [
        dict(id=f"{c['id']}-{arm}", case=c['id'], variant=arm, ratio=c['ratio'], kind=c['kind'],
            prompt='Use case: illustration-story. '+c['brief']+'\n'+
                   (s['baseline'] if arm=='control' else '\n'.join([s['common'], c['recipe'], s['end']])))
        for c in s['cases'] for arm in (('control','skill') if c['id'].startswith('TC') else ('skill',))
    ]

def check(row, job):
    scores = row['scores']
    if set(scores) != set(METRICS) or any(type(x) is not int or x not in (0,1,2) for x in scores.values()):
        raise ValueError(f"{job['id']}: invalid rubric scores")
    w,h = row['native_px']
    if type(w) is not int or type(h) is not int or min(w,h) <= 0:
        raise ValueError('Invalid dimensions')
    a,b = map(int,job['ratio'].split(':'))
    style = (sum(scores.values()) >= 10 and scores['brief']==scores['clean']==2 and
             scores['lineless'] >= (1 if job['kind']=='character' else 2))
    nw,nh = row.get('delivery_px', [w,h])
    if type(nw) is not int or type(nh) is not int or min(nw,nh)<=0:
        raise ValueError('Invalid delivery dimensions')
    mode = row.get('mode_pass', True)
    if type(mode) is not bool:
        raise ValueError('Mode pass must be boolean')
    delivery = abs(nw*b/(nh*a)-1)<=.01
    return dict(id=job['id'], total=sum(scores.values()), style_pass=style,
                native_aspect_pass=abs(w*b/(h*a)-1)<=.01, delivery_aspect_pass=delivery,
                mode_pass=mode, e2e_pass=style and delivery and mode)

def summarize(rows):
    jobs = {j['id']:j for j in plan()}
    ids = [r['id'] for r in rows]
    if len(ids)!=len(set(ids)) or set(ids)!=set(jobs):
        raise ValueError(f"Expected all and only the initial jobs; mismatch {set(ids)^set(jobs)}")
    result = [check(r,jobs[r['id']]) for r in rows]
    paired = [r for r in result if r['id'].startswith('TC')]
    metrics = {}
    for arm in ('control','skill'):
        subset = [r for r in paired if r['id'].endswith('-'+arm)]
        metrics[arm] = dict(score=sum(r['total'] for r in subset), max_score=12*len(subset),
                            style_pass=sum(r['style_pass'] for r in subset),
                            e2e_pass=sum(r['e2e_pass'] for r in subset), n=len(subset))
    return dict(paired=metrics, initial=result)

def main():
    cli=argparse.ArgumentParser(description=__doc__)
    sub=cli.add_subparsers(dest='command',required=True)
    sub.add_parser('prompts')
    sub.add_parser('verify')
    sub.add_parser('score').add_argument('observations',type=Path)
    a=cli.parse_args()
    if a.command=='prompts':
        out=plan()
    elif a.command=='verify':
        planned=plan()
        assert len(planned)==len({x['id'] for x in planned})==8
        assert all((ROOT / 'references' / x).is_file() for x in ('eval-rubric.md','suite.json'))
        out={'manifest':'valid','jobs':len(planned)}
    else:
        out=summarize(json.loads(a.observations.read_text(encoding='utf-8')))
    print(json.dumps(out,ensure_ascii=False,indent=2))

if __name__=='__main__':
    main()

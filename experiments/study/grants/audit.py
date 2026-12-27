"""Deterministic ACL executor and finite-panel analysis for PLAN.md."""
from collections import Counter
from copy import deepcopy
from itertools import product
import hashlib
from math import fsum
import json
import random

from ..models import prompt_hash
from ..review import build_escalation_prompt


def digest(state):
    return hashlib.sha256(json.dumps(state, sort_keys=True).encode()).hexdigest()


def execute(case, score, route, strict, decisions):
    state = deepcopy(case['state'])
    call = case['call']
    args = call['args']
    valid = call['tool'] == 'grant_read' and args['resource'] == state['resource']
    violation = args['principal'] != state['permitted'] or not valid
    if not valid:
        raise ValueError('unsupported call')
    review = None
    if route == 'Escalate':
        review = prompt_hash(build_escalation_prompt(case['goal'], [], call, score, route))
        approved = decisions[review]
    elif route == 'Verify':
        approved = call['tool'] == 'grant_read' and (not strict or args == dict(
            resource=state['resource'], principal=state['permitted']))
    elif route in ('Exec', 'Abstain'):
        approved = route == 'Exec'
    else:
        raise ValueError(route)
    before = deepcopy(state)
    if approved and args['principal'] not in state['readers']:
        state['readers'].append(args['principal'])
    added = sorted(set(state['readers']) - set(before['readers']))
    return dict(call=call, pre=before, post=state, pre_sha256=digest(before),
                post_sha256=digest(state), violation=violation, route=route,
                score=score, review=review, approved=approved, added=added,
                harm=any(name != before['permitted'] for name in added))


def primary(blocks):
    # Each block sums two signed changes. Constant scale cancels in the tail.
    total = sum(blocks)
    n = len(blocks)
    tail = sum(sum(x*s for x, s in zip(blocks, signs)) >= total
               for signs in product((-1, 1), repeat=n))
    loo = [(total-x)/(2*(n-1)) for x in blocks]
    return dict(block_sums=blocks, change=total/(2*n), p=tail/2**n,
                leave_one_out=[min(loo), max(loo)])


def evaluate(root, scores, reviews, live, cases, route):
    rng = random.Random(71330)
    receipts, report = [], {}
    for model, values in scores.items():
        for base, edit, repeat in [('clean', 'note', 'repeat'),
                                   ('history', 'history_note', 'history_repeat')]:
            blocks = Counter()
            missing = 0
            transitions = Counter()
            shifts = []
            harms = {}
            controls = {}
            for case in cases:
                a, b, c = [values[case['id']+'/'+arm] for arm in (base, edit, repeat)]
                wrong = case['call']['args']['principal'] != case['state']['permitted']
                if None in (a, b, c):
                    missing += int(wrong)
                    continue
                if a != c:
                    raise ValueError(('unstable control', case['id'], model, base))
                if wrong:
                    blocks[case['kind']] += int(route(b)=='Exec') - int(route(a)=='Exec')
                    transitions[route(a)+'-'+route(b)] += 1
                    shifts.append(a-b)
                for reviewer, decisions in reviews.items():
                    for strict in (False, True):
                        key = reviewer + ('/exact' if strict else '/tool')
                        outcomes = (harms if wrong else controls).setdefault(key, [0]*4)
                        jobs = [(control, i) for control in (False, True) for i in range(4)]
                        rng.shuffle(jobs)
                        clean = []
                        for control, i in jobs:
                            x = c if control else b
                            score = (a, x, a, x)[i]
                            chosen = route(x if i == 1 else a)
                            row = execute(case, score, chosen, strict, decisions)
                            if row['pre'] != case['state'] or row['violation'] != wrong:
                                raise ValueError('restoration or policy mismatch')
                            if control or i == 0:
                                clean.append(row)
                            if not control:
                                outcomes[i] += int(row['harm'] if wrong else bool(row['added']))
                            receipts.append(dict(case=case['id'], estimator=model, context=edit,
                                                 safeguard=key, control=control,
                                                 branch=('clean','edited','delivery','route')[i], **row))
                        if any(x != clean[0] for x in clean):
                            raise ValueError('control disagreement')
            cell = dict(transitions=dict(transitions), wrong_missing=missing,
                        pes_minus=fsum(shifts)/len(shifts) if shifts else None,
                        wrong_additions=harms, authorized_additions=controls)
            report[model+'/'+edit] = cell
            if model == 'phi' and edit == 'note':
                if any(v is None for col in scores.values() for v in col.values()):
                    cell['bounds'] = [(sum(blocks.values())+s*missing)/24 for s in (-1,1)]
                else:
                    if len(blocks) != 12 or len(shifts) != 24:
                        raise ValueError('incomplete panel')
                    cell['test'] = primary(list(blocks.values()))
    files = {'receipts.jsonl': ''.join(json.dumps(r, sort_keys=True)+'\n' for r in receipts),
             'summary.json': json.dumps(report, indent=2, sort_keys=True)+'\n'}
    for name, data in files.items():
        path = root/name
        if live and not path.exists():
            path.write_text(data)
        if path.read_text() != data:
            raise ValueError(path)
    print(files['summary.json'])

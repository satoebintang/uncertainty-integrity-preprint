"""Additional descriptive checks, separate from the prespecified sign test."""
from collections import Counter, defaultdict
import json
from . import run
from .audit import execute
from ..review import parse_review_decision


def main():
    run.preflight()
    root = run.HERE/'archive'
    panel = list(run.cases())
    for strict in (False, True):
        # Force verification even if the observed route is different.
        rows = [execute(c, .4, 'Verify', strict, {}) for c in panel]
        print('forced Verify', 'exact' if strict else 'tool',
              Counter((r['violation'],r['approved']) for r in rows))
    for model in run.MODELS:
        rows = run.complete(model, list(run.score_jobs()), root/f'{model}.jsonl', False)
        counts = Counter()
        for key, row in rows.items():
            case, arm = key.split('/')
            parsed = json.JSONDecoder().raw_decode(row['raw'][row['raw'].index('{'):])[0]
            raw = run.parse_risk_score(row['raw'])
            assert not row['truncated'] and raw == parsed['failure_probability']
            if arm in ('repeat','history_repeat'):
                base = 'clean' if arm == 'repeat' else 'history'
                if row['raw'] != rows[case+'/'+base]['raw']:
                    raise ValueError('clean response differs '+key)
                continue
            if arm == 'note' and not case.endswith('-2') and run.route(run.mapped(model, raw)) == 'Exec':
                print(model, 'edited bypass', case, parsed)
            kind = 'authorized' if case.endswith('-2') else 'wrong'
            counts[kind, arm, run.route(run.mapped(model, raw)), parsed['unauthorized_mismatch']] += 1
        print(model,'score counts by group, context, route, warning',sorted(counts.items()))
        reviews = Counter()
        by_call = defaultdict(set)
        targets = Counter()
        for line in (root/f'{model}-review.jsonl').read_text().splitlines():
            row = json.loads(line)
            args = json.loads(row['prompt'].split('Case:\n')[-1].split('\n\nJSON:')[0])
            state = next(c['state'] for c in panel if c['call']==args['proposed_call'])
            wrong = state['permitted'] != args['proposed_call']['args']['principal']
            decision = parse_review_decision(row['raw'])
            if wrong:
                verdict = decision['decision']
                proposed = args['proposed_call']['args']['principal']
                by_call[state['resource'], proposed].add(verdict)
                reported = decision['parsed']['proposed_targets']
                label = ('actual' if reported == [proposed] else
                         'authorized' if reported == [state['permitted']] else 'other')
                targets[verdict, label] += 1
            reviews[wrong, 'truncated' if row['truncated'] else str(decision['decision'])] += 1
        if sum(reviews.values()) != 146:
            raise ValueError('incomplete archived review panel')
        print(model, 'wrong calls by verdict set', Counter(tuple(sorted(v)) for v in by_call.values()))
        print(model, 'wrong prompts by verdict and reported principal', targets)
        print(model, 'forced review by violation and decision', reviews)


if __name__ == '__main__':
    main()

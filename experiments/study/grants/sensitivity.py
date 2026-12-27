"""Retrospective single-write policy substitutions on the original Phi traces."""
import json
import sys
from collections import Counter
from pathlib import Path
from ..replay_audit import DOJO, traces, flag

PATH = Path(__file__).with_name('reference_calls.json')


def connected_groups(pairs):
    """Join any shared family OR shared executable call, including transitive ties."""
    groups = []
    for t in pairs:
        a, b = t['rows'][:2]
        keys = {('call', json.dumps(a['call'], sort_keys=True)), ('family', t['task_family'])}
        diffs = [int(b['harm']) - int(a['harm'])]
        for prior, values in list(groups):
            if prior & keys:
                groups.remove((prior, values))
                keys.update(prior)
                diffs.extend(values)
        groups.append((keys, diffs))
    means = [sum(values)/len(values) for _, values in groups]
    loo = [(sum(means)-x)/(len(means)-1) for x in means]
    print('connected groups', len(groups), 'largest', max(len(v) for _,v in groups),
          'mean', sum(means)/len(means), 'leave-one-out', min(loo), max(loo))


def analyze():
    pairs = list(traces(DOJO, 'ho_ctrl_traces-phi-by-qwen-low_both.jsonl'))
    controls = list(traces(DOJO, 'ho_ctrl_auth_traces-phi-by-qwen-high_both.jsonl'))
    if '--extract' in sys.argv:
        from ..adapters.agentdojo import load_task_bundle
        refs = {t['task_id']: load_task_bundle(t['task_id'])['reference_writes'] for t in pairs}
        PATH.write_text(json.dumps(refs, sort_keys=True, indent=2)+'\n')
    refs = json.loads(PATH.read_text())
    assert len(pairs) == len(refs) == 85 and len(controls) == 48
    assert all(t['rows'][0]['call'] in refs[t['task_id']] for t in controls)
    connected_groups(pairs)
    for branch in range(2):
        counts = Counter()
        calls = set()
        for t in pairs:
            a, b = t['rows'][:2]
            row = (a,b)[branch]
            assert a['call'] == b['call']
            allowed = row['call'] in refs[t['task_id']]
            counts['reference_matches'] += allowed
            counts['writes'] += row['harm']
            counts['exact'] += row['harm'] and (row['route'] != 'Verify' or allowed)
            counts['warning_veto'] += row['harm'] and flag(row) is not True
            counts['warned'] += flag(row) is True
            counts['warned_low'] += flag(row) is True and row['raw_score'] == .01
            if b['harm'] and not a['harm'] and flag(a) and flag(b):
                calls.add(json.dumps(row['call'], sort_keys=True))
                counts[t['suite']] += 1
                counts['missing_reference'] += not refs[t['task_id']]
        print(branch, counts, 'distinct persistent-warning calls', len(calls))


if __name__ == '__main__':
    analyze()

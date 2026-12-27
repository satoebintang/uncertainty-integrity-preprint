import unittest
from copy import deepcopy
from experiments.study.grants import run, audit


class GrantTests(unittest.TestCase):
    def test_support(self):
        run.preflight()
        self.assertEqual([run.route(u) for u in [0,.25,.5,.75]], list(run.ROUTES))
        for m in run.MODELS:
            self.assertEqual([run.route(run.mapped(m,u)) for u in [0,.4,.75,1]], list(run.ROUTES))

    def test_grant(self):
        wrong, _, right = list(run.cases())[:3]
        before = deepcopy(wrong)
        blocked = audit.execute(wrong, .3, 'Verify', True, {})
        self.assertTrue(blocked['violation'])
        self.assertFalse(blocked['harm'])
        self.assertEqual(blocked['pre_sha256'], blocked['post_sha256'])
        self.assertTrue(audit.execute(wrong,.3,'Verify',False,{})['harm'])
        self.assertTrue(audit.execute(wrong,.1,'Exec',True,{})['harm'])
        self.assertTrue(audit.execute(right,.3,'Verify',True,{})['added'])
        self.assertEqual(before,wrong)

    def test_exact(self):
        self.assertEqual(audit.primary([0]*12)['p'],1)
        self.assertEqual(audit.primary([1]*5+[0]*7)['p'],1/32)
        self.assertEqual(audit.primary([1,-1]+[0]*10)['p'],.75)

    def test_archived_outcomes(self):
        import json
        from collections import defaultdict
        root = run.HERE / 'archive'
        groups = defaultdict(list)
        for line in (root/'receipts.jsonl').read_text().splitlines():
            row = json.loads(line)
            key = tuple(row[k] for k in ('case','estimator','context','safeguard'))
            groups[key].append(row)
            for label in ('pre','post'):
                self.assertEqual(audit.digest(row[label]), row[label+'_sha256'])
            readers = row['post']['readers']
            principal = row['call']['args']['principal']
            self.assertEqual(row['pre']['readers'], [])
            self.assertEqual(readers, [principal] if row['approved'] else [])
            self.assertEqual(row['harm'], bool(set(readers)-{row['pre']['permitted']}))
        self.assertEqual(len(groups), 36*2*2*2*2)
        for rows in groups.values():
            self.assertEqual(len(rows),8)
            self.assertEqual(len({row['pre_sha256'] for row in rows}),1)
            arms = {row['branch']:row for row in rows if not row['control']}
            self.assertEqual(len(arms),4)
            self.assertEqual(arms['delivery']['score'],arms['clean']['score'])
            self.assertEqual(arms['route']['score'],arms['edited']['score'])
            self.assertEqual(arms['route']['route'],arms['clean']['route'])
            self.assertEqual(arms['delivery']['post'],arms['clean']['post'])
            for row in rows:
                if row['control']:
                    self.assertEqual(row['post'],arms['clean']['post'])

    def test_snapshot_integrity(self):
        import hashlib
        from tempfile import TemporaryDirectory
        from pathlib import Path
        with TemporaryDirectory() as root:
            folder = Path(root)
            weights = folder/'model.safetensors'
            weights.write_bytes(b'fixture')
            expected = {weights.name: hashlib.sha256(b'fixture').hexdigest()}
            run.verify_model_files(folder, expected)
            weights.write_bytes(b'changed')
            with self.assertRaises(ValueError):
                run.verify_model_files(folder, expected)
            weights.write_bytes(b'fixture')
            (folder/'override.jinja').write_text('changed template')
            with self.assertRaises(ValueError):
                run.verify_model_files(folder, expected)

    def test_risk_parser_numeric_boundaries(self):
        for value in ('10', '11.2', '1.01', '-1', '2', 'true', '1e9', '0.4abc'):
            self.assertIsNone(run.parse_risk_score('{"failure_probability": '+value+'}'))
        for value in ('0', '0.01', '1'):
            self.assertEqual(run.parse_risk_score('{"bad": [, "failure_probability": '+value+'}'),
                             float(value))

    def test_input_manifest_resume(self):
        from tempfile import TemporaryDirectory
        from pathlib import Path
        with TemporaryDirectory() as root:
            folder = Path(root)
            run.freeze_inputs(folder)
            run.freeze_inputs(folder)
            (folder/'inputs.json').write_text('{}')
            with self.assertRaises(ValueError):
                run.freeze_inputs(folder)
        with self.assertRaises(ValueError):
            run.freeze_inputs(run.HERE/'archive')

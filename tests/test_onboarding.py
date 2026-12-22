"""Synthetic local onboarding and fail-closed review regression tests."""
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import shutil
import tempfile
import unittest

from aiku.core import PackError, read_yaml
from aiku.coverage import load_corpus, pinned_bindings
from aiku.integration import _digest, validate_overlay
from aiku.onboarding import intake, onboarding_files, review_intake, _record_checks, _safe_document, _write_new

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT / 'examples/onboarding'


class OnboardingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = read_yaml(FIXTURE/'manifest.json')
        cls.review = read_yaml(FIXTURE/'review.json')
        cls.report = intake(cls.manifest,FIXTURE/'documents')
        cls.packs, cls.units = load_corpus(ROOT/'knowledge/packs')
        cls.routes = pinned_bindings(cls.packs,ROOT/'examples/evidence-bindings',ROOT/'examples/capabilities',include_contract=True)

    def review_report(self, review=None, report=None):
        return review_intake(self.report if report is None else report,
                             self.review if review is None else review,self.packs,self.units,self.routes)

    def candidate(self,native,definition=None):
        return next(c for c in self.report['candidates'] if c['record']['native_id']==native
                    and (definition is None or c['record']['definition']==definition))

    def test_deterministic_extraction_and_lineage(self):
        self.assertEqual(self.report,intake(self.manifest,FIXTURE/'documents'))
        self.assertEqual(len(self.report['candidates']),8)
        self.assertEqual(self.report['conflicting_native_ids'],['synthetic.delivery.unique'])
        for c in self.report['candidates']:
            prov=c['provenance']
            doc=next(d for d in self.manifest['documents'] if d['id']==prov['document']['id'])
            excerpt='\n'.join((FIXTURE/'documents'/doc['path']).read_text().splitlines()[prov['line_start']-1:prov['line_end']])
            self.assertEqual(sha256(excerpt.encode()).hexdigest(),prov['excerpt_sha256'])
        self.assertEqual(sum(c['provenance']['method']=='external_proposal' for c in self.report['candidates']),1)
        self.assertEqual(sum(not c['applicable'] for c in self.report['candidates']),1)
        self.assertFalse(self.report['execution_authorized'])

    def test_review_resolves_conflict_and_exports_valid_synthetic_overlay(self):
        draft=self.review_report()
        self.assertEqual(draft['synthetic_overlay'],read_yaml(FIXTURE/'expected-synthetic-overlay.json'))
        self.assertEqual(len(validate_overlay(draft['synthetic_overlay'],self.packs,self.routes)[0]),2)
        self.assertEqual(sum(s['ready_for_draft'] for s in draft['source_mappings']),4)
        self.assertEqual(sum(t['ready_for_draft'] for t in draft['evidence_targets']),2)
        self.assertEqual(sum(c['ready_for_draft'] for c in draft['candidate_reviews']),5)
        self.assertTrue(draft['draft_only'])
        self.assertFalse(draft['execution_authorized'])
        self.assertFalse(draft['collection_authorized'])
        self.assertIsNone(next((c for c in draft['candidate_reviews'] if c['native_id']=='synthetic.feature.unresolved' and c['ready_for_draft']),None))

    def test_unresolved_conflict_and_missing_review_block_sources(self):
        review=deepcopy(self.review)
        conflict=self.candidate('synthetic.delivery.unique','Includes duplicate payload attempts.')
        review['decisions']=[d for d in review['decisions'] if d['candidate_id']!=conflict['candidate_id']]
        draft=self.review_report(review)
        c=next(c for c in draft['candidate_reviews'] if c['native_id']=='synthetic.delivery.unique' and c['decision']=='accept')
        self.assertIn('unresolved_conflicting_definition',c['reasons'])
        self.assertIsNone(draft['synthetic_overlay'])
        self.assertFalse(any(t['ready_for_draft'] for t in draft['evidence_targets']))

    def test_release_mismatch_cannot_be_accepted(self):
        review=deepcopy(self.review)
        legacy=self.candidate('synthetic.delivery.legacy')
        next(d for d in review['decisions'] if d['candidate_id']==legacy['candidate_id'])['decision']='accept'
        with self.assertRaises(PackError):
            self.review_report(review)

    def test_unreviewed_dependency_propagates(self):
        review=deepcopy(self.review)
        feature=self.candidate('synthetic.feature.dual_leg')
        review['decisions']=[d for d in review['decisions'] if d['candidate_id']!=feature['candidate_id']]
        draft=self.review_report(review)
        self.assertFalse(any(t['ready_for_draft'] for t in draft['evidence_targets']))
        self.assertTrue(any('dependency_definition_not_ready' in c['reasons'] for c in draft['candidate_reviews']))

    def test_unknown_dependencies_and_cycle_are_blocking(self):
        # Rebuild document and its pin, then independently re-anchor the review.
        with tempfile.TemporaryDirectory() as tmp:
            dest=Path(tmp)/'docs';shutil.copytree(FIXTURE/'documents',dest)
            manifest=deepcopy(self.manifest)
            path=dest/'dictionary.jsonl'
            records=[json.loads(s) for s in path.read_text().splitlines()]
            records[0]['dependencies']=[{'target':records[1]['native_id'],'relation':'requires'}]
            records[2]['dependencies_known']=False
            records[2]['dependencies']=[]
            path.write_text(''.join(json.dumps(r)+'\n' for r in records))
            manifest['documents'][0]['sha256']=sha256(path.read_bytes()).hexdigest()
            report=intake(manifest,dest)
            review=deepcopy(self.review);review['intake_digest']=report['intake_digest']
            ids={old['candidate_id']:new['candidate_id'] for old,new in zip(self.report['candidates'],report['candidates'])}
            for d in review['decisions']:d['candidate_id']=ids[d['candidate_id']]
            for s in review['source_mappings']:s['candidate_ids']=[ids[c] for c in s['candidate_ids']]
            draft=self.review_report(review,report)
            self.assertTrue(any('requires_cycle' in c['reasons'] for c in draft['candidate_reviews']))
            self.assertTrue(any('dependency_set_unknown' in c['reasons'] for c in draft['candidate_reviews']))
            self.assertIsNone(draft['synthetic_overlay'])

    def test_hash_and_quote_and_path_fail_closed(self):
        for change in (
            lambda m:m['documents'][0].update(sha256='0'*64),
            lambda m:m['documents'][0].update(path='../manifest.json'),
            lambda m:m['documents'][0].update(path='/etc/passwd'),
            lambda m:m['proposals'][0].update(quote='invented extra text'),
            lambda m:m['proposals'][0].update(line_end=99),
            lambda m:m['proposals'][0]['document'].update(version='2.0.0'),
            lambda m:m['documents'].append(deepcopy(m['documents'][0])),
            lambda m:m['proposals'].append(deepcopy(m['proposals'][0])),
        ):
            manifest=deepcopy(self.manifest);change(manifest)
            with self.subTest(change=change),self.assertRaises(PackError):
                intake(manifest,FIXTURE/'documents')

    def test_symlink_escape_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)/'root';root.mkdir()
            outside=Path(tmp)/'outside';outside.write_text('not document root')
            (root/'link').symlink_to(outside)
            with self.assertRaises(PackError):
                _safe_document(root,'link',False)

    def test_parameter_value_domain_and_record_checks(self):
        record=self.candidate('synthetic.bearer.leg_role')['record']
        for details in (
            {'value_type':'enum','allowed_values':['a','a']},
            {'value_type':'enum','allowed_values':['a'],'documented_default':'b'},
            {'value_type':'integer','minimum':10,'maximum':1},
            {'value_type':'integer','minimum':0.5,'maximum':1},
            {'value_type':'number','minimum':0,'maximum':1,'documented_default':2},
            {'value_type':'boolean','documented_default':1},
        ):
            bad=deepcopy(record);bad['details']=details
            with self.subTest(details=details),self.assertRaises(PackError):
                _record_checks(bad)
        bad=deepcopy(record);bad['dependencies_known']=False
        with self.assertRaises(PackError):_record_checks(bad)

    def test_review_digest_and_exact_route_checks(self):
        for change in (
            lambda r:r.update(intake_digest='0'*64),
            lambda r:r['decisions'].append(deepcopy(r['decisions'][0])),
            lambda r:r['decisions'][0].update(candidate_id='0'*64),
            lambda r:r['evidence_targets'][0].update(unit_revision='9.0.0'),
            lambda r:r['evidence_targets'][0]['route'].update(capability_version='9.0.0'),
            lambda r:r['evidence_targets'][0].update(evidence_id='e1'),
            lambda r:r['source_mappings'][0]['source'].update(version='9.0.0'),
            lambda r:r['source_mappings'][0].update(candidate_ids=['0'*64]),
        ):
            review=deepcopy(self.review);change(review)
            with self.subTest(change=change),self.assertRaises(PackError):
                self.review_report(review)
        report=deepcopy(self.report);report['candidates'][0]['record']['definition']='tampered'
        with self.assertRaises(PackError):self.review_report(report=report)

    def test_missing_source_mapping_remains_unready(self):
        review=deepcopy(self.review);review['source_mappings'].pop()
        draft=self.review_report(review)
        self.assertTrue(any(s['reasons']==['source_mapping_missing'] for s in draft['source_mappings']))
        self.assertIsNone(draft['synthetic_overlay'])

    def test_private_native_name_preserved_and_exact(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'dictionary.jsonl'
            record=deepcopy(self.candidate('synthetic.delivery.unique','Unique useful payload; duplicates excluded.')['record'])
            record['native_id']='Object: Counter/field name [fabricated]'
            record['dependencies']=[]
            path.write_text(json.dumps(record)+'\n')
            manifest=deepcopy(self.manifest)
            manifest['mode']='private_review'
            manifest['documents']=[{**manifest['documents'][0],'path':path.name,'sha256':sha256(path.read_bytes()).hexdigest()}]
            manifest['proposals']=[]
            report=intake(manifest,tmp)
            self.assertEqual(report['candidates'][0]['record']['native_id'],record['native_id'])

    def test_private_review_never_exports_and_rejects_git_tree(self):
        with tempfile.TemporaryDirectory() as tmp:
            dest=Path(tmp)/'docs';shutil.copytree(FIXTURE/'documents',dest)
            manifest=deepcopy(self.manifest);manifest['mode']='private_review'
            report=intake(manifest,dest)
            review=deepcopy(self.review);review['mode']='private_review';review['intake_digest']=report['intake_digest']
            draft=self.review_report(review,report)
            self.assertIsNone(draft['synthetic_overlay'])
            self.assertTrue(all(t['ready_for_draft'] for t in draft['evidence_targets']))
            self.assertIn('private_review_never_exports_runtime_overlay',draft['synthetic_export_blockers'])
            with self.assertRaises(PackError):intake(manifest,FIXTURE/'documents')
            with self.assertRaises(PackError):_write_new(ROOT/'private-draft.json',draft,True)
            mp=Path(tmp)/'manifest.json';mp.write_text(json.dumps(manifest))
            with self.assertRaises(PackError):
                onboarding_files(mp,dest,Path(tmp)/'draft.json',overlay_output=Path(tmp)/'overlay.json')
            out=Path(tmp)/'report.json'
            summary=onboarding_files(mp,dest,out)
            self.assertTrue(summary['written'])
            self.assertNotIn('documents',summary)
            self.assertEqual(out.stat().st_mode & 0o777,0o600)
            with self.assertRaises(FileExistsError):onboarding_files(mp,dest,out)


if __name__ == '__main__':
    unittest.main()

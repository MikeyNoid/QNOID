import contextlib
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import shutil
import sqlite3
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
COLLECTOR = Path(os.environ.get('QNOID_HISTORICAL_COLLECTOR', str(Path.home() / 'QNOID_Trace' / 'historical_nft_archive' / 'bin' / 'qnoid_historical_nft_archive_v1_0_2.py'))).resolve()
spec = importlib.util.spec_from_file_location('refresh', HERE / 'refresh-permanode-status.py')
refresh = importlib.util.module_from_spec(spec)
spec.loader.exec_module(refresh)

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

class EvidenceTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.hist = self.root / 'historical_nft_archive'
        self.hist.joinpath('bin').mkdir(parents=True)
        shutil.copyfile(COLLECTOR, self.hist / 'bin' / refresh.COLLECTOR_NAME)
        self.arc = refresh.load_collector(self.hist)
        self.earlier = self.hist / 'pre_native_era'
        self.live_db = self.root / 'live.sqlite3'
        for root,start,end in ((self.earlier,107822,279369),(self.hist,279370,436128)):
            self.arc.START = start
            self.arc.init(root, end)
            with contextlib.closing(self.arc.connect(root)) as db:
                for height, partial in ((start,False),(start+1,root == self.earlier)):
                    h=hashlib.sha256(str(height).encode()).hexdigest()
                    raw=json.dumps({'height':height,'hash':h,'canonical':True,'archived':True,'body_captured':not partial,'transactions':[] if partial else [{'txid':hashlib.sha256(str(height+10).encode()).hexdigest(),'native_operation':'create_collection'}]}).encode()
                    receipt=json.dumps({'id':1,'result':h}).encode()
                    self.arc.persist(db,height,raw,receipt,h,'2026-12-29T00:00:00+00:00','synthetic')
        self.arc.START = 279370
        with contextlib.closing(sqlite3.connect(self.live_db)) as db:
            db.execute('CREATE TABLE blocks(height INTEGER, body_captured INTEGER)')
            db.execute('INSERT INTO blocks VALUES(436129,1)')
            db.commit()
        # Preserve the pre-existing legacy verification report.
        self.legacy = self.hist/'reports'/'verify-20261229-090316-000001.json'
        self.legacy.write_text(json.dumps({'checked_blocks':2,'sqlite_integrity':'PASS','evidence_integrity':'PASS','errors':[]}))
        self.legacy_sha = sha(self.legacy)
    def dbidentities(self):
        return [refresh.archive_identity(r/'data'/'historical_native_era.sqlite3') for r in (self.hist,self.earlier)]
    def test_full_cache_and_partial(self):
        before = self.dbidentities()
        first = refresh.build(self.root,self.live_db)
        self.assertEqual(first['earlier']['partial'],1)
        self.assertEqual(first['coverage']['counts']['partial'],1)
        for r in ('earlier','original'):
            self.assertEqual(first[r]['verification']['method'],'full')
            self.assertEqual(first[r]['verification']['checked'],2)
            v = first[r]['verification']
            self.assertEqual(hashlib.sha256(v['reportJson'].encode('utf-8')).hexdigest(),v['reportSha256'])
            actual = sorted(((self.earlier if r == 'earlier' else self.hist)/'reports').glob('verify-*.json'))[-1].read_bytes()
            self.assertEqual(v['reportJson'].encode('utf-8'),actual)
        self.assertEqual(sha(self.legacy),self.legacy_sha)
        reports = {r:sorted((d/'reports').glob('verify-*.json')) for r,d in [('earlier',self.earlier),('original',self.hist)]}
        cache = refresh.build(self.root,self.live_db)
        for r,d in [('earlier',self.earlier),('original',self.hist)]:
            self.assertEqual(cache[r]['verification']['method'],'unchanged')
            self.assertEqual(cache[r]['verification']['reportSha256'],first[r]['verification']['reportSha256'])
            self.assertEqual(cache[r]['verification']['reportUtc'],first[r]['verification']['reportUtc'])
            self.assertEqual(cache[r]['verification']['reportJson'],first[r]['verification']['reportJson'])
            self.assertEqual(sorted((d/'reports').glob('verify-*.json')),reports[r])
        self.assertEqual(before,self.dbidentities())
    def test_detect_corrupted_evidence_and_preserve_report(self):
        refresh.build(self.root,self.live_db)
        dbpath = self.earlier/'data'/'historical_native_era.sqlite3'
        with contextlib.closing(sqlite3.connect(dbpath)) as db:
            db.execute("UPDATE blocks SET response_sha256='bad' WHERE height=107822")
            db.commit()
        before = self.dbidentities()
        with self.assertRaisesRegex(ValueError,'verification FAILED'):
            refresh.build(self.root,self.live_db)
        self.assertEqual(before,self.dbidentities())
        latest=sorted((self.earlier/'reports').glob('verify-*.json'))[-1]
        self.assertEqual(json.loads(latest.read_bytes())['evidence_integrity'],'FAIL')
    def test_changed_archive_validates_again(self):
        first = refresh.build(self.root,self.live_db)
        dbpath=self.earlier/'data'/'historical_native_era.sqlite3'
        with contextlib.closing(sqlite3.connect(dbpath)) as db:
            db.execute("UPDATE metadata SET value='synthetic-updated' WHERE key='created_utc'")
            db.commit()
        result=refresh.build(self.root,self.live_db)
        self.assertEqual(result['earlier']['verification']['method'],'full')
        self.assertEqual(result['original']['verification']['method'],'unchanged')
        previous = result['earlier']['previousVerificationReports']
        self.assertEqual(len(previous),1)
        self.assertEqual(previous[0]['reportSha256'],first['earlier']['verification']['reportSha256'])
        self.assertEqual(previous[0]['reportJson'],first['earlier']['verification']['reportJson'])
    def test_private_fields_never_embedded(self):
        refresh.build(self.root,self.live_db)
        report=sorted((self.earlier/'reports').glob('verify-*.json'))[-1]
        data=json.loads(report.read_bytes())
        data['private_path']='C:/PRIVATE/example'
        report.write_bytes((json.dumps(data,indent=2,ensure_ascii=True)+'\n').encode())
        result=refresh.build(self.root,self.live_db)
        self.assertNotIn('PRIVATE',result['earlier']['verification']['reportJson'])
        self.assertEqual(result['earlier']['verification']['method'],'full')
    def test_invalid_cache_revalidates(self):
        refresh.build(self.root,self.live_db)
        path=sorted((self.earlier/'reports').glob('verify-*.json'))[-1]
        path.write_text('not json')
        result=refresh.build(self.root,self.live_db)
        self.assertEqual(result['earlier']['verification']['method'],'full')
    def test_wal_committed_change_detected(self):
        refresh.build(self.root,self.live_db)
        dbpath=self.earlier/'data'/'historical_native_era.sqlite3'
        with contextlib.closing(sqlite3.connect(dbpath)) as db:
            db.execute('PRAGMA journal_mode=WAL')
            db.execute('PRAGMA wal_autocheckpoint=0')
            db.execute("UPDATE blocks SET response_sha256='bad' WHERE height=107822")
            db.commit()
            self.assertIsNotNone(refresh.archive_identity(dbpath)['wal'])
            with self.assertRaisesRegex(ValueError,'verification FAILED'):
                refresh.build(self.root,self.live_db)
    def test_pinned_collector_failure(self):
        p=self.hist/'bin'/refresh.COLLECTOR_NAME
        p.write_bytes(p.read_bytes()+b'# modified')
        with self.assertRaisesRegex(ValueError,'collector fingerprint mismatch'):
            refresh.build(self.root,self.live_db)
    def test_archive_change_mid_read_stops(self):
        before = refresh.archive_identity(self.earlier/'data'/'historical_native_era.sqlite3')
        with patch.object(refresh,'archive_identity',side_effect=[before,{'database':'changed','wal':None}]):
            with self.assertRaisesRegex(ValueError,'changed during verification'):
                refresh.read_range(self.earlier,107822,279369,self.arc)
        self.assertFalse(list((self.earlier/'reports').glob('verify-*.json')))
    def test_path_handle_ctime_difference(self):
        # Simulate Windows os.stat and fstat exposing differing ctime values.
        path = self.earlier/'data'/'historical_native_era.sqlite3'
        expected = refresh.stable_file_identity(path)
        real_fstat = os.fstat
        def windows_fstat(fd):
            st = real_fstat(fd)
            return SimpleNamespace(**{k: getattr(st,k) for k in ('st_dev','st_ino','st_size','st_mtime_ns')}, st_ctime_ns=st.st_ctime_ns-1000000)
        with patch.object(refresh.os,'fstat',side_effect=windows_fstat):
            self.assertEqual(refresh.stable_file_identity(path),expected)
    def test_mutation_detected_despite_ctime_difference(self):
        path = self.earlier/'data'/'historical_native_era.sqlite3'
        real_fstat = os.fstat
        def windows_fstat(fd):
            st = real_fstat(fd)
            return SimpleNamespace(**{k: getattr(st,k) for k in ('st_dev','st_ino','st_size','st_mtime_ns')}, st_ctime_ns=st.st_ctime_ns-1000000)
        real_digest = hashlib.file_digest
        def mutate(f, algo):
            out = real_digest(f,algo)
            with path.open('ab') as write:
                write.write(b'changed')
            return out
        with patch.object(refresh.os,'fstat',side_effect=windows_fstat), patch.object(refresh.hashlib,'file_digest',side_effect=mutate):
            with self.assertRaisesRegex(ValueError,'changed while hashing'):
                refresh.stable_file_identity(path)
    def test_replaced_file_detected_while_handle_open(self):
        path = self.earlier/'data'/'historical_native_era.sqlite3'
        replacement = path.with_suffix('.replacement')
        replacement.write_bytes(path.read_bytes())
        real_digest = hashlib.file_digest
        def replace(f, algo):
            out = real_digest(f,algo)
            os.replace(replacement,path)
            return out
        with patch.object(refresh.hashlib,'file_digest',side_effect=replace):
            with self.assertRaises((ValueError,PermissionError)):
                refresh.stable_file_identity(path)
    def test_wal_disappearance_during_hash_is_not_absence(self):
        path = self.root/'test-wal'
        path.write_bytes(b'example')
        real_digest = hashlib.file_digest
        def remove(f, algo):
            out = real_digest(f,algo)
            path.unlink()
            return out
        with patch.object(refresh.hashlib,'file_digest',side_effect=remove):
            with self.assertRaises((FileNotFoundError,PermissionError)):
                refresh.stable_file_identity(path,optional=True)
    def test_no_network_during_build(self):
        with patch('socket.socket',side_effect=AssertionError('network forbidden')):
            result=refresh.build(self.root,self.live_db)
            self.assertEqual(result['earlier']['verification']['checked'],2)

if __name__ == '__main__':
    unittest.main(verbosity=2)

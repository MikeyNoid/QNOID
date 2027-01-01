#!/usr/bin/env python3
"""Read only archive SQLite databases; publish aggregate statistics, never raw records."""
import argparse
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import re
import sqlite3
import tempfile
import types
from contextlib import closing

SCHEMA = 'qnoid-permanode-public-status-v2'
VERIFICATION_SCHEMA = 'qnoid-historical-range-verification-v2'
COLLECTOR_NAME = 'qnoid_historical_nft_archive_v1_0_2.py'
COLLECTOR_SHA256 = '2b0f84c98a46b0f919bd71ab71d8431a15bced1b432dac4283cb3cb1e8136b38'

def utc():
    return dt.datetime.now(dt.timezone.utc).isoformat(timespec='seconds')

def ro(path):
    path = Path(path).resolve(strict=True)
    db = sqlite3.connect(path.as_uri() + '?mode=ro', uri=True, timeout=5)
    db.execute('PRAGMA query_only=ON')
    db.execute('BEGIN')
    return db

def load_collector(hist):
    # Reuse the exact verifier already pinned by the historical merge process.
    path = hist / 'bin' / COLLECTOR_NAME
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != COLLECTOR_SHA256:
        raise ValueError('Pinned historical collector fingerprint mismatch')
    collector = types.ModuleType('qnoid_public_archive_verifier')
    collector.__file__ = str(path)
    exec(compile(raw, str(path), 'exec'), collector.__dict__)
    if (collector.START, collector.DEFAULT_END) != (279370, 436128):
        raise ValueError('Unexpected historical collector range')
    return collector

def stable_file_identity(path, *, optional=False):
    # A WAL can contain committed database pages. Never cache on the main
    # SQLite file alone. An absent or empty WAL has no committed pages.
    # On Windows, stat(path) and fstat(handle) can expose different ctime
    # semantics. Compare each API's own before/after observation instead of
    # treating a cross-API timestamp difference as a database mutation.
    identity = lambda st: (st.st_dev, st.st_ino, st.st_size, st.st_mtime_ns, st.st_ctime_ns)
    try:
        path_before = path.stat()
    except FileNotFoundError:
        if optional:
            return None
        raise
    # An optional WAL disappearing after the initial observation is an error,
    # not proof of an absent WAL. Check pathname identity with the handle open.
    with path.open('rb') as f:
        before = os.fstat(f.fileno())
        digest = hashlib.file_digest(f, 'sha256').hexdigest()
        after = os.fstat(f.fileno())
        path_after = path.stat()
    if (identity(before) != identity(after) or identity(path_before) != identity(path_after)
            or before.st_size != path_before.st_size
            or before.st_mtime_ns != path_before.st_mtime_ns
            or (before.st_ino and path_before.st_ino and
                (before.st_dev, before.st_ino) != (path_before.st_dev, path_before.st_ino))):
        raise ValueError('Historical database changed while hashing: ' + str(path))
    if optional and before.st_size == 0:
        return None
    return {'bytes': before.st_size, 'sha256': digest}

def archive_identity(path):
    # Rollback journals indicate an archive is not in its expected frozen state.
    journal = Path(str(path) + '-journal')
    if journal.exists() and journal.stat().st_size:
        raise ValueError('Historical archive has an active rollback journal')
    return {'database': stable_file_identity(path),
            'wal': stable_file_identity(Path(str(path) + '-wal'), optional=True)}

def passing(data, count):
    return (type(data.get('checked_blocks')) is int and data['checked_blocks'] == count
            and data.get('sqlite_integrity') == 'PASS'
            and data.get('evidence_integrity') == 'PASS' and data.get('errors') == [])

def public_report_json(data, raw):
    # Publish only the exact, canonical successful report. This allowlist
    # excludes raw transactions, paths, RPC bodies and failed check details.
    required = {'checked_blocks', 'sqlite_integrity', 'evidence_integrity',
                'errors', 'schema', 'binding', 'verified_utc'}
    if set(data) != required or not passing(data, data.get('checked_blocks')):
        raise ValueError('Report contains unexpected fields or is not a PASS')
    binding = data.get('binding')
    if (data.get('schema') != VERIFICATION_SCHEMA or not isinstance(binding,dict)
            or set(binding) != {'start_height','end_height','collector_sha256','archive_identity'}
            or binding['collector_sha256'] != COLLECTOR_SHA256
            or type(binding['start_height']) is not int or type(binding['end_height']) is not int
            or not 0 < data['checked_blocks'] <= binding['end_height']-binding['start_height']+1):
        raise ValueError('Unexpected report binding')
    identity = binding['archive_identity']
    if not isinstance(identity,dict) or set(identity) != {'database','wal'}:
        raise ValueError('Unexpected archive identity')
    for name,part in identity.items():
        if name == 'wal' and part is None:
            continue
        if (not isinstance(part,dict) or set(part) != {'bytes','sha256'}
                or type(part['bytes']) is not int or part['bytes'] <= 0
                or not isinstance(part['sha256'],str) or not re.fullmatch(r'[0-9a-f]{64}',part['sha256'])):
            raise ValueError('Unexpected database fingerprint')
    stamp = dt.datetime.fromisoformat(data['verified_utc'])
    if stamp.tzinfo is None or stamp > dt.datetime.now(dt.timezone.utc):
        raise ValueError('Unexpected report timestamp')
    if len(raw) > 16384 or raw != (json.dumps(data, indent=2, ensure_ascii=True) + '\n').encode('utf-8'):
        raise ValueError('Unexpected report encoding or size')
    return raw.decode('utf-8')

def cached_report(root, binding, count):
    paths = sorted((root / 'reports').glob('verify-*.json'), reverse=True)
    if not paths:
        return None
    path = paths[0]  # A newer failure or legacy report requires a fresh check.
    match = re.fullmatch(r'verify-(\d{8}-\d{6})-\d+\.json', path.name)
    if not match:
        return None
    try:
        raw = path.read_bytes()
        data = json.loads(raw)
        created = dt.datetime.fromisoformat(data.get('verified_utc', ''))
        stamp = dt.datetime.strptime(match.group(1), '%Y%m%d-%H%M%S').replace(tzinfo=dt.timezone.utc)
        if (data.get('schema') == VERIFICATION_SCHEMA and data.get('binding') == binding
                and passing(data, count) and created.tzinfo is not None
                and created.astimezone(dt.timezone.utc).replace(microsecond=0) == stamp
                and created <= dt.datetime.now(dt.timezone.utc)):
            public_report_json(data, raw)
            return data, raw
    except (OSError, ValueError, TypeError, AttributeError):
        pass  # An unusable cached report cannot establish integrity.
    return None

def previous_public_reports(root, start, end, current_sha):
    # Keep earlier successful report fingerprints verifiable after a new
    # archive edition is published. Legacy reports have no archive binding.
    reports = []
    seen = {current_sha}
    for path in sorted((root / 'reports').glob('verify-*.json')):
        try:
            if path.stat().st_size > 16384:
                continue
            raw = path.read_bytes()
            data = json.loads(raw)
            report = public_report_json(data,raw)
            binding = data['binding']
            if (binding['start_height'],binding['end_height']) != (start,end):
                continue
            sha = hashlib.sha256(raw).hexdigest()
            if sha in seen:
                continue
            seen.add(sha)
            reports.append({'checked':data['checked_blocks'],'reportUtc':data['verified_utc'],
                            'reportSha256':sha,'reportJson':report})
        except (OSError,ValueError,TypeError,AttributeError,KeyError):
            continue
    return reports

def save_report(root, data, moment):
    reports = root / 'reports'
    reports.mkdir(parents=True, exist_ok=True)
    path = reports / ('verify-' + moment.strftime('%Y%m%d-%H%M%S-%f') + '.json')
    raw = (json.dumps(data, indent=2, ensure_ascii=True) + '\n').encode('utf-8')
    with path.open('xb') as f:
        f.write(raw)
        f.flush()
        os.fsync(f.fileno())
    if path.read_bytes() != raw:
        raise ValueError('Historical verification report write mismatch')
    return raw

def verify_range(root, path, db, collector, start, end, count, before):
    binding = {'start_height': start, 'end_height': end,
               'collector_sha256': COLLECTOR_SHA256, 'archive_identity': before}
    cached = cached_report(root, binding, count)
    if cached is not None:
        data, raw = cached
        method = 'unchanged'
    else:
        if not count:
            raise ValueError('Historical range has no captured evidence')
        db.row_factory = sqlite3.Row
        old_start = collector.START
        try:
            collector.START = start
            if collector.bounds(db) != (start, end):
                raise ValueError('Historical verification range mismatch')
            result = collector.verify(db)
        finally:
            collector.START = old_start
        moment = dt.datetime.now(dt.timezone.utc)
        data = {**result, 'schema': VERIFICATION_SCHEMA, 'binding': binding,
                'verified_utc': moment.isoformat()}
        method = 'full'
    # Confirm both file identities again while the SQLite read transaction is
    # still open. Never publish a PASS against an archive that changed mid-read.
    if archive_identity(path) != before:
        raise ValueError('Historical archive changed during verification')
    if method == 'full':
        raw = save_report(root, data, moment)
    if not passing(data, count):
        raise ValueError('Historical evidence verification FAILED for ' + str(root))
    return {'checked': count, 'reportUtc': data['verified_utc'],
            'reportSha256': hashlib.sha256(raw).hexdigest(),
            'identityCheckedUtc': utc(), 'method': method,
            'reportJson': public_report_json(data, raw)}

def read_range(root, start, end, collector):
    path = (root / 'data' / 'historical_native_era.sqlite3').resolve(strict=True)
    before = archive_identity(path)
    with closing(ro(path)) as db:
        config = dict(db.execute("SELECT key,value FROM metadata WHERE key IN ('start_height','end_height')"))
        if (int(config['start_height']), int(config['end_height'])) != (start, end):
            raise ValueError('Historical range mismatch')
        n, unique, lo, hi, body, partial, tx, size, last = db.execute("""SELECT COUNT(*),COUNT(DISTINCT height),MIN(height),MAX(height),
            COALESCE(SUM(status='body_reported'),0),COALESCE(SUM(status='partial'),0),
            COALESCE(SUM(tx_count),0),COALESCE(SUM(length(response)),0),MAX(acquired_utc) FROM blocks""").fetchone()
        if (n != unique or body + partial != n or not 0 <= n <= end-start+1 or n and not start <= lo <= hi <= end or tx < 0 or size < 0):
            raise ValueError('Historical inventory inconsistent')
        if last is not None:
            parsed = dt.datetime.fromisoformat(last)
            if parsed.tzinfo is None:
                raise ValueError('Capture timestamp missing timezone')
            last = parsed.astimezone(dt.timezone.utc).isoformat(timespec='seconds')
        heights = [(h, 'historical' if status == 'body_reported' else 'partial') for h,status in db.execute('SELECT height,status FROM blocks ORDER BY height')]
        if len(heights) != n:
            raise ValueError('Historical coverage inventory mismatch')
        verified = verify_range(root, path, db, collector, start, end, n, before)
        result = {'start':start,'end':end,'captured':n,'bodyReported':body,'partial':partial,'transactionSummaries':tx,'responseBytes':size,'latestCapturedHeight':hi,'lastAcquiredUtc':last,'verification':verified,'previousVerificationReports':previous_public_reports(root,start,end,verified['reportSha256'])}
    return result, heights

def read_live(path):
    if not path.is_file():
        return None, []
    with closing(ro(path)) as db:
        count, lo, hi = db.execute('SELECT COUNT(DISTINCT height),MIN(height),MAX(height) FROM blocks WHERE body_captured=1').fetchone()
        if count < 0 or count and not 0 <= lo <= hi:
            raise ValueError('Live recorder inventory inconsistent')
        heights = [h for (h,) in db.execute('SELECT DISTINCT height FROM blocks WHERE body_captured=1 ORDER BY height')]
        if len(heights) != count:
            raise ValueError('Live coverage inventory mismatch')
        return {'firstCapturedHeight':lo,'lastCapturedHeight':hi,'distinctCapturedHeights':count}, heights

def timeline(earlier, original, live, target_end):
    # Block-height ranges only, no hashes, addresses, raw bodies or individual transaction records.
    # Historical partial evidence remains partial even if a live recorder row overlaps.
    heights = {h:'live' for h in live}
    heights.update(earlier)
    heights.update(original)
    first = min(heights, default=None)
    last = max(heights, default=None)
    end = max(target_end, last if last is not None else 0)
    segments = []
    def add(lo, hi, kind):
        if lo > hi: return
        if segments and segments[-1][2] == kind and segments[-1][1] + 1 == lo:
            segments[-1][1] = hi
        else:
            segments.append([lo, hi, kind])
    cursor = 0
    for h, kind in sorted(heights.items()):
        if h < cursor:
            raise ValueError('Invalid height ordering')
        add(cursor, h-1, 'missing')
        add(h, h, kind)
        cursor = h+1
    add(cursor, end, 'missing')
    totals = {k:0 for k in ('historical','partial','live','missing')}
    for lo,hi,kind in segments: totals[kind] += hi-lo+1
    if totals['historical']+totals['partial']+totals['live'] != len(heights) or sum(totals.values()) != end+1:
        raise ValueError('Timeline coverage mismatch')
    return {'startHeight':0,'endHeight':end,'firstCapturedHeight':first,'latestRecordedHeight':last,'segments':segments,'counts':totals}


def build(trace_root, live_db):
    hist = trace_root / 'historical_nft_archive'
    collector = load_collector(hist)
    earlier, early_heights = read_range(hist / 'pre_native_era', 107822, 279369, collector)
    original, original_heights = read_range(hist, 279370, 436128, collector)
    live, live_heights = read_live(live_db)
    coverage = timeline(early_heights, original_heights, live_heights, original['end'])
    return {'schema': SCHEMA, 'publishedUtc': utc(), 'earlier': earlier, 'original': original, 'live': live, 'coverage':coverage}

def atomic_write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    raw = (json.dumps(data, indent=2, ensure_ascii=True)+'\n').encode()
    fd, name = tempfile.mkstemp(prefix='.status-', dir=path.parent)
    try:
        with os.fdopen(fd,'wb') as f:
            f.write(raw); f.flush(); os.fsync(f.fileno())
        os.replace(name,path)
    finally:
        if os.path.exists(name): os.unlink(name)
    return hashlib.sha256(raw).hexdigest()

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--trace-root',type=Path,default=Path.home()/'QNOID_Trace')
    p.add_argument('--live-db',type=Path,default=Path.home()/'permanode/data/permanode.sqlite3')
    a=p.parse_args()
    dashboard=Path(__file__).resolve().parent.parent
    data=build(a.trace_root,a.live_db)
    output=dashboard/'public/permanode/status.json'
    sha=atomic_write(output,data)
    print(json.dumps({**data, 'coverage': {k:v for k,v in data['coverage'].items() if k != 'segments'}},indent=2))
    print('Public statistics SHA256:',sha)
    print('External API requests: 0; source databases opened read-only')
    print('PERMANODE STATUS: PASS')
if __name__=='__main__':
    main()

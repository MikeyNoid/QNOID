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
from contextlib import closing

SCHEMA = 'qnoid-permanode-public-status-v2'

def utc():
    return dt.datetime.now(dt.timezone.utc).isoformat(timespec='seconds')

def ro(path):
    path = Path(path).resolve(strict=True)
    db = sqlite3.connect(path.as_uri() + '?mode=ro', uri=True, timeout=5)
    db.execute('PRAGMA query_only=ON')
    db.execute('BEGIN')
    return db

def verification(root, count):
    # Only claim the last recorded successful check, not current re-verification.
    paths = sorted((root / 'reports').glob('verify-*.json'), reverse=True)
    for path in paths[:1]:
        match = re.fullmatch(r'verify-(\d{8}-\d{6})-\d+\.json', path.name)
        if not match:
            continue
        raw = path.read_bytes()
        data = json.loads(raw)
        if data.get('checked_blocks') == count and data.get('sqlite_integrity') == 'PASS' and data.get('evidence_integrity') == 'PASS' and data.get('errors') == []:
            return {'checked': count, 'reportUtc': dt.datetime.strptime(match.group(1), '%Y%m%d-%H%M%S').replace(tzinfo=dt.timezone.utc).isoformat(), 'reportSha256': hashlib.sha256(raw).hexdigest()}
    return None

def read_range(root, start, end):
    with closing(ro(root / 'data' / 'historical_native_era.sqlite3')) as db:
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
        result = {'start':start,'end':end,'captured':n,'bodyReported':body,'partial':partial,'transactionSummaries':tx,'responseBytes':size,'latestCapturedHeight':hi,'lastAcquiredUtc':last,'verification':None}
    result['verification'] = verification(root, n)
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
    earlier, early_heights = read_range(hist / 'pre_native_era', 107822, 279369)
    original, original_heights = read_range(hist, 279370, 436128)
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

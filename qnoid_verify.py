#!/usr/bin/env python3
"""QNOID Verify v0.1.0 — read-only verification of QNOID Experiment 004.

Requires Python 3.10+ and blake3==1.0.12.
Parano1d v2.1.0 metadata/image commitments and receipt response:
https://git.parano1d.org/ignotusnemo/parano1d/src/branch/main/noid_gui/src/assets/media.rs
https://git.parano1d.org/ignotusnemo/parano1d/src/branch/main/noid_gui/src/assets/media/transport.rs

Trust boundary: the supplied files are checked against fixed experiment
anchors, and receipt canonicality is checked by the user's local node.
This does not attest quantum hardware provenance or scientific validity.
"""
import argparse
import hashlib
import json
import re
import struct
import sys
import tempfile
import urllib.error
import urllib.request
import zlib
from dataclasses import dataclass, asdict
from datetime import datetime, timezone
from pathlib import Path

VERSION = "0.1.0"
RPC_URL = "http://127.0.0.1:9601/"
META_DOMAIN = b"Parano1d/native-metadata/v1\x00"
IMAGE_DOMAIN = b"Parano1d/native-image/v1\x00"
try:
    from blake3 import blake3
except ImportError:
    blake3 = None


@dataclass(frozen=True)
class Anchor:
    data_sha256: str
    metadata_hash: str
    txid: str
    collection_id: str
    serial: int
    block: int


EXPERIMENT_004 = Anchor(
    data_sha256="c954a33b950114e2c29d42cded1691be844a9822ce307c6854e6de0840ee529b",
    metadata_hash="c9338118347438ede87acb102a35f7d865834a7767e0952d43216391b6438280",
    txid="e1ab6215a6e7f4937fb243f1819a41d383ebbb1d245a3d365797998bd8551f3b",
    collection_id="347f68bd9f404f32308cb32e78294f3c9a7913d54b6acc71a6efcb0f83f2fa98",
    serial=1,
    block=413946,
)
DATA = "experiment_004.json"
META = "experiment_004_metadata_original.json"
IMAGE = "experiment_004_certificate.png"
RECEIPT = "experiment_004_mint_receipt.hex"
DESCRIPTION = "SmartSelect quantum benchmark, IBM Fez. SHA-256 of experiment_004.json: "
TITLE = "QNOID Experiment 004"
MAX_RPC = 3 * 1024 * 1024


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def digest(domain, raw):
    if blake3 is None:
        raise RuntimeError("Missing blake3. Install blake3==1.0.12 in the project venv.")
    return blake3(domain + raw).hexdigest()


def read_bounded(path, maximum):
    with path.open("rb") as f:
        raw = f.read(maximum + 1)
    if not 0 < len(raw) <= maximum:
        raise ValueError(f"{path.name}: empty or exceeds size limit")
    return raw


def unique_pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Duplicate JSON key: {key}")
        result[key] = value
    return result


def parse_json(raw):
    def reject_constant(value):
        raise ValueError(f"Invalid JSON constant: {value}")
    return json.loads(raw.decode("utf-8"), object_pairs_hook=unique_pairs,
                      parse_constant=reject_constant)


def canonical_manifest(obj):
    """Schema-1 NFT only: exact Parano1d field order and terminal LF."""
    if not isinstance(obj, dict) or set(obj) - {
        "schema", "kind", "name", "description", "website", "image"
    }:
        raise ValueError("Unsupported or unexpected NFT manifest fields")
    if type(obj.get("schema")) is not int or obj["schema"] != 1:
        raise ValueError("Unsupported metadata schema")
    if obj.get("kind") != "nft" or obj.get("name") != TITLE:
        raise ValueError("Wrong NFT kind or name")
    if not isinstance(obj.get("description"), str):
        raise ValueError("Missing experiment description")
    image = obj.get("image")
    keys = ("hash", "media_type", "width", "height", "bytes")
    if not isinstance(image, dict) or set(image) != set(keys):
        raise ValueError("Missing or invalid image record")
    if not isinstance(image["hash"], str) or not re.fullmatch(r"[0-9a-f]{64}", image["hash"]):
        raise ValueError("Invalid image hash")
    if image["media_type"] != "image/png":
        raise ValueError("Expected image/png")
    for key, limit in (("width", 2048), ("height", 2048), ("bytes", 4 * 1024 * 1024)):
        if type(image[key]) is not int or not 0 < image[key] <= limit:
            raise ValueError(f"Invalid image {key}")
    ordered = {key: obj[key] for key in ("schema", "kind", "name", "description")}
    if "website" in obj:
        if not isinstance(obj["website"], str):
            raise ValueError("Invalid website")
        ordered["website"] = obj["website"]
    ordered["image"] = {key: image[key] for key in keys}
    return (json.dumps(ordered, ensure_ascii=False, separators=(",", ":")) + "\n").encode("utf-8")


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def query_receipt(receipt_hex):
    """Only this read-only method; fixed localhost URL; no proxy or redirects."""
    request_data = json.dumps({"jsonrpc": "2.0", "id": 1,
                               "method": "paranoid_verifyReceipt",
                               "params": [receipt_hex]}).encode("utf-8")
    req = urllib.request.Request(RPC_URL, data=request_data,
                                 headers={"Content-Type": "application/json"}, method="POST")
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), NoRedirect())
    with opener.open(req, timeout=15) as response:
        raw = response.read(MAX_RPC + 1)
    if len(raw) > MAX_RPC:
        raise ValueError("Node response exceeds size limit")
    obj = parse_json(raw)
    if (not isinstance(obj, dict) or obj.get("jsonrpc") != "2.0"
            or type(obj.get("id")) is not int or obj["id"] != 1
            or obj.get("error") is not None or not isinstance(obj.get("result"), dict)):
        raise ValueError("Node returned an invalid or error RPC response")
    return obj["result"]


def verify(directory, anchor=EXPERIMENT_004, offline=False,
           rpc=query_receipt, data_override=None):
    checks = []
    details = {}

    def check(label, ok, detail=""):
        checks.append({"check": label, "status": "PASS" if ok else "FAIL", "detail": detail})

    def skip(label, detail):
        checks.append({"check": label, "status": "SKIP", "detail": detail})

    def load(name, limit, override=None):
        try:
            return read_bounded(override or directory / name, limit)
        except (OSError, ValueError) as exc:
            check(f"Read {name}", False, str(exc))
            return None

    data = load(DATA, 16 * 1024 * 1024, data_override)
    manifest_raw = load(META, 8192)
    image_raw = load(IMAGE, 4 * 1024 * 1024)
    receipt_raw = load(RECEIPT, 2 * 1024 * 1024)
    actual_sha = sha(data) if data is not None else None
    if actual_sha is not None:
        details["experiment_sha256"] = actual_sha
        check("Experiment SHA-256", actual_sha == anchor.data_sha256, actual_sha)
    manifest = None
    manifest_hash = None
    if manifest_raw is not None:
        manifest_hash = digest(META_DOMAIN, manifest_raw)
        details["metadata_blake3"] = manifest_hash
        check("Metadata BLAKE3 commitment", manifest_hash == anchor.metadata_hash, manifest_hash)
        try:
            candidate = parse_json(manifest_raw)
            if canonical_manifest(candidate) != manifest_raw:
                raise ValueError("Manifest bytes are not canonical; preserve original file")
            manifest = candidate
            check("Canonical NFT metadata", True)
        except (ValueError, TypeError, KeyError, UnicodeError, RecursionError) as exc:
            check("Canonical NFT metadata", False, str(exc))

    if manifest is not None and actual_sha is not None:
        check("Experiment fingerprint in NFT description",
              manifest["description"] == DESCRIPTION + actual_sha)
    else:
        skip("Experiment fingerprint in NFT description", "Requires valid metadata and data")

    if image_raw is not None and manifest is not None:
        rec = manifest["image"]
        actual_image = digest(IMAGE_DOMAIN, image_raw)
        details["image_blake3"] = actual_image
        check("Certificate image BLAKE3", actual_image == rec["hash"], actual_image)
        check("Certificate image byte count", len(image_raw) == rec["bytes"], str(len(image_raw)))
        # Header checks only; the image digest authenticates all PNG bytes.
        valid_header = (len(image_raw) >= 33 and image_raw[:8] == b"\x89PNG\r\n\x1a\n"
                        and image_raw[8:16] == b"\x00\x00\x00\x0dIHDR")
        dims = struct.unpack(">II", image_raw[16:24]) if valid_header else None
        check("Certificate PNG header dimensions", dims == (rec["width"], rec["height"]),
              str(dims))
    else:
        skip("Certificate image checks", "Requires image and valid metadata")

    receipt_hex = None
    if receipt_raw is not None:
        try:
            candidate = receipt_raw.decode("ascii").strip()
            if not re.fullmatch(r"(?:[0-9a-fA-F]{2})+", candidate):
                raise ValueError("Receipt must contain an even number of hexadecimal digits")
            receipt_hex = candidate.lower()
            details["receipt_sha256"] = sha(bytes.fromhex(receipt_hex))
            check("Portable receipt encoding", True, f"{len(receipt_hex) // 2} bytes")
        except (UnicodeError, ValueError) as exc:
            check("Portable receipt encoding", False, str(exc))

    if offline:
        skip("Blockchain receipt verification", "Offline mode: no current blockchain check")
    elif receipt_hex is None:
        skip("Blockchain receipt verification", "Requires valid receipt bytes")
    else:
        try:
            verified = rpc(receipt_hex)
            if not isinstance(verified, dict):
                raise ValueError("Missing verification result")
        except (OSError, ValueError, RuntimeError, TypeError, RecursionError) as exc:
            check("Local node receipt verification", False, str(exc))
        else:
            check("Receipt reports no error", verified.get("error") is None)
            check("Merkle inclusion proof", verified.get("merkle_valid") is True)
            check("Canonical chain inclusion", verified.get("canonical") is True)
            check("Transaction confirmed", verified.get("confirmed") is True)
            summary = verified.get("authenticated_summary")
            if not isinstance(summary, dict):
                check("Authenticated receipt summary", False, "Missing summary")
            else:
                check("Authenticated transaction ID", summary.get("txid") == anchor.txid)
                height = summary.get("claimed_height")
                check("Authenticated confirmation height", type(height) is int and height == anchor.block)
                native = summary.get("native")
                outputs = native.get("nft_outputs") if isinstance(native, dict) else None
                matches = [item for item in outputs
                           if isinstance(item, dict)
                           and item.get("metadata_hash") == anchor.metadata_hash == manifest_hash
                           and item.get("collection_id") == anchor.collection_id
                           and type(item.get("serial")) is int and item["serial"] == anchor.serial
                           ] if isinstance(outputs, list) else []
                check("Authenticated NFT metadata / collection / serial", len(matches) == 1)

    failures = any(c["status"] == "FAIL" for c in checks)
    incomplete = any(c["status"] == "SKIP" for c in checks)
    status = "FAILED" if failures else "INCOMPLETE" if incomplete else "VERIFIED"
    return {"tool": "QNOID Verify", "version": VERSION,
            "verified_at_utc": datetime.now(timezone.utc).isoformat(),
            "status": status, "offline": offline, "expected": asdict(anchor),
            "fingerprints": details, "checks": checks,
            "limitation": "Data integrity and local-node receipt verification only; "
                          "not independent quantum provenance or scientific validation."}


def print_result(report):
    print(f"\nQNOID VERIFY v{VERSION} | Experiment 004")
    print("-" * 68)
    for item in report["checks"]:
        print(f"[{item['status']}] {item['check']}")
        if item["detail"] and item["status"] != "PASS":
            print(f"       {item['detail']}")
    print("-" * 68)
    print("RESULT:", report["status"])
    print(report["limitation"])
    if report["status"] != "VERIFIED":
        print("Do not treat this evidence as fully verified.")


def self_test():
    """Use synthetic data and a simulated RPC result; never contact any node."""
    original = {
        "schema": 1, "kind": "nft", "name": TITLE,
        "description": DESCRIPTION + EXPERIMENT_004.data_sha256,
        "website": "https://github.com/MikeyNoid/QNOID",
        "image": {"hash": "66ef3a13230145df4940e3473eae8d80cd02c5eba9237d1b9ca4e00ccc275133",
                  "media_type": "image/png", "width": 1400, "height": 1400, "bytes": 228775},
    }
    original_bytes = canonical_manifest(original)
    tests = []
    def expect(name, ok):
        tests.append(bool(ok))
        print(f"[{'PASS' if ok else 'FAIL'}] {name}")
    expect("Experiment 004 metadata regression vector (407 bytes)",
           len(original_bytes) == 407 and digest(META_DOMAIN, original_bytes) == EXPERIMENT_004.metadata_hash)

    def chunk(kind, body):
        return struct.pack(">I", len(body)) + kind + body + struct.pack(">I", zlib.crc32(kind + body))
    png = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", 1, 1, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(b"\0\x00\x80\xff")) + chunk(b"IEND", b""))
    data = b'{"test":"synthetic"}\n'
    manifest = dict(original)
    manifest["description"] = DESCRIPTION + sha(data)
    manifest["image"] = {"hash": digest(IMAGE_DOMAIN, png), "media_type": "image/png",
                         "width": 1, "height": 1, "bytes": len(png)}
    manifest_bytes = canonical_manifest(manifest)
    anchor = Anchor(sha(data), digest(META_DOMAIN, manifest_bytes), "a" * 64, "b" * 64, 1, 10)
    def response(receipt):
        return {"merkle_valid": True, "canonical": True, "confirmed": True, "error": None,
                "authenticated_summary": {"txid": anchor.txid, "claimed_height": anchor.block,
                                          "native": {"nft_outputs": [{"metadata_hash": anchor.metadata_hash,
                                                                      "collection_id": anchor.collection_id,
                                                                      "serial": anchor.serial}]}}}

    def altered_response(change):
        def fake(receipt):
            value = response(receipt)
            change(value)
            return value
        return fake

    with tempfile.TemporaryDirectory() as tmp:
        d = Path(tmp)
        files = {DATA: data, META: manifest_bytes, IMAGE: png, RECEIPT: b"01020304"}
        for filename, content in files.items():
            (d / filename).write_bytes(content)

        def run(**kwargs):
            kwargs.setdefault("rpc", response)
            return verify(d, anchor, **kwargs)["status"]

        expect("Valid evidence and simulated authenticated receipt", run() == "VERIFIED")
        for filename, changed in ((DATA, data + b" "), (META, manifest_bytes.replace(b"IBM Fez", b"IBM Foo")),
                                  (IMAGE, png + b"\x00"), (RECEIPT, b"invalid-hex")):
            (d / filename).write_bytes(changed)
            expect("Tampering rejected: " + filename, run() == "FAILED")
            (d / filename).write_bytes(files[filename])

        expect("Noncanonical receipt rejected",
               run(rpc=altered_response(lambda v: v.update(canonical=False))) == "FAILED")
        expect("Unconfirmed receipt rejected",
               run(rpc=altered_response(lambda v: v.update(confirmed=False))) == "FAILED")
        expect("Invalid Merkle proof rejected",
               run(rpc=altered_response(lambda v: v.update(merkle_valid=False))) == "FAILED")
        expect("Wrong transaction rejected",
               run(rpc=altered_response(lambda v: v["authenticated_summary"].update(txid="c" * 64))) == "FAILED")
        expect("Wrong NFT metadata binding rejected",
               run(rpc=altered_response(lambda v: v["authenticated_summary"]["native"]["nft_outputs"][0].update(metadata_hash="d" * 64))) == "FAILED")
        expect("Wrong NFT serial rejected",
               run(rpc=altered_response(lambda v: v["authenticated_summary"]["native"]["nft_outputs"][0].update(serial=2))) == "FAILED")
        expect("Wrong collection rejected",
               run(rpc=altered_response(lambda v: v["authenticated_summary"]["native"]["nft_outputs"][0].update(collection_id="e" * 64))) == "FAILED")
        expect("Wrong block rejected",
               run(rpc=altered_response(lambda v: v["authenticated_summary"].update(claimed_height=11))) == "FAILED")
        expect("Offline never claims full verification", run(offline=True) == "INCOMPLETE")
        (d / IMAGE).unlink()
        expect("Missing file rejected", run() == "FAILED")
    print(f"\nSelf-test: {sum(tests)}/{len(tests)} passed. Synthetic receipt tests only.")
    return 0 if all(tests) else 1


def main():
    parser = argparse.ArgumentParser(description="QNOID Verify v0.1.0 — Experiment 004")
    parser.add_argument("--directory", type=Path, default=Path(__file__).resolve().parent,
                        help="Directory holding the four evidence files")
    parser.add_argument("--offline", action="store_true",
                        help="Verify local files only; result cannot be VERIFIED")
    parser.add_argument("--data-file", type=Path,
                        help="Alternate experiment data file for tamper testing")
    parser.add_argument("--report", type=Path, help="Save a new JSON verification report (no overwrite)")
    parser.add_argument("--self-test", action="store_true", help="Run synthetic tests without contacting a node")
    args = parser.parse_args()
    if blake3 is None:
        print("Install blake3==1.0.12 in your Python environment first.", file=sys.stderr)
        return 1
    if args.self_test:
        return self_test()
    report = verify(args.directory, offline=args.offline, data_override=args.data_file)
    print_result(report)
    if args.report:
        try:
            with args.report.open("x", encoding="utf-8", newline="\n") as f:
                json.dump(report, f, indent=2, ensure_ascii=False)
                f.write("\n")
            print("Report saved:", args.report)
        except OSError as exc:
            print("Could not save report:", exc, file=sys.stderr)
            return 1
    return {"VERIFIED": 0, "FAILED": 1, "INCOMPLETE": 2}[report["status"]]


if __name__ == "__main__":
    raise SystemExit(main())

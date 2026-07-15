"""
My Mind - Data Validation Script
Usage: python scripts/validate.py
"""
import json
import hashlib
import sys
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
ERRORS = []


def err(msg):
    ERRORS.append(msg)
    print(f"  ERROR: {msg}")


def ok(msg):
    print(f"  OK: {msg}")


def sha256(filepath):
    h = hashlib.sha256()
    with open(filepath, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()


def load(filename):
    p = DATA_DIR / filename
    if not p.exists():
        err(f"File not found: {filename}")
        return None
    with open(p, "r", encoding="utf-8") as f:
        return json.load(f)


def validate_topics(data):
    print("\n[Topics]")
    if data is None:
        return set()

    topics = data.get("topics", [])
    declared = data.get("topicCount", 0)
    if declared != len(topics):
        err(f"topicCount mismatch: declared {declared}, actual {len(topics)}")
    else:
        ok(f"topicCount matches: {declared}")

    ids = set()
    for i, t in enumerate(topics):
        tid = t.get("id", "")
        if not tid.isdigit() or len(tid) != 8:
            err(f"Topic #{i} id must be 8-digit number: got '{tid}'")
        if tid in ids:
            err(f"Duplicate topic id: {tid}")
        ids.add(tid)

        if not t.get("description"):
            err(f"Topic {tid} missing description")
        if not isinstance(t.get("evidence", []), list):
            err(f"Topic {tid} evidence must be array")
        if t.get("type") not in ("CONCEPTUAL", "PROCEDURAL", "REPRESENTATIONAL", "LANGUAGE", "META", None):
            err(f"Topic {tid} invalid type: {t.get('type')}")

    ok(f"{len(ids)} unique topic IDs validated")
    return ids


def validate_dependencies(data, topic_ids):
    print("\n[Dependencies]")
    if data is None:
        return

    deps = data.get("dependencies", [])
    declared = data.get("edgeCount", 0)
    if declared != len(deps):
        err(f"edgeCount mismatch: declared {declared}, actual {len(deps)}")
    else:
        ok(f"edgeCount matches: {declared}")

    for i, d in enumerate(deps):
        tid = d.get("topicId", "")
        pid = d.get("prerequisiteId", "")
        if tid not in topic_ids:
            err(f"Edge #{i} topicId not found: {tid}")
        if pid not in topic_ids:
            err(f"Edge #{i} prerequisiteId not found: {pid}")
        if tid == pid:
            err(f"Edge #{i} self-dependency: {tid}")
        if d.get("strength") not in ("hard", "soft"):
            err(f"Edge #{i} invalid strength: {d.get('strength')}")

    ok(f"{len(deps)} dependency edges validated")


def validate_clusters(data):
    print("\n[Clusters]")
    if data is None:
        return

    clusters = data.get("clusters", [])
    declared = data.get("clusterCount", 0)
    if declared != len(clusters):
        err(f"clusterCount mismatch: declared {declared}, actual {len(clusters)}")
    else:
        ok(f"clusterCount matches: {declared}")

    for i, c in enumerate(clusters):
        for field in ("subject", "domain", "age", "summary"):
            if not c.get(field):
                err(f"Cluster #{i} missing field: {field}")

    ok(f"{len(clusters)} clusters validated")


def validate_curricula(data):
    print("\n[Curricula]")
    if data is None:
        return

    curricula = data.get("curricula", [])
    declared = data.get("curriculumCount", 0)
    if declared != len(curricula):
        err(f"curriculumCount mismatch: declared {declared}, actual {len(curricula)}")
    else:
        ok(f"curriculumCount matches: {declared}")

    for c in curricula:
        for field in ("slug", "country", "name", "version"):
            if not c.get(field):
                err(f"Curriculum '{c.get('slug', '?')}' missing field: {field}")
        topics = c.get("topics", [])
        for t in topics:
            expected_key = f"{c['slug']}:{t['code']}"
            if t.get("key") != expected_key:
                err(f"Standard key mismatch: expected '{expected_key}', got '{t.get('key')}'")

    ok(f"{len(curricula)} curricula validated")


def validate_manifest():
    print("\n[Manifest]")
    manifest = load("manifest.json")
    if manifest is None:
        return

    files = manifest.get("files", {})
    for filename, info in files.items():
        filepath = DATA_DIR / filename
        if not filepath.exists():
            err(f"Manifest references missing file: {filename}")
            continue
        actual_hash = sha256(filepath)
        expected_hash = info.get("sha256", "")
        if actual_hash != expected_hash:
            err(f"SHA256 mismatch for {filename}: expected {expected_hash[:16]}..., got {actual_hash[:16]}...")
        else:
            ok(f"SHA256 matches for {filename}")


def main():
    print("=" * 50)
    print("My Mind - Data Validation")
    print("=" * 50)

    topics = validate_topics(load("topics.json"))
    validate_dependencies(load("dependencies.json"), topics)
    validate_clusters(load("clusters.json"))
    validate_curricula(load("curriculum-standards.json"))
    validate_manifest()

    print("\n" + "=" * 50)
    if ERRORS:
        print(f"FAILED: {len(ERRORS)} error(s) found")
        sys.exit(1)
    else:
        print("ALL PASSED")
        sys.exit(0)


if __name__ == "__main__":
    main()

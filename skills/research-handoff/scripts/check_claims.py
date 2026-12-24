"""Verify YAML claims against local JSON results. Requires Python 3 and PyYAML."""

import argparse
import json
from pathlib import Path
import re
import sys

import yaml


class UniqueLoader(yaml.SafeLoader):
    def construct_mapping(self, node, deep=False):
        result = super().construct_mapping(node, deep=deep)
        if len(result) != len(node.value):
            raise ValueError("Duplicate YAML key")
        return result


def unique(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError("Duplicate JSON key")
    return obj


def resolve(root, name):
    path = (root / name).resolve()
    if Path(name).is_absolute() or root not in path.parents or not path.is_file():
        raise ValueError(f"Expected a local file under the ledger directory: {name}")
    return path


def pointer(value, path):
    if (
        not isinstance(path, str)
        or not path.startswith("/")
        or re.search(r"~(?![01])", path)
    ):
        raise ValueError(f"Invalid JSON pointer {path!r}")
    for part in path[1:].split("/"):
        key = part.replace("~1", "/").replace("~0", "~")
        if isinstance(value, list) and re.fullmatch(r"0|[1-9][0-9]*", key):
            value = value[int(key)]
        elif isinstance(value, dict):
            value = value[key]
        else:
            raise ValueError(f"Cannot resolve {path!r}")
    return value


def validate_keys(value):
    if isinstance(value, dict):
        if not all(isinstance(k, str) for k in value):
            raise ValueError("Expected string JSON object keys")
        for item in value.values():
            validate_keys(item)
    elif isinstance(value, list):
        for item in value:
            validate_keys(item)


def canonical(value):
    validate_keys(value)
    return json.dumps(value, sort_keys=True, allow_nan=False)


def check(ledger):
    root = ledger.resolve().parent
    data = yaml.load(ledger.read_text(encoding="utf-8"), Loader=UniqueLoader)
    if (
        not isinstance(data, dict)
        or type(data.get("version")) is not int
        or data["version"] != 1
        or not isinstance(data.get("claims"), list)
        or not data["claims"]
    ):
        raise ValueError("Expected version 1 and a nonempty claims list")
    seen, sources, results = set(), {}, []
    for row in data["claims"]:
        if not isinstance(row, dict) or any(
            not isinstance(row.get(k), str) or not row[k].strip()
            for k in ("id", "claim", "location", "limitation", "source")
        ):
            raise ValueError(
                "Each claim needs id, claim, location, limitation and source"
            )
        cid = row["id"]
        if cid in seen:
            raise ValueError(f"Duplicate claim ID {cid}")
        seen.add(cid)
        resolve(root, row["location"].split("#")[0])
        src = resolve(root, row["source"])
        if src not in sources:
            sources[src] = json.loads(src.read_bytes(), object_pairs_hook=unique)
        if not isinstance(row.get("expected"), dict) or not row["expected"]:
            raise ValueError(f"{cid} has no expected values")
        for path, expected in row["expected"].items():
            try:
                actual = pointer(sources[src], path)
            except (IndexError, KeyError, ValueError) as exc:
                raise ValueError(f"{cid} missing {row['source']}#{path}") from exc
            if canonical(actual) != canonical(expected):
                raise ValueError(
                    f"{cid} {row['source']}#{path} expected {expected!r}, found {actual!r}"
                )
        results.append({"id": cid, "checks": len(row["expected"])})
    return {
        "status": "ok",
        "claims": len(results),
        "checks": sum(r["checks"] for r in results),
        "results": results,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ledger", type=Path)
    args = parser.parse_args()
    try:
        result = check(args.ledger)
    except (ValueError, TypeError, OSError, yaml.YAMLError) as exc:
        print(json.dumps({"status": "error", "error": str(exc)}))
        return 1
    print(json.dumps(result))
    return 0


if __name__ == "__main__":
    sys.exit(main())

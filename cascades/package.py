"""Create and verify a local FileTree from the tracked study and built paper."""

import json
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory


def ep(*args):
    result = subprocess.run(
        [Path(sys.executable).with_name("ep"), *args],
        capture_output=True,
        text=True,
    )
    try:
        out = json.loads(result.stdout)
    except ValueError:
        raise RuntimeError(result.stderr or result.stdout) from None
    for warning in out.get("warnings", []):
        print(warning, file=sys.stderr)
    if result.returncode or out.get("status") != "ok":
        raise RuntimeError(out.get("error", "ep failed"))
    return out["data"]


def snapshot(folder):
    return {
        p.relative_to(folder): p.read_bytes() for p in folder.rglob("*") if p.is_file()
    }


def main():
    package = Path("build/information-cascades.ep")
    with TemporaryDirectory() as tmp:
        source = Path(tmp) / "study"
        restored = Path(tmp) / "restored"
        files = subprocess.check_output(["git", "ls-files", "-z"]).decode().split("\0")
        if "writeup/report.md" not in files:
            raise RuntimeError("Run this target in the study's Git checkout")
        for name in filter(
            None,
            files
            + [
                "writeup/report.html",
                "build/paper/cascades-paper.pdf",
                "build/site/index.html",
            ],
        ):
            path = Path(name)
            if path.is_symlink() or path.is_absolute() or ".." in path.parts:
                raise ValueError(name)
            dest = source / path
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(path.read_bytes())
        dest_package = Path(tmp) / "study.ep"
        ep(
            "file-trees",
            "create",
            source,
            "-o",
            dest_package,
            "-m",
            "Information cascade replication",
        )
        result = ep("file-trees", "materialize", dest_package, "-o", restored)
        if snapshot(source) != snapshot(restored):
            raise RuntimeError("Materialized FileTree differs from the input.")
        package.write_bytes(dest_package.read_bytes())
        print(f"Verified {result['file_count']} files in {package}")


if __name__ == "__main__":
    main()

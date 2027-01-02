"""Check a frozen source inventory and run independent Lean declaration checks."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import tempfile


def digest(paths):
    entries = {}
    for name in paths:
        path = Path(name)
        if path.is_absolute() or ".." in path.parts or not path.is_file():
            raise ValueError(f"Expected project-relative file: {name}")
        entries[name] = hashlib.sha256(path.read_bytes()).hexdigest()
    if not entries:
        raise ValueError("Empty source inventory")
    return hashlib.sha256(json.dumps(entries, sort_keys=True).encode()).hexdigest()


def check(manifest, expected):
    spec = json.loads(Path(manifest).read_text())
    actual = digest([manifest, *spec["sources"]])
    if actual != expected:
        raise ValueError("Frozen specification changed")
    modules = spec["imports"]
    if not modules or not spec["mutants"]:
        raise ValueError("Supply imports and at least one mutation counterexample")
    names = set()
    lines = []
    for module in modules:
        if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_.]*", module):
            raise ValueError("Invalid module")
        lines.append("import " + module)
    for key, entry in [(k, spec[k]) for k in ("proof", "witness", "coverage")] + list(spec["mutants"].items()):
        name, proposition = entry
        if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_.]*", name) or name in names:
            raise ValueError(f"{key}: expected distinct declaration")
        names.add(name)
        lines.extend([f"example : {proposition} := @{name}", f"#print axioms {name}"])
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "Assurance.lean"
        path.write_text("\n".join(lines) + "\n")
        result = subprocess.run(["lake", "env", "lean", str(path)], text=True,
                                stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=300)
        print(result.stdout)
        result.check_returncode()
        for name in names:
            match = re.search(r"'" + re.escape(name) +
                              r"' (?:does not depend on any axioms|depends on axioms:\s*\[([^\]]*)\])",
                              result.stdout)
            if not match or (match[1] and set(map(str.strip, match[1].split(","))) -
                             {"propext", "Classical.choice", "Quot.sound"}):
                raise ValueError(f"Missing or unapproved axiom report for {name}")
    print(f"Checked {len(names)} declarations against {actual}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest")
    parser.add_argument("--expected")
    args = parser.parse_args()
    if args.expected:
        check(args.manifest, args.expected)
    else:
        print(digest([args.manifest, *json.loads(Path(args.manifest).read_text())["sources"]]))

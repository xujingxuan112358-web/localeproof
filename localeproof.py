"""Compare JSON translations without uploading or printing message text."""
import argparse
from collections import Counter
import json
from pathlib import Path
import re
import sys

TOKEN = re.compile(r"\{\{\s*([\w.-]+)\s*\}\}|(?<![{$])\{([\w.-]+)\}(?!\})|\$\{([\w.-]+)\}|%\(([\w.-]+)\)([sdf])")


def tokens(message):
    result = Counter()
    for match in TOKEN.finditer(message):
        double, single, dollar, percent, kind = match.groups()
        token = ("{{" + double + "}}" if double else
                 "{" + single + "}" if single else
                 "${" + dollar + "}" if dollar else
                 "%(" + percent + ")" + kind)
        result[token] += 1
    return result


def unique(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError(f"duplicate key {key!r}")
        obj[key] = value
    return obj


def invalid(value):
    raise ValueError(f"invalid JSON constant {value}")


def read(path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"),
                      object_pairs_hook=unique, parse_constant=invalid)


def compare(base, target, path=""):
    def issue(code, **details):
        return dict(path=path, code=code, **details)

    if type(base) is not type(target):
        if {type(base), type(target)} != {float, int}:
            yield issue("type", expected=type(base).__name__, actual=type(target).__name__)
    elif isinstance(base, (dict, list)):
        if isinstance(base, list):
            base, target = dict(enumerate(base)), dict(enumerate(target))
        for key in sorted(base.keys() | target.keys()):
            pointer = path + "/" + str(key).replace("~", "~0").replace("/", "~1")
            if key not in target:
                yield dict(path=pointer, code="missing")
            elif key not in base:
                yield dict(path=pointer, code="extra")
            else:
                yield from compare(base[key], target[key], pointer)
    elif isinstance(base, str):
        if base.strip() and not target.strip():
            yield issue("empty")
        expected, actual = tokens(base), tokens(target)
        if expected != actual:
            yield issue("variables", missing=sorted((expected - actual).elements()),
                        extra=sorted((actual - expected).elements()))


def inventory(root):
    """Return relative paths so language trees can be compared by namespace."""
    names = set()

    def fail(error):
        raise error

    import os
    for folder, _, files in os.walk(root, onerror=fail):
        for name in files:
            if name.endswith(".json"):
                names.add((Path(folder) / name).relative_to(root))
    return names


def reports_for(source, targets):
    root = Path(source)
    if not root.is_dir():
        base = read(root)
        for file in targets:
            yield report(file, base)
        return

    files = inventory(root)
    if not files:
        raise ValueError("no .json files in source directory")
    originals = {}
    for name in sorted(files):
        try:
            originals[name] = read(root / name)
        except (OSError, ValueError, RecursionError) as error:
            raise ValueError(f"{name}: {error}") from error
    for file in targets:
        target = Path(file)
        try:
            if not target.is_dir():
                raise ValueError("expected a translation directory")
            found = inventory(target)
        except (OSError, ValueError) as error:
            yield input_error(file, error)
            continue
        for name in sorted(files | found):
            path = str(target / name)
            if name in files and name in found:
                yield report(path, originals[name])
            else:
                code = "missing-file" if name in files else "extra-file"
                yield dict(file=path, issues=[dict(path="", code=code)])


def input_error(file, error):
    return dict(file=file, issues=[dict(code="input", path="", error=str(error))])


def report(file, base):
    try:
        return dict(file=file, issues=list(compare(base, read(file))))
    except (OSError, ValueError, RecursionError) as error:
        return input_error(file, error)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", help="reference JSON file or directory")
    parser.add_argument("targets", nargs="+", help="translated files or matching directories")
    parser.add_argument("--json", action="store_true", help="emit a JSON array")
    args = parser.parse_args(argv)
    try:
        reports = list(reports_for(args.source, args.targets))
    except (OSError, ValueError, RecursionError) as error:
        reports = [input_error(args.source, error)]
    status = max((2 if item["code"] == "input" else 1
                  for row in reports for item in row["issues"]), default=0)
    if args.json:
        print(json.dumps(reports, indent=2))
    else:
        for report in reports:
            print(f"{report['file']}: {len(report['issues'])} issue(s)")
            for item in report["issues"]:
                details = {k: v for k, v in item.items() if k not in ("path", "code")}
                print(" ", json.dumps(item["path"], ensure_ascii=True), item["code"],
                      json.dumps(details, ensure_ascii=False) if details else "")
    return status


if __name__ == "__main__":
    sys.exit(main())

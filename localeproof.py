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


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source")
    parser.add_argument("targets", nargs="+")
    parser.add_argument("--json", action="store_true", help="emit a JSON array")
    args = parser.parse_args(argv)
    reports = []
    status = 0
    for index, file in enumerate([args.source, *args.targets]):
        try:
            data = read(file)
            if index == 0:
                source = data
                continue
            issues = list(compare(source, data))
            status = max(status, int(bool(issues)))
        except (OSError, ValueError, RecursionError) as error:
            issues = [dict(code="input", path="", error=str(error))]
            status = 2
        reports.append(dict(file=file, issues=issues))
        if index == 0:
            break
    if args.json:
        print(json.dumps(reports, indent=2))
    else:
        for report in reports:
            print(f"{report['file']}: {len(report['issues'])} issue(s)")
            for item in report["issues"]:
                details = {k: v for k, v in item.items() if k not in ("path", "code")}
                print(" ", json.dumps(item["path"], ensure_ascii=False), item["code"],
                      json.dumps(details, ensure_ascii=False) if details else "")
    return status


if __name__ == "__main__":
    sys.exit(main())

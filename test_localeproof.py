import contextlib
import io
import json
import unittest
import localeproof as lp


class Checks(unittest.TestCase):
    def test_reorder(self):
        self.assertEqual(list(lp.compare("{{ x }} {y}", "{y} {{x}}")), [])

    def test_repeat(self):
        self.assertEqual(next(lp.compare("{x}{x}", "{x}"))["missing"], ["{x}"])

    def test_styles(self):
        self.assertEqual(lp.tokens("${x} %(n)d {{a.b}} {0}"),
                         {"${x}": 1, "%(n)d": 1, "{{a.b}}": 1, "{0}": 1})

    def test_pointer(self):
        self.assertEqual(next(lp.compare({"a~/": [1]}, {"a~/": []}))["path"], "/a~0~1/0")

    def test_types(self):
        self.assertEqual(next(lp.compare(True, 1))["code"], "type")
        self.assertEqual(list(lp.compare(1, 1.5)), [])

    def test_blank(self):
        self.assertEqual(next(lp.compare("Hi", "  "))["code"], "empty")

    def test_duplicate(self):
        with self.assertRaises(ValueError):
            lp.unique([("x", 1), ("x", 2)])

    def run_cli(self, *files):
        with contextlib.redirect_stdout(io.StringIO()) as out:
            status = lp.main(["--json", *files])
        return status, json.loads(out.getvalue())

    def test_valid(self):
        self.assertEqual(self.run_cli("examples/en.json", "examples/zh.json")[0], 0)

    def test_broken(self):
        status, report = self.run_cli("examples/en.json", "examples/broken.json")
        self.assertEqual(status, 1)
        self.assertEqual(len(report[0]["issues"]), 4)

    def test_bad_input(self):
        status, report = self.run_cli("examples/en.json", "localeproof.py", "examples/zh.json")
        self.assertEqual(status, 2)
        self.assertEqual(report[1]["issues"], [])

# LocaleProof

Catch broken variables and missing keys before shipping JSON translations.
One Python file, no dependencies, no network access. Python 3.10+.

## Try it

Run from the checkout or copy localeproof.py into your project.

```sh
python3 localeproof.py examples/en.json examples/zh.json
python3 localeproof.py --json examples/en.json examples/broken.json
```

The first command passes. The second deliberately exits 1 with four findings.
For example, the Chinese cart total lost its currency variable. The report points
to the field to edit, even when translations reorder variables.

```json
{"path":"/cart/total","code":"variables","missing":["{{currency}}"],"extra":[]}
```

## Use in CI

After checkout and Python setup, add a step like this to your workflow.
List each target explicitly so a missing file fails the build.

```yaml
- name: Validate translations
  run: python3 localeproof.py locales/en.json locales/zh.json locales/fr.json
```

Exit codes are 0 for clean, 1 for findings and 2 for invalid input or usage.
With --json, stdout contains an array of file reports with an issues array.
Paths use JSON Pointer escaping. An empty path identifies the root.
Duplicate keys and nonstandard NaN or Infinity constants are input errors.

## Scope

- Checks missing and extra keys, array positions, type changes, blank translations and variable counts.
- Supports simple named or numbered tokens like `{name}`, `{{ user.id }}`, `${amount}` and `%(count)d` (s, d, f).
- Compares structure only for numbers, booleans and null. Does not judge language quality.
- Nested ICU messages, escaped literals, plural rules and expressions need a format-specific parser. Literal braces can produce false positives.

## 中文使用说明

把原文 JSON 放在第一个参数，后面可跟多个译文文件。工具在本地运行，无需 API 密钥。
上面的第二条命令会报告四处问题。可对照 examples/zh.json 修复 broken.json，再运行一次。
返回码 0 表示通过，1 表示译文存在差异，2 表示文件或参数错误。

## Contributing

Run `python3 -m unittest -v` before opening a pull request.
For a bug, include a minimal synthetic source and target, Python version,
actual output and expected outcome. Remove private messages and customer data.
For new placeholder formats include a test for literal text that should stay untouched.

A complete optional workflow is in docs/github-actions.yml.example. To enable it, copy it to .github/workflows/test.yml with a workflow-authorized account.

## License

Released under the [MIT License](LICENSE).

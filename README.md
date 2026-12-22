# LocaleProof

**Find missing JSON files, keys and variables before a translation reaches production.**

[中文快速开始](#中文使用说明) · [Report a bug](https://github.com/xujingxuan112358-web/localeproof/issues/new)

A checkout page expects `{{amount}} {{currency}}`. A translation keeps the amount but drops the currency.
LocaleProof points to `/cart/total` and names the missing variable. Reordering the two variables is fine.

Checks run locally with Python 3.10+ and zero runtime dependencies. No API key or telemetry.

## Check your own project

With uv and Git installed, run directly from the release tag:

```sh
uvx --from git+https://github.com/xujingxuan112358-web/localeproof.git@v0.2.0 localeproof locales/en locales/zh
```

Or clone and run with Python alone:

```sh
git clone https://github.com/xujingxuan112358-web/localeproof.git
cd localeproof
python3 localeproof.py examples/en.json examples/zh.json
python3 localeproof.py --json examples/en.json examples/broken.json
```

The first command passes. The second deliberately exits 1 with four findings.
For example, the Chinese cart total lost its currency variable. The report points
to the field to edit, even when translations reorder variables.

```json
{"path":"/cart/total","code":"variables","missing":["{{currency}}"],"extra":[]}
```

## Compare language directories

```sh
python3 localeproof.py locales/en locales/fr locales/zh
```

Directories are matched recursively by relative path. If only English has
`shop/cart.json`, French reports `missing-file`. A French-only file reports
`extra-file`. Shared files are checked for key and variable differences.
An empty source tree or absent target directory is an input error. Only lowercase
`.json` files are scanned. For flat layouts use `locales/en.json locales/fr.json`.

## Use in CI

After checkout and Python setup, add a step like this to your workflow.
List each target explicitly so a missing file fails the build.

```yaml
- name: Validate translations
  run: |
    python -m pip install git+https://github.com/xujingxuan112358-web/localeproof.git@v0.2.0
    localeproof locales/en.json locales/zh.json locales/fr.json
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
下载仓库后，在仓库根目录运行以下命令。第一条通过，第二条会报告四处问题。

```sh
python3 localeproof.py examples/en.json examples/zh.json
python3 localeproof.py examples/en.json examples/broken.json
```

如果每个语言有独立目录，可运行 `python3 localeproof.py locales/en locales/zh`，按相对路径递归检查。
可对照 examples/zh.json 修复 broken.json，再运行一次。
返回码 0 表示通过，1 表示译文存在差异，2 表示文件或参数错误。

## Contributing

Run `python3 -m unittest -v` before opening a pull request.
For a bug, include a minimal synthetic source and target, Python version,
actual output and expected outcome. Remove private messages and customer data.
For new placeholder formats include a test for literal text that should stay untouched.

Tried it on a real project? [Share a result](https://github.com/xujingxuan112358-web/localeproof/issues/new?template=feedback.md) with your framework, file layout and one thing that helped or got in the way.

## License

Released under the [MIT License](LICENSE).

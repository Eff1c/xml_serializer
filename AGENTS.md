# AGENTS.md

## Project overview

xml-serializer converts XML elements into Python dictionaries using a schema.
It supports nested tags, attributes, lists and custom value converters using
only the Python standard library at runtime. See [README.md](README.md) for usage.

## Project structure

- `xml_serializer/main.py`: public `xml_serialize` function and recursive schema processing.
- `xml_serializer/schema_items.py`: `BaseField`, `Tag` and `TagAttr`; maps XML field names to output keys.
- `xml_serializer/abstract_type.py`: base converter, string validation, whitespace trimming and nullable handling.
- `xml_serializer/converter_types.py`: built-in converters and `NestedType` for custom nested processing.
- `xml_serializer/__init__.py`: public package exports.
- `tests/`: pytest tests, XML fixtures and expected JSON responses.
- `tests/testing_requirements.txt`: test-only dependencies.
- `setup.py`: packaging metadata and supported Python versions.

## Setup and tests

Run commands from the repository root. Use Python 3.11 for a baseline environment;
check `setup.py` for the declared Python compatibility range.

```sh
python -m venv .venv
```

Activate the environment on Windows (PowerShell):

```powershell
.\.venv\Scripts\Activate.ps1
```

On Linux or macOS:

```sh
source .venv/bin/activate
```

Install the package and test dependencies:

```sh
python -m pip install .
python -m pip install -r tests/testing_requirements.txt
```

Run all tests, a single test case, and branch coverage:

```sh
python -m pytest
python -m pytest "tests/test_converter_types.py::TestConverterTypes::test_convert[test_case0]"
python -m pytest --cov=xml_serializer --cov-branch --cov-report=term-missing
```

Check the existing test results before making changes. Report unexpected failures,
known xfails and warnings separately. Do not hide failures by weakening tests.

## Code style

- Use four spaces for indentation and keep imports at the top of each file.
- Use `snake_case` for functions, methods and variables; use `PascalCase` for classes.
- Prefix internal helpers with `_`; follow existing relative imports within the package.
- Add useful type hints compatible with Python 3.9 and follow nearby conventions.
- Use concise docstrings for public functions and classes; follow the existing `:param:` and `:return:` style where appropriate.
- Use pytest parametrization for related cases. Check specific error messages when they distinguish different failure causes.
- New converter classes must include type hints
  and a concise class docstring.
- When updating README examples, keep the XML input,
  schema and expected output consistent.

## Rules

- Preserve the public API: `xml_serialize`, `Tag`, `TagAttr` and existing `converter_types` classes.
- Do not introduce third-party runtime dependencies; test dependencies stay separate.
- Do not change behavior without adding or updating tests and [README.md](README.md).
- Keep existing schema conventions and nullable handling unless a change is explicitly requested.
- Keep changes focused on the task. Do not alter package versions or release packages without approval.
- Run the full test suite before proposing changes; link known expected failures to their tracking tasks.

## How to add a new type

Add a converter to `converter_types.py` by subclassing `AbstractType` and
implementing `convert_method`. Reuse inherited `convert` for validation and nullable handling.

```python
class UppercaseString(AbstractType):
    def convert_method(self, value: str) -> str:
        return value.upper()
```

Use the converter instance in a `TagAttr` schema entry. Add tests in
`tests/test_converter_types.py` for valid input, invalid input where applicable,
and nullable behavior. Update README with the new type and its usage.

## Git workflow

- Create a focused branch from the current base: `fix/...`, `refactor/...`,
  `test/...`, or `docs/...` for documentation. Use `release/x.y.z` for releases only.
- Use short, descriptive commit messages, e.g. `test: add converter edge cases`.
- Keep unrelated changes and generated files out of commits.
- Open a pull request with a summary and actual test results; do not merge it yourself.

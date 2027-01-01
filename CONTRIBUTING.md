# Contributing

Thank you for considering a contribution to DocIntel Lite.

## Before opening a pull request

1. Search existing issues to avoid duplicate work.
2. For substantial changes, open an issue first to discuss the approach.
3. Keep changes focused and include tests for bug fixes or new behavior.
4. Update documentation when public behavior or command options change.

## Local setup

```bash
python -m pip install -e ".[dev]"
pytest
ruff check .
```

## Pull request checklist

- [ ] Tests added or updated.
- [ ] Existing tests pass locally.
- [ ] Ruff reports no new lint errors.
- [ ] Documentation updated where relevant.
- [ ] No private documents, credentials, or generated data included.

## Reporting security issues

Do not post private documents, credentials, or suspected exploitable vulnerabilities in a public issue. Contact the maintainer privately through the GitHub profile to coordinate responsible disclosure.

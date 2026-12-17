# Contributing

Thanks for contributing!

## Local Development

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
ruff check src/ tests/
pytest --cov=src --cov-report=term-missing tests/
```

## Guidelines

- Keep runtime dependencies minimal (zero external runtime deps where feasible).
- Add CLI subprocess integration tests and realistic fixtures in `examples/` for every new check or subcommand.
- Follow Conventional Commits (`feat:`, `fix:`, `test:`, `docs:`).

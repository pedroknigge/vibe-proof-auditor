# Contributing to vibe-proof-auditor

The checklist is collected public critiques of vibe-coded apps (secrets, weak auth, demo-only tests, and the rest). Repeated critiques improve an existing row. Add a scored row only when a concrete failure has an applicability condition, an observable result, and a test or trace that distinguishes it from safe behavior. Record the source claim and its limits in `references/claim-provenance.md`. A source's preferred framework or workflow is not a universal requirement. If a row is vague or redundant, sharpen or remove it rather than preserving it for length.

First off, thank you for considering contributing to `vibe-proof-auditor`.

## Development Setup

We use standard Python tools for development.

1. **Clone the repository:**
   ```bash
   git clone https://github.com/pedroknigge/vibe-proof-auditor.git
   cd vibe-proof-auditor
   ```

2. **Create a virtual environment (optional but recommended):**
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```

3. **Install development dependencies:**
   ```bash
   pip install ruff==0.17.8 mypy==1.19.1 pytest==8.4.2 pytest-cov==7.1.0
   ```

## Running Tests Locally

We use `unittest` for the main test suite, but you can also use `pytest` for coverage.

To run the standard tests:
```bash
python3 -m unittest discover -s tests -v
```

To run with coverage:
```bash
PYTHONPATH=. pytest --cov=vibe_proof_auditor tests/ -v
```

## Linting and Formatting

We use `ruff` and `mypy` to maintain code quality.

Run the linter:
```bash
ruff check vibe_proof_auditor tests
```

Format the code:
```bash
ruff format vibe_proof_auditor tests
```

Run type checking:
```bash
mypy vibe_proof_auditor tests
```

Please make sure all tests, linting, and type checking pass before submitting a pull request.

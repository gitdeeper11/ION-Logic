# Contributing to ION-Logic

Thank you for your interest in contributing to **ION-Logic**!

## How to Contribute

### 1. Report Bugs
- Use GitHub/GitLab Issues
- Include: Python version, OS, electrochemical environment, steps to reproduce
- Label: `bug`

### 2. Suggest Features
- Open an issue with label `enhancement`
- Describe the use case and expected behavior
- New electrochemical environments are welcome

### 3. Submit Code Changes

#### Prerequisites
```bash
pip install -e .[dev]
pre-commit install
```

Development Workflow

```bash
git clone https://github.com/YOUR_USERNAME/ION-Logic
cd ION-Logic
git checkout -b feature/your-feature-name
pytest tests/ -v
git commit -m "feat: add LFI parameter"
git push origin feature/your-feature-name
```

4. Update Documentation

· Edit README.md, docs/, or docstrings
· Ensure make docs builds successfully

Code Style

· Python: PEP 8 (use black)
· Type hints: Required for all public functions
· Docstrings: Google style

Testing Requirements

· All tests must pass: pytest tests/ -v
· Coverage should not decrease: pytest --cov=ion_logic
· New features require tests
· Physical constraints must be enforced in PINN layers

Commit Convention

Type Description
feat New feature
fix Bug fix
docs Documentation
test Testing
refactor Code refactor
perf Performance improvement

Questions?

Open an issue or email: gitdeeper@gmail.com

---

Thank you for contributing to electrochemical AI and ion transport monitoring! ⚡

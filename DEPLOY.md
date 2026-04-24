🚀 Deployment Guide for ION-Logic

Package Deployment (PyPI)

Prerequisites

```bash
pip install build twine
```

Build Package

```bash
python -m build
```

Upload to PyPI (Production)

```bash
twine upload dist/*
```

---

Docker Deployment

Build Image

```bash
docker build -t ion-logic:latest .
```

Run Container

```bash
docker run -it --rm ion-logic:latest --nifp 0.26 --dhct 0.22
```

---

CI/CD Pipeline (GitLab CI)

The .gitlab-ci.yml includes:

1. Test - Run unit tests on Python 3.11-3.12
2. Build - Create PyPI package
3. Deploy - Auto-deploy to PyPI on tags

Trigger Deployment

```bash
git tag v1.0.0
git push origin v1.0.0
```

---

Netlify Deployment (Documentation)

```bash
cd Netlify/
netlify deploy --prod
```

Configuration

· Site name: ion-logic.netlify.app
· Publish directory: Netlify/

---

Repository Mirrors

```bash
git push github main
git push gitlab main
git push bitbucket main
git push codeberg main
```

---

Verification

```bash
pip install ion-logic-engine
curl https://doi.org/10.5281/zenodo.19702569
curl https://ion-logic.netlify.app
```

---

For production deployments, ensure all tests pass and documentation is up to date.

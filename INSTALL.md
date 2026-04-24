📦 Installation Guide for ION-Logic

Quick Install (PyPI)

```bash
pip install ion-logic-engine
```

Install from Source

```bash
git clone https://github.com/gitdeeper11/ION-Logic.git
cd ION-Logic
pip install -e .
```

Verify Installation

```python
import ion_logic
print(ion_logic.__version__)  # 1.0.0
print(ion_logic.__doi__)      # 10.5281/zenodo.19702569
```

```bash
python bin/compute_lfi.py --platform test --verbose
```

---

Requirements

Package Version Required
Python 3.11+ ✅ Yes
numpy =1.24.0 ✅ Yes
scipy =1.10.0 ✅ Yes
pandas =2.0.0 ✅ Yes
torch =2.1.0 ✅ Yes
torchdiffeq =0.2.3 ✅ Yes
jax =0.4.25 ⚠️ Optional
impedance =0.4.1 ✅ Yes

---

Platform Support

Platform Support
Linux ✅ Fully tested
macOS ✅ Compatible
Windows ✅ Compatible
Termux (Android) ✅ Compatible

---

Docker Installation

```bash
docker pull gitdeeper11/ion-logic:latest
docker run --rm ion-logic --help
```

---

Uninstall

```bash
pip uninstall ion-logic-engine
```

---

For issues, open a ticket on GitHub/GitLab.

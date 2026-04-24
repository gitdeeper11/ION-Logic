# Changelog

All notable changes to ION-Logic will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

---

## [1.0.0] - 2026-04-22

### 🎉 Initial Release of ION-Logic

#### ✨ Added

**Core Framework - Lambda-Flow Index (LFI)**
- 6-parameter weighted composite index
- LFI = 0.26·NIFP* + 0.22·DHCT* + 0.20·RKT* + 0.16·MSC* + 0.10·ICFD* + 0.06·NTII*
- Environment-specific normalization and bias correction
- AI correction with sigmoid activation and learned bias terms (conc/thermal/EM)

**Six Physico-Informational Descriptors (from paper)**
- NIFP: Neural Ion-Flux Path (26%) - Nernst-Planck neural transport dynamics
- DHCT: Debye-Hückel Coupling Tensor (22%) - electrostatic theory, ion-ion correlations
- RKT: Redox Kinetic Tensor (20%) - Butler-Volmer kinetics, exchange current density
- MSC: Membrane Selectivity Coefficient (16%) - Nernst-Planck-Poisson selectivity
- ICFD: Ion Concentration Fractal Dimension (10%) - fractal electrochemistry topology
- NTII: Noise-Transport Inhibition Index (6%) - signal degradation suppression

**AI Architecture**
- Causal-CNN-1D: EIS spectrum processing with causal mask
- XGBoost: Tabular LFI with SHAP decomposition
- Neural ODE: Continuous-time ion flux modeling
- PINN: Physical constraints (Nernst-Planck, electroneutrality, thermodynamics)

**Transport Monitoring Engine**
- Real-time ionic coherence tracking across 42 platforms
- Nernst-Planck PDE solver with neural diffusion coefficients
- Debye-Hückel activity coefficient correction
- Butler-Volmer kinetics with neural exchange current
- Membrane selectivity and fouling detection
- Concentration field fractal dimension computation via box-counting
- Noise-transport inhibition quantification

**EIS Processing Module**
- Impedance spectrum parser (.mpt, .dta, .csv)
- Nyquist and Bode plot analysis
- Equivalent circuit fitting (Randles, Warburg, Gerischer)
- Real-time impedance health tracking

**Monitoring System**
- Real-time ionic coherence tracking
- Tipping point detection with critical slowing down (TCS + AR1)
- Alert engine with severity levels (EXCELLENT, GOOD, MODERATE, CRITICAL, COLLAPSE)
- SHAP-based intervention recommendations

**Visualization Module**
- LFI trajectory plotting with threshold lines
- Parameter contribution bar charts
- 3D ion flux field visualization
- Interactive Nyquist/Bode plots
- Concentration gradient mapping

**Validation Results (from paper)**
- LFI Prediction Accuracy: 93.1% (42-platform cross-validation, RMSE=6.9%)
- Ionic Coherence Failure Detection Rate: 94.8%
- False Alert Rate: 3.2%
- Mean Early Warning Lead Time: 38 days before macroscopic conductivity collapse
- ICFD × NIFP correlation: r = +0.934 (p < 0.001, n=5,148 ITUs)
- NIFP–LFI Correlation: r = +0.896 (p < 0.001)
- TCS Tipping Point Precursor: ρ = −0.881 (p < 0.001)
- AI vs Expert Electrochemist: 94.6% agreement (514 held-out ITUs)

**Dataset**
- 5,148 Ion Transport Units (ITUs)
- 42 experimental platforms
- 6 environment categories
- 8 years (2017–2025)

**Electrochemical Environments**
- Li-ion Battery Electrolytes (9 platforms)
- Biological Neural Channels (8 platforms)
- PEM Fuel Cell / Electrolyzer (8 platforms)
- Seawater Desalination (7 platforms)
- Solid-State Ionic Conductors (6 platforms)
- Industrial Electroplating Baths (4 platforms)

**Command Line Interface**
- `compute_lfi.py` with all parameter options
- `monitor_platform.py` real-time monitoring launcher
- Environment selection (6 environments)
- Verbose output mode
- Results directory configuration
- PDF report export

**Documentation**
- README.md with complete framework description
- CHANGELOG.md with version history
- AUTHORS.md with contributor information
- LICENSE (MIT)
- CITATION.cff for academic citation
- INSTALL.md and DEPLOY.md guides
- API reference documentation

**Configuration Files**
- default.yaml - Base transport configuration
- battery_electrolyte.yaml - Li-ion battery preset
- pem_fuel_cell.yaml - PEM membrane preset
- neural_channel.yaml - Biological channel preset
- desalination.yaml - Seawater desalination preset
- solid_state.yaml - Solid-state conductor preset
- electroplating.yaml - Industrial electroplating preset

**Infrastructure**
- GitLab CI/CD pipeline (.gitlab-ci.yml)
- Pre-commit hooks configuration
- ReadTheDocs configuration
- Dockerfile for containerization
- Makefile for common commands
- PyPI package configuration (pyproject.toml)
- GitHub Actions workflows (CI/CD)

**Testing Suite**
- Unit tests for all 6 parameters
- Unit tests for LFI computation
- Unit tests for transport solvers
- Unit tests for monitoring system
- Unit tests for EIS processing
- Integration tests for all 6 environments
- Full pipeline integration tests

**Netlify Web Pages**
- index.html - Landing page
- dashboard.html - Live LFI monitoring dashboard
- reports.html - Test reports and validation
- documentation.html - API documentation

---

### 🔧 Changed

- All code adapted to work with electrochemical impedance spectroscopy
- Compatible with Termux Android environment
- Reports saved as PDF/TXT/JSON
- Modular architecture for easy extension to new environments

---

### 📊 LFI Alert Levels

| LFI Range | Status | Indicator | Management Action |
|-----------|--------|-----------|-------------------|
| < 0.20 | EXCELLENT | 🟢 | Standard ionic coherence monitoring |
| 0.20 – 0.38 | GOOD | 🟡 | Seasonal impedance spectroscopy review |
| 0.38 – 0.58 | MODERATE | 🟠 | Electrolyte redesign planning required |
| 0.58 – 0.78 | CRITICAL | 🔴 | Emergency transport recalibration |
| > 0.78 | COLLAPSE | ⚫ | Immediate ionic recovery protocol |

---

### 📁 Project Structure

```

ION-Logic/
├── ion_logic/                 # Core Python package
│   ├── core/                  # LFI and 6 descriptors
│   ├── transport/             # Nernst-Planck solvers
│   ├── models/                # AI ensemble models
│   ├── redox/                 # Butler-Volmer kinetics
│   ├── membranes/             # Membrane transport
│   ├── eis/                   # Impedance spectroscopy
│   ├── monitoring/            # Coherence tracking
│   └── visualization/         # Plotting and dashboard
├── bin/                       # CLI scripts
├── tests/                     # Unit and integration tests
├── examples/                  # Usage examples
├── config/                    # Environment configurations
├── docs/                      # Documentation
├── Netlify/                   # Web pages
├── scripts/                   # Utility scripts
├── data/                      # Reference data (5,148 ITUs)
├── results/                   # Reports directory
└── notebooks/                 # Jupyter notebooks

```

---

### 🔗 Links

- **Documentation:** https://ion-logic.netlify.app
- **Dashboard:** https://ion-logic.netlify.app/dashboard
- **PyPI:** https://pypi.org/project/ion-logic-engine/
- **GitLab:** https://gitlab.com/gitdeeper11/ION-Logic
- **GitHub:** https://github.com/gitdeeper11/ION-Logic
- **Zenodo:** https://doi.org/10.5281/zenodo.19702569

---

### 👥 Authors

**Samir Baladi** - Principal Investigator
- Ronin Institute / Rite of Renaissance
- Email: gitdeeper@gmail.com
- ORCID: 0009-0003-8903-0029

---

## [Unreleased]

### Planned for v1.1.0
- Real-time impedance streaming
- Enhanced 3D ion flux visualization
- Additional environments (molten salts, cryogenic electrolytes)
- Improved PINN convergence for concentrated solutions

### Planned for v2.0.0
- General-relativistic ion transport (extreme gravity wells)
- Quantum tunneling proton transport (T < 270 K)
- Integration with major DFT backends (VASP, CP2K)
- Multi-objective Pareto optimization for simultaneous transport targets

---

*"Information flows through ions. ION-Logic is the conductor of the chemical current."*

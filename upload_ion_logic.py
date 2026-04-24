#!/usr/bin/env python3

"""ION-Logic v1.0.0 Upload to PyPI"""

import requests
import hashlib
import os
import glob

# ION-Logic PyPI API Token
TOKEN = os.environ.get("PYPI_TOKEN", "")

print("="*60)
print("🔴 ION-Logic v1.0.0 Upload - PyPI")
print("="*60)

# Read README.md
readme_path = "README.md"
if os.path.exists(readme_path):
    with open(readme_path, 'r', encoding='utf-8') as f:
        readme = f.read()
    print(f"📄 README.md: {len(readme)} characters")
else:
    print("⚠️ README.md not found, using fallback description")
    readme = "ION-Logic: Neural Ion-Kinetic Intelligence for Electrochemical Flow Prediction and Redox Dynamics Control"

# Find distribution files
wheel_files = glob.glob("dist/*.whl")
tar_files = glob.glob("dist/*.tar.gz")

if not wheel_files and not tar_files:
    print("\n❌ No distribution files found. Building package...")
    os.system("python -m build")
    
    wheel_files = glob.glob("dist/*.whl")
    tar_files = glob.glob("dist/*.tar.gz")

print(f"\n📦 Files to upload:")
for f in wheel_files + tar_files:
    print(f"   • {os.path.basename(f)}")

# Classifiers as list - will be converted to string properly
classifiers_list = [
    'Development Status :: 4 - Beta',
    'Intended Audience :: Science/Research',
    'License :: OSI Approved :: MIT License',
    'Programming Language :: Python :: 3',
    'Programming Language :: Python :: 3.11',
    'Programming Language :: Python :: 3.12',
    'Topic :: Scientific/Engineering :: Chemistry',
    'Topic :: Scientific/Engineering :: Artificial Intelligence',
    'Topic :: Scientific/Engineering :: Physics',
]

# Upload each file
for filepath in wheel_files + tar_files:
    filename = os.path.basename(filepath)
    print(f"\n📤 Uploading: {filename}")

    # Determine file type
    if filename.endswith('.tar.gz'):
        filetype = 'sdist'
        pyversion = 'source'
    else:
        filetype = 'bdist_wheel'
        pyversion = 'py3'

    # Calculate hashes
    with open(filepath, 'rb') as f:
        content = f.read()
    md5_hash = hashlib.md5(content).hexdigest()
    sha256_hash = hashlib.sha256(content).hexdigest()

    # Upload data
    data = {
        ':action': 'file_upload',
        'metadata_version': '2.1',
        'name': 'ion-logic-engine',
        'version': '1.0.0',
        'filetype': filetype,
        'pyversion': pyversion,
        'md5_digest': md5_hash,
        'sha256_digest': sha256_hash,
        'description': readme,
        'description_content_type': 'text/markdown',
        'author': 'Samir Baladi',
        'author_email': 'gitdeeper@gmail.com',
        'license': 'MIT',
        'summary': 'ION-Logic: Neural Ion-Kinetic Intelligence for Electrochemical Flow Prediction and Redox Dynamics Control — A Physics-Informed AI Framework for Lambda-Flow Index Computation, Nernst-Planck Neural Transport Modeling, and Redox Kinetic Tensor Prediction',
        'home_page': 'https://ion-logic.netlify.app',
        'requires_python': '>=3.11',
        'keywords': 'ion-transport, electrochemistry, AI, physics-informed, LFI, Nernst-Planck, Debye-Hückel, Butler-Volmer, impedance-spectroscopy, electroanalytical-chemistry, battery-monitoring, fuel-cells, neural-channels, desalination, solid-state-electrolytes, electroplating',
        'classifiers': '\n'.join(classifiers_list)
    }

    # Upload file
    with open(filepath, 'rb') as f:
        response = requests.post(
            'https://upload.pypi.org/legacy/',
            files={'content': (filename, f, 'application/octet-stream')},
            data=data,
            auth=('__token__', TOKEN),
            timeout=60,
            headers={'User-Agent': 'ION-Logic-Uploader/1.0'}
        )

    print(f"   Status: {response.status_code}")

    if response.status_code == 200:
        print("   ✅✅✅ Successfully uploaded!")
    else:
        print(f"   ❌ Error: {response.text[:300]}")

print("\n" + "="*60)
print("🔗 https://pypi.org/project/ion-logic-engine/1.0.0/")
print("="*60)

#!/usr/bin/env python3

"""ION-Logic v1.0.0 Upload to PyPI - Fixed Classifiers"""

import requests
import hashlib
import os
import glob
import json

# ION-Logic PyPI API Token
TOKEN = os.environ.get("PYPI_TOKEN", "")

print("="*60)
print("🔴 ION-Logic v1.0.0 Upload - PyPI")
print("="*60)

# Read README.md
with open('README.md', 'r', encoding='utf-8') as f:
    readme = f.read()
print(f"📄 README.md: {len(readme)} characters")

# Find distribution files
wheel_files = glob.glob("dist/*.whl")
tar_files = glob.glob("dist/*.tar.gz")

print(f"\n📦 Files to upload:")
for f in wheel_files + tar_files:
    print(f"   • {os.path.basename(f)}")

# Classifiers as a LIST (not string) - this is the correct format for PyPI API
classifiers = [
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

    # Prepare multipart form data
    # PyPI API expects classifiers as a list in the data field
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
        'summary': 'ION-Logic: Neural Ion-Kinetic Intelligence for Electrochemical Flow Prediction and Redox Dynamics Control',
        'home_page': 'https://ion-logic.netlify.app',
        'requires_python': '>=3.11',
        'keywords': 'ion-transport, electrochemistry, AI, physics-informed, LFI',
        'project_urls': json.dumps({
            'Homepage': 'https://ion-logic.netlify.app',
            'Documentation': 'https://ion-logic.netlify.app/docs',
            'Repository': 'https://gitlab.com/gitdeeper11/ION-Logic',
            'DOI': 'https://doi.org/10.5281/zenodo.19702569',
        }),
    }
    
    # Add classifiers as a list - this is the key fix
    for i, classifier in enumerate(classifiers):
        data[f'classifier.{i+1}'] = classifier

    # Upload file
    with open(filepath, 'rb') as f:
        files = {'content': (filename, f, 'application/octet-stream')}
        response = requests.post(
            'https://upload.pypi.org/legacy/',
            files=files,
            data=data,
            auth=('__token__', TOKEN),
            timeout=60,
            headers={'User-Agent': 'ION-Logic-Uploader/1.0'}
        )

    print(f"   Status: {response.status_code}")

    if response.status_code == 200:
        print("   ✅✅✅ Successfully uploaded!")
    else:
        print(f"   ❌ Error: {response.text[:500]}")

print("\n" + "="*60)
print("🔗 https://pypi.org/project/ion-logic-engine/1.0.0/")
print("="*60)
print("\n📦 Install with: pip install ion-logic-engine")

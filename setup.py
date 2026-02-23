from setuptools import setup, find_packages
import os
import re

# Get version from src/gh_labeler/__init__.py by parsing the file
def get_version():
    init_path = os.path.join(os.path.dirname(__file__), 'src', 'gh_labeler', '__init__.py')
    with open(init_path, 'r', encoding='utf-8') as f:
        content = f.read()
    version_match = re.search(r'^__version__\s*=\s*["\']([^"\']+)["\']', content, re.MULTILINE)
    if version_match:
        return version_match.group(1)
    raise RuntimeError("Unable to find version string in __init__.py")

version = get_version()

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

with open("requirements.txt", "r", encoding="utf-8") as fh:
    requirements = [line.strip() for line in fh if line.strip() and not line.startswith("#")]

setup(
    name="gh-labeler",
    version=version,
    author="Javier",
    description="A universal Python CLI tool for automated GitHub PR labeling",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/jterceiro/gh-labeler",
    packages=find_packages(where='src'),
    package_dir={'': 'src'},
    classifiers=[
        "Programming Language :: Python :: 3",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
    ],
    python_requires=">=3.7",
    install_requires=requirements,
    entry_points={
        "console_scripts": [
            "gh-labeler=gh_labeler.cli:main",
        ],
    },
)

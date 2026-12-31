#!/bin/bash
#
# Script that makes changes in preparation of a new release, such as updating
# the version and documentation.

VERSION=$(date -u +"%Y%m%d")

# Update the Python module version.
sed "s/__version__ = \"[0-9]*\"/__version__ = \"${VERSION}\"/" -i artifacts/__init__.py

# Update the version in the pyproject configuration.
sed "s/version = \"[0-9]*\"/version = \"${VERSION}\"/" -i pyproject.toml

# Ensure shebangs of Python scripts are consistent.
find artifacts docs tests utils run_tests.py -name '*.py' -exec sed '1s?^#!.*$?#!/usr/bin/env python3?' -i {} \;

# Update the version in the dpkg configuration files.
DPKG_DATE=$(date -R)

cat > config/dpkg/changelog << EOT
artifacts (${VERSION}-1) unstable; urgency=low

  * Auto-generated

 -- Forensic artifacts <forensicartifacts@googlegroups.com>  ${DPKG_DATE}
EOT

# Regenerate the statistics documentation.
PYTHONPATH=. ./artifacts/scripts/stats.py > docs/sources/background/Stats.md

# Regenerate the API documentation.
tox -edocs

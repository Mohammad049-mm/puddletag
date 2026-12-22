#!/bin/bash
set -e

WORKDIR=$(pwd)
TMPDIR=$(mktemp -d)
trap "rm -rf $TMPDIR" EXIT

if [ -n "$1" ]; then
    VER="$1"
else
    VER=$(python3 -c '
import re
for f in ("pyproject.toml", "puddlestuff/__init__.py", "setup.py"):
    try:
        m = re.search(r"(?:__version__|version)\s*=\s*[\"\x27]([^\"\x27]+)[\"\x27]", open(f).read())
        if m:
            print(m.group(1))
            break
    except FileNotFoundError:
        pass
' 2>/dev/null)
fi

if [ -z "$VER" ]; then
    VER=$(git describe --tags --abbrev=0 2>/dev/null | sed 's/^v//')
fi

if [ -z "$VER" ]; then
    VER="3.0.0"
fi

echo "==> Baue puddletag Version: $VER direkt im Git-Ordner"

# Archiv in temporärem Ordner bauen
tar --exclude='.git' --exclude='.venv' --exclude='build-puddletag.sh' \
    --exclude='puddletag.spec' --exclude='*.rpm' \
    --transform="s,^\.,puddletag-${VER}," \
    -czf "$TMPDIR/puddletag-${VER}.tar.gz" .

# Version in der lokalen .spec-Datei setzen
sed -i "s|^%global pkg_version.*|%global pkg_version ${VER}|" "$WORKDIR/puddletag.spec"

# RPM bauen und das fertige Paket direkt in den Git-Ordner legen
rpmbuild --define "_topdir $TMPDIR" \
         --define "_sourcedir $TMPDIR" \
         --define "_rpmdir $WORKDIR" \
         -bb "$WORKDIR/puddletag.spec"

# Das fertige RPM aus dem Unterordner x86_64 direkt hierher verschieben
mv "$WORKDIR/x86_64/"*.rpm "$WORKDIR/"
rmdir "$WORKDIR/x86_64"

echo "==> Fertig! Das Paket liegt direkt hier: $WORKDIR/"

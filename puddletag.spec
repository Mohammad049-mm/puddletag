%{?python_disable_dependency_generator}
%global debug_package %{nil}
%global _missing_build_ids_terminate_build 0
%global pkg_version 3.0.0

Name:           puddletag
Version:        %(echo %{pkg_version} | sed -E 's/(rc|b|a)/~\1/')
Release:        1
Summary:        Custom Fedora GNOME build of puddletag
License:        GPL-3.0-or-later
Source0:        %{name}-%{pkg_version}.tar.gz

BuildRequires:  python3-devel
BuildRequires:  pyproject-rpm-macros
BuildRequires:  python3-setuptools
BuildRequires:  python3-wheel
BuildRequires:  desktop-file-utils

Requires:       python3-pyqt6
Requires:       qt6-qtwayland
Requires:       python3-mutagen
Requires:       python3-pyparsing
Requires:       python3-configobj
Requires:       python3-unidecode
Requires:       python3-audioread
Requires:       python3-requests
Requires:       python3-send2trash

%description
Custom build of puddletag %{pkg_version} audio tag editor for Fedora GNOME.

%prep
%autosetup -n %{name}-%{pkg_version}
find . -type f -exec sed -i 's|#!/home/mohammad/Dokumente/github/puddletag/.venv/bin/python3|#!/usr/bin/python3|g' {} + 2>/dev/null || :

%build
%pyproject_wheel

%install
%pyproject_install
%pyproject_save_files -L puddlestuff

mkdir -p %{buildroot}%{python3_sitelib}/puddlestuff/plugins
cp -r puddlestuff/plugins/* %{buildroot}%{python3_sitelib}/puddlestuff/plugins/
rm -rf %{buildroot}%{python3_sitelib}/puddlestuff/plugins/multisource/libs/bin
echo "%{python3_sitelib}/puddlestuff/plugins/multisource/libs" > %{buildroot}%{python3_sitelib}/puddletag-multisource.pth
cp -a acoustid.py %{buildroot}%{python3_sitelib}/
cp -ar pyacoustid-*.dist-info %{buildroot}%{python3_sitelib}/ 2>/dev/null || :
install -Dm 0755 fpcalc %{buildroot}%{_bindir}/fpcalc

install -Dm 0644 puddletag.png %{buildroot}%{_datadir}/pixmaps/puddletag.png
install -Dm 0644 puddletag.1 %{buildroot}%{_mandir}/man1/puddletag.1
desktop-file-validate %{buildroot}%{_datadir}/applications/puddletag.desktop || :

%files -f %{pyproject_files}
%license LICENSE
%doc README.md
%{_bindir}/puddletag
%{_bindir}/fpcalc
%{python3_sitelib}/acoustid.py
%{python3_sitelib}/__pycache__/acoustid*
%{python3_sitelib}/pyacoustid-*.dist-info/
%{python3_sitelib}/puddlestuff/plugins/multisource/libs/
%{python3_sitelib}/puddletag-multisource.pth
%{_datadir}/applications/puddletag.desktop
%{_datadir}/pixmaps/puddletag.png
%{_datadir}/icons/hicolor/256x256/apps/puddletag.png
%{_datadir}/metainfo/net.puddletag.puddletag.metainfo.xml
%{_mandir}/man1/puddletag.1*

%changelog
* Tue Dec 22 2026 Mohammad <mohammad@localhost> - 3.0.0~rc1-1
- Disable automatic python dist generator and fix Fedora package names

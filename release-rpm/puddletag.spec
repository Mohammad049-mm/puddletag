%{?python_disable_dependency_generator}
%undefine _py3_shebang_s
%global debug_package %{nil}

Name:           puddletag
Version:        3.0.0b1
Release:        1
Summary:        Custom Fedora GNOME build of puddletag
License:        GPL-3.0-or-later
Source0:        %{name}-%{version}.tar.gz

BuildRequires:  python3-devel
BuildRequires:  pyproject-rpm-macros
BuildRequires:  python3-setuptools
BuildRequires:  python3-wheel
BuildRequires:  desktop-file-utils

Requires:       python3-pyqt6
Requires:       python3-mutagen
Requires:       python3-pyparsing
Requires:       python3-configobj
Requires:       python3-unidecode
Requires:       python3-audioread
Requires:       python3-requests
Requires:       chromaprint-tools

%description
Custom build of puddletag 3.0.0b1 audio tag editor for Fedora GNOME.

%prep
%autosetup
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
install -Dm 0644 puddletag.desktop %{buildroot}%{_datadir}/applications/puddletag.desktop
install -Dm 0644 puddletag.png %{buildroot}%{_datadir}/pixmaps/puddletag.png
install -Dm 0644 puddletag.1 %{buildroot}%{_mandir}/man1/puddletag.1
desktop-file-validate %{buildroot}%{_datadir}/applications/puddletag.desktop || :

%files -f %{pyproject_files}
%license LICENSE
%doc README.md
%{_bindir}/puddletag
%{python3_sitelib}/puddlestuff/plugins/multisource/libs/
%{python3_sitelib}/puddletag-multisource.pth
%{_datadir}/applications/puddletag.desktop
%{_datadir}/pixmaps/puddletag.png
%{_mandir}/man1/puddletag.1*

%changelog
* Fri Dec 18 2026 Mohammad <mohammad@localhost> - 3.0.0b1-1
- Remove bundled venv bin scripts and add .pth for multisource

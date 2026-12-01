%undefine _debugsource_packages
%global debug_package %{nil}
%global _python_bytecompile_extra 0
# The private tree vendors Django 5.2. Cooker has Django 6, so it must not
# provide or require python dist names. The pythondist fileattr matches any
# ".../lib/pythonX.Y/site-packages/*.dist-info", which includes this venv.
%global __provides_exclude_from ^/usr/lib/authentik/
%global __pythondist_requires %{nil}
%global __pythondist_provides %{nil}
# gi-find-deps scans every .py and .js. Nothing in this tree is a typelib.
%global __typelib_exclude_path ^(%{_docdir}/packages/|/usr/lib/authentik/)

# Offline build of authentik 2026.8.7.
# Upstream tag version/2026.8.7, commit 37f6d5ecba4c29ad63bb60b1f0fe742560dcb050.
# authentik/enterprise is omitted: its license forbids redistribution.
# The web UI is built on the packager (Node 26, pnpm 11.20.0, NODE_ENV=production)
# and shipped as a dist tarball. ABF has no network and does not need Node.
# Rust, Go, and Python crates are vendored the same way.
# The uv.lock pins cffi 2.0.0 for Python 3.14. cryptography 50 requires
# cffi >= 2.1 when building on Python 3.15, so the vendor tree has 2.1.1.
# python-kadmin-rs is built against MIT Kerberos only.
# Client-side JavaScript, including the enterprise UI bundle, is MIT.

%global git_build_hash 37f6d5ecba4c29ad63bb60b1f0fe742560dcb050
%global ak_libdir %{_prefix}/lib/authentik

Name:		authentik
Version:	2026.8.7
Release:	1
Summary:	Identity provider and single sign-on server
License:	MIT
Group:		System/Servers
URL:		https://goauthentik.io/
Source0:	authentik-%{version}.tar.xz
Source1:	authentik-%{version}-python.tar.xz
Source2:	authentik-%{version}-cargo.tar.xz
Source3:	authentik-%{version}-go.tar.xz
Source4:	authentik-%{version}-web.tar.xz
Source10:	authentik.service
Source11:	authentik-worker.service
Source12:	authentik.sysusers
Source13:	authentik.tmpfiles
Source14:	authentik.config.yml
Patch0:		authentik-file-backend.patch
Patch1:		authentik-kadmin-mit.patch

BuildRequires:	pkgconfig(python)
BuildRequires:	pkgconfig(openssl)
BuildRequires:	pkgconfig(libffi)
BuildRequires:	pkgconfig(libpq)
BuildRequires:	pkgconfig(libxml-2.0)
BuildRequires:	pkgconfig(libxslt)
BuildRequires:	pkgconfig(xmlsec1)
BuildRequires:	pkgconfig(krb5)
BuildRequires:	pkgconfig(libsodium)
BuildRequires:	pkgconfig(yaml-0.1)
BuildRequires:	pkgconfig(zlib)
BuildRequires:	pkgconfig(systemd)
BuildRequires:	systemd-rpm-macros
BuildRequires:	clang
BuildRequires:	cmake
BuildRequires:	make
BuildRequires:	golang >= 1.27
BuildRequires:	rust
BuildRequires:	cargo
BuildRequires:	python%{pyver}dist(pip)
# venv runs ensurepip. The module and its wheel are not in the python package.
BuildRequires:	python-ensurepip
BuildRequires:	python%{pyver}dist(setuptools)
BuildRequires:	python%{pyver}dist(wheel)
BuildRequires:	python%{pyver}dist(hatchling)
BuildRequires:	python%{pyver}dist(hatch-vcs)
BuildRequires:	python%{pyver}dist(hatch-fancy-pypi-readme)
BuildRequires:	python%{pyver}dist(flit-core)
BuildRequires:	python%{pyver}dist(poetry-core)
BuildRequires:	python%{pyver}dist(cffi)
BuildRequires:	python%{pyver}dist(maturin)
BuildRequires:	python%{pyver}dist(cython)
BuildRequires:	python%{pyver}dist(setuptools-scm)
BuildRequires:	python%{pyver}dist(setuptools-rust)
BuildRequires:	python%{pyver}dist(uv-build)
BuildRequires:	python%{pyver}dist(pkgconfig)
BuildRequires:	python%{pyver}dist(expandvars)
# xmlsec1.pc links libltdl. The system library is built that way.
BuildRequires:	libltdl-devel
BuildRequires:	clang-devel

Requires:	postgresql-server
Requires:	systemd
Requires(post):	postgresql-server openssl systemd

%description
authentik is an identity provider. It serves OAuth2, SAML, LDAP, SCIM,
and proxy authentication from one installation.

The HTTP API listens on 127.0.0.1:9000 and [::1]:9000, and metrics on
port 9300 on the same addresses. Put a reverse proxy in front of it for
public HTTPS. The first install creates the PostgreSQL role and database
and writes AUTHENTIK_SECRET_KEY and POSTGRES_PASSWORD to
/etc/authentik/authentik.env.

Enable authentik.service and authentik-worker.service to run it.
authentik-ldap, authentik-radius, and authentik-rac are outpost binaries
and stay stopped until they are configured with an authentik token.
The proxy outpost is /usr/bin/authentik proxy.

%prep
%setup -q
%patch 0 -p1
tar -xf %{SOURCE1}
tar -xf %{SOURCE2}
tar -xf %{SOURCE3}
mkdir -p web/dist
tar -xf %{SOURCE4} -C web/dist
test -f web/dist/standalone/loading/startup.html
mv go-vendor vendor
rm -f rust-toolchain.toml
%patch 1 -p1
sed -i 's/poetry\.masonry\.api/poetry.core.masonry.api/' \
	python/scim2/scim2_filter_parser-0.7.0/pyproject.toml
# Cargo walks parent manifests. Inside this tree it finds authentik's
# workspace and refuses the vendored Python extension crates. An empty
# workspace table makes each crate its own root.
python - <<'PY'
from pathlib import Path
roots = [
    Path("python/rust/pydantic_core-2.46.4/Cargo.toml"),
    Path("python/rust/bcrypt-5.0.0/src/_bcrypt/Cargo.toml"),
    Path("python/rust/cbor2-6.1.3/rust/Cargo.toml"),
    Path("python/rust/pyroscope_io-1.2.1/rust/Cargo.toml"),
    Path("python/rust/python_kadmin_rs-0.7.2/Cargo.toml"),
    Path("python/rust/rpds_py-2026.5.1/Cargo.toml"),
    Path("python/rust/watchfiles-1.2.0/Cargo.toml"),
]
for path in roots:
    text = path.read_text()
    if "[workspace]" in text:
        continue
    if not text.endswith("\n"):
        text += "\n"
    path.write_text(text + "\n[workspace]\n")
PY
cat > .cargo/config.toml <<'EOF'
[build]
rustflags = ["--cfg", "tokio_unstable"]

[source.crates-io]
replace-with = "vendored-sources"

[source.vendored-sources]
directory = "cargo-vendor"
EOF

%build
mkdir -p %{_builddir}/authentik-tmp
export TMPDIR=%{_builddir}/authentik-tmp
unset RUSTFLAGS
unset CARGO_ENCODED_RUSTFLAGS
unset STATIC_DEPS
export CARGO_NET_OFFLINE=true
export AWS_LC_FIPS_SYS_CC=clang
export CC=clang
export CXX=clang++
export LIBCLANG_PATH=%{_libdir}
export PYO3_PYTHON=%{_bindir}/python
export GIT_BUILD_HASH=%{git_build_hash}
cargo build --offline --locked --release \
	--package authentik --no-default-features --features core
export GOTOOLCHAIN=local
export GOFLAGS=-mod=vendor
export GOPROXY=off
export GOSUMDB=off
export CGO_ENABLED=0
mkdir -p out
cp -a target/release/authentik out/authentik
go build -trimpath -o out/authentik-ldap ./cmd/ldap
go build -trimpath -o out/authentik-radius ./cmd/radius
go build -trimpath -o out/authentik-rac ./cmd/rac

%install
mkdir -p %{_builddir}/authentik-tmp
export TMPDIR=%{_builddir}/authentik-tmp
unset RUSTFLAGS
unset CARGO_ENCODED_RUSTFLAGS
unset STATIC_DEPS
export CARGO_NET_OFFLINE=true
export OPENSSL_NO_VENDOR=1
export SODIUM_INSTALL=system
export PYO3_PYTHON=%{_bindir}/python
export LIBCLANG_PATH=%{_libdir}
export PIP_NO_INDEX=1
# The authentik crate is already built. Its Cargo config points crates.io at
# this tree's vendor directory, which hides the Python extension vendors.
rm -f .cargo/config.toml
# Python's CFLAGS include -Wl,-Bsymbolic. multidict compiles with -Werror,
# so clang rejects that linker flag unless this override comes last.
cat > %{_builddir}/authentik-tmp/authentik-cc <<'EOF'
#!/bin/sh
exec clang "$@" -Wno-error=unused-command-line-argument
EOF
cat > %{_builddir}/authentik-tmp/authentik-cxx <<'EOF'
#!/bin/sh
exec clang++ "$@" -Wno-error=unused-command-line-argument
EOF
chmod 0755 %{_builddir}/authentik-tmp/authentik-cc %{_builddir}/authentik-tmp/authentik-cxx
export CC=%{_builddir}/authentik-tmp/authentik-cc
export CXX=%{_builddir}/authentik-tmp/authentik-cxx
export PIP_DISABLE_PIP_VERSION_CHECK=1

install -D -m 0755 out/authentik %{buildroot}%{_bindir}/authentik
install -m 0755 out/authentik-ldap %{buildroot}%{_bindir}/authentik-ldap
install -m 0755 out/authentik-radius %{buildroot}%{_bindir}/authentik-radius
install -m 0755 out/authentik-rac %{buildroot}%{_bindir}/authentik-rac

install -d %{buildroot}%{ak_libdir}
cp -a authentik lifecycle blueprints locale schemas manage.py %{buildroot}%{ak_libdir}/
rm -rf %{buildroot}%{ak_libdir}/authentik/enterprise
python - <<PY
import shutil
from pathlib import Path
root = Path("%{buildroot}%{ak_libdir}/authentik")
for path in [p for p in root.rglob("*") if p.is_dir() and p.name == "tests"]:
    if path.exists():
        shutil.rmtree(path)
PY
mkdir -p %{buildroot}%{ak_libdir}/web
cp -a web/dist %{buildroot}%{ak_libdir}/web/dist
cp -a web/authentik %{buildroot}%{ak_libdir}/web/authentik

python -m venv --system-site-packages %{buildroot}%{ak_libdir}/.venv
# xmlsec imports lxml while compiling. Install it first so that import is the
# copy in this venv, not whatever cooker has on the system path.
%{buildroot}%{ak_libdir}/.venv/bin/pip install \
	--disable-pip-version-check \
	--no-cache-dir \
	--no-index \
	--find-links python/sdists \
	--no-build-isolation \
	--ignore-requires-python \
	--ignore-installed \
	--no-deps \
	'lxml==6.1.1' \
	'cffi==2.1.1'
oci_src=$(echo python/oci/oci-python-*)
%{buildroot}%{ak_libdir}/.venv/bin/pip install \
	--disable-pip-version-check \
	--no-cache-dir \
	--no-index \
	--find-links python/sdists \
	--no-build-isolation \
	--ignore-requires-python \
	--ignore-installed \
	python/rust/bcrypt-5.0.0 \
	python/rust/cbor2-6.1.3 \
	python/rust/cryptography-50.0.0 \
	python/rust/pydantic_core-2.46.4 \
	python/rust/pyroscope_io-1.2.1 \
	python/rust/python_kadmin_rs-0.7.2 \
	python/rust/rpds_py-2026.5.1 \
	python/rust/watchfiles-1.2.0 \
	python/scim2/scim2_filter_parser-0.7.0 \
	"$oci_src" \
	packages/ak-guardian \
	packages/django-channels-postgres \
	packages/django-dramatiq-postgres \
	packages/django-postgres-cache \
	-r python/requirements.txt

python - <<PY
from pathlib import Path
root = Path("%{buildroot}%{ak_libdir}/.venv")
needle = str(root).encode()
replacement = b"/usr/lib/authentik/.venv"
for path in root.rglob("direct_url.json"):
    path.unlink()
for path in root.rglob("*"):
    if not path.is_file() or path.is_symlink():
        continue
    data = path.read_bytes()
    if needle not in data or b"\x00" in data[:8192]:
        continue
    path.write_bytes(data.replace(needle, replacement))
cfg = root / "pyvenv.cfg"
text = cfg.read_text()
text = text.replace("include-system-site-packages = true", "include-system-site-packages = false")
cfg.write_text(text)
PY

install -d %{buildroot}%{_prefix}/lib/authentik
cat > %{buildroot}%{ak_libdir}/authentik-run <<EOF
#!/bin/bash
set -euo pipefail
if [ -f /etc/authentik/authentik.env ]; then
	set -a
	. /etc/authentik/authentik.env
	set +a
fi
export TMPDIR="\${TMPDIR:-/dev/shm}"
export PROMETHEUS_MULTIPROC_DIR="\${PROMETHEUS_MULTIPROC_DIR:-/run/authentik/prometheus}"
export GIT_BUILD_HASH="\${GIT_BUILD_HASH:-%{git_build_hash}}"
export PATH="%{ak_libdir}/.venv/bin:\${PATH}"
export PYTHONPATH="%{ak_libdir}:%{ak_libdir}/.venv/lib/python%{pyver}/site-packages\${PYTHONPATH:+:\${PYTHONPATH}}"
mkdir -p "\${PROMETHEUS_MULTIPROC_DIR}"
cd %{ak_libdir}
python -m lifecycle.wait_for_db
exec authentik "\$@"
EOF
chmod 0755 %{buildroot}%{ak_libdir}/authentik-run

install -D -m 0644 %{SOURCE10} %{buildroot}%{_unitdir}/authentik.service
install -D -m 0644 %{SOURCE11} %{buildroot}%{_unitdir}/authentik-worker.service
install -D -m 0644 %{SOURCE12} %{buildroot}%{_sysusersdir}/authentik.conf
install -D -m 0644 %{SOURCE13} %{buildroot}%{_tmpfilesdir}/authentik.conf
install -D -m 0644 %{SOURCE14} %{buildroot}%{_sysconfdir}/authentik/config.yml
install -d -m 0755 %{buildroot}%{_sysconfdir}/authentik/config.d
install -d -m 0750 %{buildroot}%{_sysconfdir}/authentik/certs
install -d -m 0755 %{buildroot}%{_sysconfdir}/authentik/templates
install -d -m 0750 %{buildroot}/var/lib/authentik/data
chmod 0644 %{buildroot}%{_sysconfdir}/authentik/config.yml

python -m compileall -q -f %{buildroot}%{ak_libdir}
find %{buildroot}%{ak_libdir} -name '*.so' -exec strip --strip-unneeded {} +
strip --strip-unneeded %{buildroot}%{_bindir}/authentik \
	%{buildroot}%{_bindir}/authentik-ldap \
	%{buildroot}%{_bindir}/authentik-radius \
	%{buildroot}%{_bindir}/authentik-rac

%check
%{buildroot}%{_bindir}/authentik --help >/dev/null
%{buildroot}%{_bindir}/authentik-ldap --help >/dev/null
%{buildroot}%{_bindir}/authentik-radius --help >/dev/null
%{buildroot}%{_bindir}/authentik-rac --help >/dev/null

%post
set -e
systemd-sysusers %{_sysusersdir}/authentik.conf >/dev/null 2>&1 || :
systemd-tmpfiles --create %{_tmpfilesdir}/authentik.conf >/dev/null 2>&1 || :
if [ "$1" -eq 1 ]; then
	systemctl is-active postgresql >/dev/null 2>&1 || systemctl start postgresql
	if ! runuser -u postgres -- psql -tAc "SELECT 1 FROM pg_database WHERE datname='authentik'" | grep -q 1; then
		pg_password=$(openssl rand -base64 30)
		secret_key=$(openssl rand -base64 48)
		if runuser -u postgres -- psql -tAc "SELECT 1 FROM pg_roles WHERE rolname='authentik'" | grep -q 1; then
			runuser -u postgres -- psql -c "ALTER USER authentik WITH PASSWORD '${pg_password}';"
		else
			runuser -u postgres -- psql -c "CREATE USER authentik WITH PASSWORD '${pg_password}';"
		fi
		runuser -u postgres -- psql -c "CREATE DATABASE authentik WITH OWNER authentik;"
		runuser -u postgres -- psql -d authentik -c "GRANT ALL ON SCHEMA public TO authentik;"
		umask 027
		printf 'AUTHENTIK_SECRET_KEY=%s\nPOSTGRES_PASSWORD=%s\n' "$secret_key" "$pg_password" > %{_sysconfdir}/authentik/authentik.env
		chown root:authentik %{_sysconfdir}/authentik/authentik.env
		chmod 0640 %{_sysconfdir}/authentik/authentik.env
	fi
fi

%files
%license LICENSE
%doc README.md
%{_bindir}/authentik
%{_bindir}/authentik-ldap
%{_bindir}/authentik-radius
%{_bindir}/authentik-rac
%{ak_libdir}
%{_unitdir}/authentik.service
%{_unitdir}/authentik-worker.service
%{_sysusersdir}/authentik.conf
%{_tmpfilesdir}/authentik.conf
%dir %attr(0755,root,root) %{_sysconfdir}/authentik
%dir %attr(0755,root,root) %{_sysconfdir}/authentik/config.d
%dir %attr(0750,root,root) %{_sysconfdir}/authentik/certs
%dir %attr(0755,root,root) %{_sysconfdir}/authentik/templates
%config(noreplace) %{_sysconfdir}/authentik/config.yml
%ghost %config(noreplace) %attr(0640,root,root) %{_sysconfdir}/authentik/authentik.env
%dir /var/lib/authentik
%dir /var/lib/authentik/data

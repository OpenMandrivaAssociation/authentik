%undefine _debugsource_packages
%global debug_package %{nil}
# Bytecompile /usr/lib/python*/site-packages, but not the application tree.
# compileall below handles /usr/lib/authentik. Leaving the extra pass on would
# also walk the web bundle.
%global _python_bytecompile_extra 0
# gi-find-deps scans every .py and .js. Nothing in this tree is a typelib.
%global __typelib_exclude_path ^(%{_docdir}/packages/|/usr/lib/authentik/)

# Offline build of authentik 2026.11.0.
# Upstream tag version/2026.11.0, commit 0973e7e14c9c021f68d9bd30abea6dceb076a70a.
# authentik/enterprise is omitted: its license forbids redistribution.
# The web UI is built on the packager (Node 26.14, pnpm 12.23.0, NODE_ENV=production)
# and shipped as a dist tarball. ABF has no network and does not need Node.
# Rust and Go crates are vendored the same way.
# Python dependencies come from cooker. The four authentik workspace packages
# (ak-guardian, django-channels-postgres, django-dramatiq-postgres,
# django-postgres-cache) are installed into the system site-packages by this
# RPM. Their upstream metadata rejects Django 6 and Python 3.15; both caps
# are removed before the wheels are built.
# BrandMiddleware imports opentelemetry.trace while Django loads middleware,
# before error_reporting is consulted. The SDK, OTLP/HTTP exporter, and
# instrumentations are imported when error_reporting.otel_endpoint is set.
# Pyroscope stays optional.
# Client-side JavaScript, including the enterprise UI bundle, is MIT.
# website/ is CC BY-SA. It is not installed.

%global git_build_hash 0973e7e14c9c021f68d9bd30abea6dceb076a70a
%global ak_libdir %{_prefix}/lib/authentik

Name:		authentik
Version:	2026.11.0
Release:	2
Summary:	Identity provider and single sign-on server
License:	MIT AND BSD-2-Clause
Group:		System/Servers
URL:		https://goauthentik.io/
Source0:	authentik-%{version}.tar.xz
Source1:	authentik-%{version}-cargo.tar.xz
Source2:	authentik-%{version}-go.tar.xz
Source3:	authentik-%{version}-web.tar.xz
Source10:	authentik.service
Source11:	authentik-worker.service
Source12:	authentik.sysusers
Source13:	authentik.tmpfiles
Source14:	authentik.config.yml
Patch0:		authentik-file-backend.patch

BuildRequires:	pkgconfig(python)
BuildRequires:	pkgconfig(systemd)
BuildRequires:	systemd-rpm-macros
BuildRequires:	clang
BuildRequires:	clang-devel
BuildRequires:	cmake
BuildRequires:	make
BuildRequires:	golang >= 1.27.3
BuildRequires:	rust
BuildRequires:	cargo
BuildRequires:	python%{pyver}dist(pip)
BuildRequires:	python%{pyver}dist(setuptools)
BuildRequires:	python%{pyver}dist(wheel)
BuildRequires:	python%{pyver}dist(hatchling)

Requires:	postgresql-server
Requires:	systemd
Requires(post):	postgresql-server openssl systemd
Requires:	python%{pyver}dist(argon2-cffi)
Requires:	python%{pyver}dist(asgiref)
Requires:	python%{pyver}dist(bcrypt)
Requires:	python%{pyver}dist(boto3)
Requires:	python%{pyver}dist(botocore)
Requires:	python%{pyver}dist(cachetools)
Requires:	python%{pyver}dist(channels)
Requires:	python%{pyver}dist(cron-converter)
Requires:	python%{pyver}dist(cryptography)
Requires:	python%{pyver}dist(dacite)
Requires:	python%{pyver}dist(deepmerge)
Requires:	python%{pyver}dist(defusedxml)
Requires:	python%{pyver}dist(django)
Requires:	python%{pyver}dist(django-countries)
Requires:	python%{pyver}dist(django-filter)
Requires:	python%{pyver}dist(django-model-utils)
Requires:	python%{pyver}dist(django-pglock)
Requires:	python%{pyver}dist(django-pgtrigger)
Requires:	python%{pyver}dist(django-postgres-extra)
Requires:	python%{pyver}dist(django-prometheus)
Requires:	python%{pyver}dist(djangoql)
Requires:	python%{pyver}dist(djangorestframework)
Requires:	python%{pyver}dist(docker)
Requires:	python%{pyver}dist(dramatiq)
Requires:	python%{pyver}dist(drf-spectacular)
Requires:	python%{pyver}dist(duo-client)
Requires:	python%{pyver}dist(fido2)
Requires:	python%{pyver}dist(geoip2)
Requires:	python%{pyver}dist(geopy)
Requires:	python%{pyver}dist(gssapi)
Requires:	python%{pyver}dist(gunicorn)
Requires:	python%{pyver}dist(h11)
Requires:	python%{pyver}dist(httptools)
Requires:	python%{pyver}dist(httpx)
Requires:	python%{pyver}dist(inflection)
Requires:	python%{pyver}dist(jsonpatch)
Requires:	python%{pyver}dist(jwcrypto)
Requires:	python%{pyver}dist(kubernetes)
Requires:	python%{pyver}dist(ldap3)
Requires:	python%{pyver}dist(lxml)
Requires:	python%{pyver}dist(msgpack)
Requires:	python%{pyver}dist(msgspec)
Requires:	python%{pyver}dist(opencontainers)
Requires:	python%{pyver}dist(opentelemetry-api)
Requires:	python%{pyver}dist(opentelemetry-exporter-otlp-proto-http)
Requires:	python%{pyver}dist(opentelemetry-instrumentation-asgi)
Requires:	python%{pyver}dist(opentelemetry-instrumentation-django)
Requires:	python%{pyver}dist(opentelemetry-instrumentation-psycopg)
Requires:	python%{pyver}dist(opentelemetry-instrumentation-requests)
Requires:	python%{pyver}dist(opentelemetry-instrumentation-structlog)
Requires:	python%{pyver}dist(opentelemetry-instrumentation-threading)
Requires:	python%{pyver}dist(opentelemetry-propagator-b3)
Requires:	python%{pyver}dist(opentelemetry-sdk)
Requires:	python%{pyver}dist(packaging)
Requires:	python%{pyver}dist(paramiko)
Requires:	python%{pyver}dist(prometheus-client)
Requires:	python%{pyver}dist(psycopg)
Requires:	python%{pyver}dist(psycopg-c)
Requires:	python%{pyver}dist(psycopg-pool)
Requires:	python%{pyver}dist(pydantic)
Requires:	python%{pyver}dist(pydantic-scim)
Requires:	python%{pyver}dist(pyjwt)
Requires:	python%{pyver}dist(pyrad)
Requires:	python%{pyver}dist(python-kadmin-rs)
Requires:	python%{pyver}dist(pyyaml)
Requires:	python%{pyver}dist(requests)
Requires:	python%{pyver}dist(requests-oauthlib)
Requires:	python%{pyver}dist(scim2-filter-parser)
Requires:	python%{pyver}dist(sentry-sdk)
Requires:	python%{pyver}dist(setproctitle)
Requires:	python%{pyver}dist(structlog)
Requires:	python%{pyver}dist(tenacity)
Requires:	python%{pyver}dist(twilio)
Requires:	python%{pyver}dist(ua-parser)
Requires:	python%{pyver}dist(urllib3)
Requires:	python%{pyver}dist(uvicorn)
Requires:	python%{pyver}dist(uvloop)
Requires:	python%{pyver}dist(watchdog)
Requires:	python%{pyver}dist(webauthn)
Requires:	python%{pyver}dist(websockets)
Requires:	python%{pyver}dist(wsproto)
Requires:	python%{pyver}dist(xmlsec)
Requires:	python%{pyver}dist(zxcvbn)

%description
authentik is an identity provider. It serves OAuth2, SAML, LDAP, SCIM,
and proxy authentication from one installation.

The HTTP API listens on 127.0.0.1:9000 and [::1]:9000, and metrics on
port 9300 on the same addresses. Put a reverse proxy in front of it for
public HTTPS. The first install creates the PostgreSQL role and database
and writes AUTHENTIK_SECRET_KEY and POSTGRES_PASSWORD to
/etc/authentik/authentik.env. After initial setup, authentik does not
start until web.base_url is an http or https URL. Set that in
/etc/authentik/config.yml, or set AUTHENTIK_WEB__BASE_URL. An embedded
outpost host that is already a URL is used when the setting is empty.

Enable authentik.service and authentik-worker.service to run it.
authentik-ldap, authentik-radius, and authentik-rac are outpost binaries
and stay stopped until they are configured with an authentik token.
The proxy outpost is /usr/bin/authentik proxy.

%prep
%setup -q
%patch 0 -p1
tar -xf %{SOURCE1}
tar -xf %{SOURCE2}
mkdir -p web/dist
tar -xf %{SOURCE3} -C web/dist
test -f web/dist/standalone/loading/startup.html
mv go-vendor vendor
rm -f rust-toolchain.toml
# Workspace packages pin Django < 6 and Python < 3.15. Cooker has both newer.
sed -i \
	-e 's/django >=4.2,<6.0/django >=4.2/' \
	-e 's/django>=5.2,<6.0/django>=5.2/' \
	-e 's/requires-python = ">=3.9,<3.15"/requires-python = ">=3.9"/' \
	packages/*/pyproject.toml
# Both license files are named LICENSE. rpm would install them to the same path.
cp -a packages/ak-guardian/LICENSE LICENSE.ak-guardian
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
# A reused CARGO_TARGET_DIR lives outside the tree. The install step reads target/.
if [ -n "${CARGO_TARGET_DIR:-}" ]; then
	ln -sfn "$CARGO_TARGET_DIR" target
fi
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
export PIP_DISABLE_PIP_VERSION_CHECK=1

install -D -m 0755 out/authentik %{buildroot}%{_bindir}/authentik
install -m 0755 out/authentik-ldap %{buildroot}%{_bindir}/authentik-ldap
install -m 0755 out/authentik-radius %{buildroot}%{_bindir}/authentik-radius
install -m 0755 out/authentik-rac %{buildroot}%{_bindir}/authentik-rac

install -d %{buildroot}%{ak_libdir}
cp -a authentik lifecycle blueprints locale schemas manage.py %{buildroot}%{ak_libdir}/
# Container entrypoint. That interpreter is not installed here.
sed -i '1s|#!/ak-root/.venv/bin/python|#!/usr/bin/python|' \
	%{buildroot}%{ak_libdir}/lifecycle/ak.py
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

pip install \
	--disable-pip-version-check \
	--no-cache-dir \
	--no-index \
	--no-build-isolation \
	--ignore-requires-python \
	--ignore-installed \
	--no-deps \
	--root %{buildroot} \
	packages/ak-guardian \
	packages/django-channels-postgres \
	packages/django-dramatiq-postgres \
	packages/django-postgres-cache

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
export PYTHONPATH="%{ak_libdir}\${PYTHONPATH:+:\${PYTHONPATH}}"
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
%license LICENSE LICENSE.ak-guardian
%doc README.md
%{_bindir}/authentik
%{_bindir}/authentik-ldap
%{_bindir}/authentik-radius
%{_bindir}/authentik-rac
%{ak_libdir}
%{python_sitelib}/guardian
%{python_sitelib}/ak_guardian-*.dist-info
%{python_sitelib}/django_channels_postgres
%{python_sitelib}/django_channels_postgres-*.dist-info
%{python_sitelib}/django_dramatiq_postgres
%{python_sitelib}/django_dramatiq_postgres-*.dist-info
%{python_sitelib}/django_postgres_cache
%{python_sitelib}/django_postgres_cache-*.dist-info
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

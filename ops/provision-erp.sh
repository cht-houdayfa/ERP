#!/usr/bin/env bash
# Create a new ERP client (database + subdomain) from grb_erp_template (generic company ERP, no restaurant/POS data).
# Usage: provision-erp.sh <slug> "<Client name>" [--ice N] [--if N] [--rc N] [--patente N] [--city C] [--street S]
#                    [--phone P] [--email E] [--tables N] [--no-menu] [--cashier LOGIN] [--base-domain D] [--color #RRGGBB]
set -euo pipefail
cd "$(dirname "$0")/.."
SLUG="${1:?slug}"; NAME="${2:?client name}"; shift 2
NOPUB=0; BASE=grbsys.com; TABLES=8; MENU=1; ICE=""; IFN=""; RC=""; PAT=""; CITY=""; STREET=""; PHONE=""; EMAIL=""; CASHIER=""
while [ $# -gt 0 ]; do case "$1" in
  --ice) ICE="$2"; shift 2;; --if) IFN="$2"; shift 2;; --rc) RC="$2"; shift 2;; --patente) PAT="$2"; shift 2;;
  --city) CITY="$2"; shift 2;; --street) STREET="$2"; shift 2;; --phone) PHONE="$2"; shift 2;; --email) EMAIL="$2"; shift 2;;
  --tables) TABLES="$2"; shift 2;; --no-menu) MENU=0; shift;; --cashier) CASHIER="$2"; shift 2;;
  --base-domain) BASE="$2"; shift 2;; --color) COLOR="$2"; shift 2;; --no-publish) NOPUB=1; shift;; *) echo "unknown option $1" >&2; exit 2;; esac; done
[[ "$SLUG" =~ ^[a-z0-9]([a-z0-9-]{0,40}[a-z0-9])?$ ]] || { echo "invalid slug (a-z, 0-9, -)" >&2; exit 2; }
DOMAIN="$SLUG.$BASE"; DB="$DOMAIN"
CADDYFILE=/home/deploy/vigilis/Caddyfile; CADDY=vigilis-caddy-1
PSQL=(docker compose exec -T db psql -U odoo -d postgres -Atq)
[ -n "$("${PSQL[@]}" -c "select 1 from pg_database where datname='$DB'")" ] && { echo "database $DB already exists" >&2; exit 1; }
[ -n "$("${PSQL[@]}" -c "select 1 from pg_database where datname='grb_erp_template'")" ] || { echo "grb_erp_template missing" >&2; exit 1; }

ADMIN_PW=$(openssl rand -base64 18 | tr -d '/+=' | cut -c1-16); CASHIER_PW=$(openssl rand -base64 12 | tr -d '/+=' | cut -c1-10)
echo "[1/4] cloning template -> $DB"
"${PSQL[@]}" -c "select pg_terminate_backend(pid) from pg_stat_activity where datname='grb_erp_template'" >/dev/null
"${PSQL[@]}" -c "CREATE DATABASE \"$DB\" TEMPLATE grb_erp_template OWNER odoo"
docker compose exec -T odoo sh -c "[ -d /var/lib/odoo/.local/share/Odoo/filestore/grb_erp_template ] && cp -a /var/lib/odoo/.local/share/Odoo/filestore/grb_erp_template /var/lib/odoo/.local/share/Odoo/filestore/$DB || true"

echo "[2/4] configuring client"
docker compose run --rm -T -e CLIENT_NAME="$NAME" -e DOMAIN="$DOMAIN" -e ICE="$ICE" -e IF_NUM="$IFN" -e RC="$RC" -e PATENTE="$PAT" \
  -e CITY="$CITY" -e STREET="$STREET" -e PHONE="$PHONE" -e EMAIL="$EMAIL" -e TABLES="$TABLES" -e STARTER_MENU="$MENU" \
  -e BRAND_COLOR="$COLOR" -e ADMIN_PW="$ADMIN_PW" -e ADMIN_LOGIN="${EMAIL:-admin}" -e CASHIER_LOGIN="$CASHIER" -e CASHIER_PW="$CASHIER_PW" \
  odoo odoo shell -d "$DB" --workers=0 < ops/erp_tenant_setup.py 2>&1 | grep -E "TENANT OK|Traceback|Error" || { echo "setup failed" >&2; exit 1; }

echo "[3/4] publishing https://$DOMAIN"
if [ "$NOPUB" = 1 ]; then echo "(skipped: --no-publish)"; elif ! grep -q "^$DOMAIN {" "$CADDYFILE"; then
  BAK="$CADDYFILE.bak-pre-$SLUG-$(date -u +%Y%m%dT%H%M%SZ)"; cp -p "$CADDYFILE" "$BAK"
  cat >> "$CADDYFILE" <<BLOCK

# GRB POS client: $NAME
$DOMAIN {
	encode gzip
	# Odoo's offline page / service worker hand out an anonymous session_id cookie that WebKit (Safari, Chrome iOS)
	# lets replace the logged-in one ("session expired"): never set a cookie on these two public paths.
	@swcookie path /odoo/offline /web/service-worker.js
	header @swcookie -Set-Cookie
	header {
		X-Content-Type-Options nosniff
		Referrer-Policy same-origin
		>Strict-Transport-Security "max-age=3600"
		-Server
	}
	request_body {
		max_size 100MB
	}
	@hidden path /web/webclient/version_info /web/database/* /web/become
	handle @hidden {
		respond 404
	}
	handle /websocket {
		reverse_proxy odoo-cafe-odoo-1:8072
	}
	handle {
		reverse_proxy odoo-cafe-odoo-1:8069
	}
}
BLOCK
  if docker exec $CADDY caddy validate --config /etc/caddy/Caddyfile >/dev/null 2>&1; then
    docker exec $CADDY caddy reload --config /etc/caddy/Caddyfile >/dev/null 2>&1
  else
    cp -p "$BAK" "$CADDYFILE"; echo "Caddy config invalid, rolled back" >&2; exit 1
  fi
fi

echo "[4/4] saving client record (no passwords stored)"
mkdir -p tenants; umask 077
{ echo "client:   $NAME"; echo "url:      https://$DOMAIN"; echo "database: $DB"
  echo "manager:  ${EMAIL:-admin}"; [ -n "$CASHIER" ] && echo "cashier:  $CASHIER"
  echo "created:  $(date -u +%FT%TZ)"; echo "passwords: not stored; reset with ops/reset-password.sh $DOMAIN <login>"; } > "tenants/$DOMAIN.txt"
echo "DONE. Record: $PWD/tenants/$DOMAIN.txt"
echo "--- PASSWORDS: shown ONCE, copy them now (not stored anywhere) ---"
echo "manager:  ${EMAIL:-admin} / $ADMIN_PW"; [ -n "$CASHIER" ] && echo "cashier:  $CASHIER / $CASHIER_PW"
echo "-------------------------------------------------------------------"
echo "DNS: make sure $DOMAIN resolves (e.g. wildcard A record *.$BASE -> server, proxied)."

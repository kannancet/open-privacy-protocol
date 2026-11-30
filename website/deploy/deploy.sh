#!/bin/sh
# Build the website and publish it to the server that serves the OPP domain.
#   website/deploy/deploy.sh root@HOST
# Copies site/ to /opt/opp/site and (re)starts the opp-site container on the shared edge network.
# It never restarts the shared edge Caddy; adding the domain to it is a one-time step (edge.caddy).
set -eu
HOST="${1:?usage: deploy.sh user@host}"
: "${OPP_CONTACT_EMAIL:?set OPP_CONTACT_EMAIL (public contact address shown on the About page)}"
HERE="$(cd "$(dirname "$0")" && pwd)"
cd "$HERE/../.."
rm -rf website/__pycache__   # hooks must run from source, never a stale cache
NO_MKDOCS_2_WARNING=1 mkdocs build --strict -f website/mkdocs.yml
ssh "$HOST" 'mkdir -p /opt/opp/site.new /opt/opp/conf'
rsync -a --delete website/site/ "$HOST:/opt/opp/site.new/"
scp -q "$HERE/Caddyfile" "$HOST:/opt/opp/conf/Caddyfile"
ssh "$HOST" 'set -e
  rm -rf /opt/opp/site.old; [ -d /opt/opp/site ] && mv /opt/opp/site /opt/opp/site.old; mv /opt/opp/site.new /opt/opp/site
  if docker ps -a --format "{{.Names}}" | grep -qx opp-site; then docker restart opp-site >/dev/null
  else docker run -d --name opp-site --restart unless-stopped --network euronium-website_web \
    -v /opt/opp/site:/srv:ro -v /opt/opp/conf/Caddyfile:/etc/caddy/Caddyfile:ro caddy:2-alpine >/dev/null; fi
  sleep 1; docker exec opp-site wget -q -O /dev/null http://127.0.0.1/ && echo "opp-site serving"'

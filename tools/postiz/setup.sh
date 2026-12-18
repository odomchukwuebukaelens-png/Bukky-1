#!/bin/bash
# Installs self-hosted Postiz with automatic HTTPS on a fresh Ubuntu 22.04/24.04 server.
# Run as root:
#   DOMAIN=yourname.duckdns.org YOUTUBE_CLIENT_ID=... YOUTUBE_CLIENT_SECRET=... bash setup.sh
set -euo pipefail
: "${DOMAIN:?set DOMAIN}"; : "${YOUTUBE_CLIENT_ID:?set YOUTUBE_CLIENT_ID}"; : "${YOUTUBE_CLIENT_SECRET:?set YOUTUBE_CLIENT_SECRET}"
HERE=$(cd "$(dirname "$0")" && pwd)
apt-get update -y && apt-get install -y git curl openssl
command -v docker >/dev/null || curl -fsSL https://get.docker.com | sh
# swap helps 2-4 GB servers (Elasticsearch + Temporal + Postiz)
if ! swapon --show | grep -q .; then fallocate -l 4G /swapfile && chmod 600 /swapfile && mkswap /swapfile && swapon /swapfile && echo '/swapfile none swap sw 0 0' >> /etc/fstab; fi
[ -d /opt/postiz ] || git clone https://github.com/gitroomhq/postiz-docker-compose /opt/postiz
cp "$HERE/docker-compose.override.yaml" "$HERE/Caddyfile" /opt/postiz/
cd /opt/postiz
[ -f .env ] && JWT=$(grep ^JWT_SECRET= .env | cut -d= -f2-) || JWT=$(openssl rand -hex 32)
cat > .env <<EOF
DOMAIN=$DOMAIN
JWT_SECRET=$JWT
YOUTUBE_CLIENT_ID=$YOUTUBE_CLIENT_ID
YOUTUBE_CLIENT_SECRET=$YOUTUBE_CLIENT_SECRET
DISABLE_REGISTRATION=${DISABLE_REGISTRATION:-false}
EOF
chmod 600 .env
# Oracle Cloud Ubuntu images block 80/443 with iptables by default
if [ -f /etc/iptables/rules.v4 ]; then for p in 80 443; do iptables -C INPUT -p tcp --dport $p -j ACCEPT 2>/dev/null || iptables -I INPUT 5 -p tcp --dport $p -j ACCEPT; done; netfilter-persistent save || true
else command -v ufw >/dev/null && { ufw allow 22/tcp; ufw allow 80/tcp; ufw allow 443/tcp; ufw --force enable; } || true
fi
docker compose pull
docker compose up -d
echo "Started. Wait 3-5 minutes, then open https://$DOMAIN and create your account."
echo "After creating it, lock sign-ups:  cd /opt/postiz && sed -i 's/^DISABLE_REGISTRATION=.*/DISABLE_REGISTRATION=true/' .env && docker compose up -d"

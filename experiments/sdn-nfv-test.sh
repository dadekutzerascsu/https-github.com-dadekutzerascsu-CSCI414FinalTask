#!/usr/bin/env bash
set -euo pipefail

COMPOSE="docker compose -f docker/docker-compose.yml"
CONTROLLER="http://172.28.10.40:8080"
NFV="http://172.28.10.30:8000"

set_policy() {
  docker compose -f docker/docker-compose.yml exec -T client \
    curl -fsS -X POST -H 'Content-Type: application/json' \
    -d "{\"mode\":\"$1\"}" "$CONTROLLER/policy"
  echo
}

echo "=== Baseline: Docker host forwarding, NFV inactive ==="
set_policy baseline
docker compose -f docker/docker-compose.yml exec client \
  curl -fsS http://172.28.10.1:8000/health
echo
docker compose -f docker/docker-compose.yml exec client \
  ping -c 5 -W 1 172.28.10.30 || true

echo "=== Enabled: controller sends traffic through NFV ==="
set_policy enabled
docker compose -f docker/docker-compose.yml exec client \
  curl -fsSi "$NFV/health"
docker compose -f docker/docker-compose.yml exec client \
  curl -fsS "$CONTROLLER/state"
echo

echo "=== Change/failure: controller installs deny policy ==="
set_policy block
docker compose -f docker/docker-compose.yml exec client \
  curl -sS -o /dev/null -w 'blocked_http_code=%{http_code}\n' \
  "$NFV/health" || true
docker compose -f docker/docker-compose.yml exec client \
  curl -fsS http://172.28.10.30:9000/nfv-state
echo

echo "=== Recovery: restore pass policy ==="
set_policy enabled
docker compose -f docker/docker-compose.yml exec client \
  curl -fsS "$NFV/health"

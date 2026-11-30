#!/usr/bin/env bash
set -euo pipefail

OUTPUT="${1:-evidence/sdn-nfv}"
mkdir -p "$OUTPUT"
COMPOSE="docker compose -f docker/docker-compose.yml"

baseline_url="http://172.28.10.1:8000/health"
enabled_url="http://172.28.10.30:8000/health"

docker compose -f docker/docker-compose.yml exec -T client \
  curl -fsS -X POST -H 'Content-Type: application/json' \
  -d '{"mode":"baseline"}' http://172.28.10.40:8080/policy \
  >"$OUTPUT/baseline-controller.json"

docker compose -f docker/docker-compose.yml exec -T client \
  ping -c 20 -W 1 172.28.10.1 \
  >"$OUTPUT/baseline-ping.txt"

docker compose -f docker/docker-compose.yml exec -T client \
  sh -c "for i in \$(seq 1 100); do curl -sS -o /dev/null -w '%{http_code} %{time_total}\n' $baseline_url; done" \
  >"$OUTPUT/baseline-requests.txt"

docker compose -f docker/docker-compose.yml exec -T client \
  ab -n 100 -c 10 "$baseline_url" \
  >"$OUTPUT/baseline-ab.txt"

docker compose -f docker/docker-compose.yml exec -T client \
  curl -fsS -X POST -H 'Content-Type: application/json' \
  -d '{"mode":"enabled"}' http://172.28.10.40:8080/policy \
  >"$OUTPUT/enabled-controller.json"

docker compose -f docker/docker-compose.yml exec -T client \
  ping -c 20 -W 1 172.28.10.30 \
  >"$OUTPUT/enabled-ping.txt"

docker compose -f docker/docker-compose.yml exec -T client \
  sh -c "for i in \$(seq 1 100); do curl -sS -o /dev/null -w '%{http_code} %{time_total}\n' $enabled_url; done" \
  >"$OUTPUT/enabled-requests.txt"

docker compose -f docker/docker-compose.yml exec -T client \
  ab -n 100 -c 10 "$enabled_url" \
  >"$OUTPUT/enabled-ab.txt"

docker compose -f docker/docker-compose.yml exec -T client \
  curl -fsS -X POST -H 'Content-Type: application/json' \
  -d '{"mode":"block"}' http://172.28.10.40:8080/policy \
  >"$OUTPUT/block-controller.json"

docker compose -f docker/docker-compose.yml exec -T client \
  curl -sS -o /dev/null -w 'http_code=%{http_code} time_total=%{time_total}\n' "$enabled_url" \
  >"$OUTPUT/block-request.txt"

docker compose -f docker/docker-compose.yml exec -T client \
  curl -fsS -X POST -H 'Content-Type: application/json' \
  -d '{"mode":"enabled"}' http://172.28.10.40:8080/policy \
  >"$OUTPUT/recovery-controller.json"

start_ns="$(date +%s%N)"
docker compose -f docker/docker-compose.yml exec -T client \
  curl -fsS "$enabled_url" >/dev/null
end_ns="$(date +%s%N)"
recovery_ms="$(( (end_ns - start_ns) / 1000000 ))"
printf 'policy_change_http_recovery_ms=%s\n' "$recovery_ms" >"$OUTPUT/recovery.txt"

docker compose -f docker/docker-compose.yml exec -T client \
  curl -fsS http://172.28.10.40:8080/state \
  >"$OUTPUT/final-controller-state.json"
docker compose -f docker/docker-compose.yml exec -T client \
  curl -fsS http://172.28.10.30:9000/nfv-state \
  >"$OUTPUT/final-nfv-state.json"
docker compose -f docker/docker-compose.yml logs sdn-controller nfv \
  >"$OUTPUT/controller-nfv.log"

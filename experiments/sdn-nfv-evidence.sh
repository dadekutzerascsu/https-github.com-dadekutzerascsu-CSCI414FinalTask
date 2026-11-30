#!/usr/bin/env bash
set -euo pipefail

OUTPUT="${1:-evidence/sdn-nfv}"
mkdir -p "$OUTPUT"

docker compose -f docker/docker-compose.yml up --build -d
for attempt in $(seq 1 30); do
  if docker compose -f docker/docker-compose.yml exec -T client \
    curl -fsS --max-time 2 http://172.28.10.40:8080/health >/dev/null 2>&1; then
    break
  fi
  sleep 1
done
bash experiments/sdn-nfv-measurements.sh "$OUTPUT"

docker compose -f docker/docker-compose.yml exec -T nfv sh -c \
  "tcpdump -i any -nn -c 8 -w /tmp/sdn-nfv.pcap 'tcp port 8000' >/tmp/tcpdump.log 2>&1 & \
   sleep 1; wget -qO- http://127.0.0.1:8000/health >/dev/null; sleep 2"
NFV_CONTAINER="$(docker compose -f docker/docker-compose.yml ps -q nfv)"
docker cp "$NFV_CONTAINER:/tmp/sdn-nfv.pcap" "$OUTPUT/sdn-nfv.pcap"
docker cp "$NFV_CONTAINER:/tmp/tcpdump.log" "$OUTPUT/tcpdump.log"

docker compose -f docker/docker-compose.yml ps >"$OUTPUT/compose-ps.txt"
docker compose -f docker/docker-compose.yml exec -T client \
  ip route >"$OUTPUT/client-route.txt"
docker compose -f docker/docker-compose.yml exec -T client \
  ip neigh >"$OUTPUT/client-neighbors.txt"

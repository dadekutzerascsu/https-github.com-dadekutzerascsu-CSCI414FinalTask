# Module G: SDN and NFV Integration

## Architecture

```text
Client 172.28.10.10
  |
  | SDN policy: enabled
  v
NFV 172.28.10.30:8000 (client side)
  |
  | HTTP reverse proxy
  v
API 172.28.20.10:8000 -> MongoDB 172.28.30.20:27017

SDN controller 172.28.10.40:8080
  | control channel
  v
NFV control endpoint 172.28.10.30:9000
```

The controller is the control plane. The NFV container is the forwarding
data-plane function for enabled traffic. Docker host forwarding is the baseline
forwarding device. The control channel is HTTP between
`sdn-controller:8080` and `nfv:9000`.

This lab implementation uses an HTTP reverse-proxy firewall as the virtualized
network function. It is a containerized NFV that logs, counts, permits, or
blocks application traffic. It is not a substitute for OVS/OpenFlow and should
be described honestly as an equivalent Linux/controller-based SDN policy
implementation rather than as a native OpenFlow deployment.

## Files

- `docker/docker-compose.yml`: controller, NFV, and existing platform services
- `network/sdn_controller.py`: controller state and policy API
- `network/nfv_proxy.py`: virtualized HTTP firewall/reverse proxy
- `docker/sdn-controller.Dockerfile`: controller container
- `docker/nfv-proxy.Dockerfile`: NFV container
- `experiments/sdn-nfv-test.sh`: baseline, enabled, deny, and recovery procedure

## Start and verify

```sh
docker compose -f docker/docker-compose.yml up --build -d
bash experiments/sdn-nfv-test.sh
```

Capture controller state, NFV state, and flow-style rules:

```sh
docker compose -f docker/docker-compose.yml exec client \
  curl -fsS http://172.28.10.40:8080/state
docker compose -f docker/docker-compose.yml exec client \
  curl -fsS http://172.28.10.30:9000/nfv-state
docker compose -f docker/docker-compose.yml logs sdn-controller nfv
```

Policy changes:

```sh
# Baseline: do not send application traffic through the NFV
docker compose -f docker/docker-compose.yml exec client curl -fsS \
  -X POST -H 'Content-Type: application/json' \
  -d '{"mode":"baseline"}' http://172.28.10.40:8080/policy

# Enabled: route client application traffic through the NFV
docker compose -f docker/docker-compose.yml exec client curl -fsS \
  -X POST -H 'Content-Type: application/json' \
  -d '{"mode":"enabled"}' http://172.28.10.40:8080/policy

# Block: deny traffic at the NFV
docker compose -f docker/docker-compose.yml exec client curl -fsS \
  -X POST -H 'Content-Type: application/json' \
  -d '{"mode":"block"}' http://172.28.10.40:8080/policy
```

The enabled health request and block response should be:

```sh
docker compose -f docker/docker-compose.yml exec client \
  curl -i http://172.28.10.30:8000/health
# Enabled: HTTP 200 with X-NFV-Processed: true
# Block: HTTP 403 {"status":"blocked","nfv":"policy-deny"}
```

## Packet evidence

Capture enabled traffic from the NFV container:

```sh
docker compose -f docker/docker-compose.yml exec nfv \
  tcpdump -i any -nn -s 0 'tcp port 8000' -w /tmp/sdn-nfv.pcap
```

The image is Python-based and does not include tcpdump. For packet capture,
attach `tcpdump` to an additional privileged analysis container or capture on
the Docker host with `sudo tcpdump -i docker0 -nn 'tcp port 8000'`.

## Measurements

Run 100 comparable health requests and collect response totals:

```sh
docker compose -f docker/docker-compose.yml exec client sh -c '
  for i in $(seq 1 100); do
    curl -sS -o /dev/null -w "%{time_total}\n" http://172.28.10.1:8000/health
  done
' > evidence-baseline.csv

docker compose -f docker/docker-compose.yml exec client sh -c '
  for i in $(seq 1 100); do
    curl -sS -o /dev/null -w "%{time_total}\n" http://172.28.10.30:8000/health
  done
' > evidence-enabled.csv
```

Repeat ping and packet-loss checks against the baseline gateway and NFV address:

```sh
docker compose -f docker/docker-compose.yml exec client ping -c 20 -W 1 172.28.10.1
docker compose -f docker/docker-compose.yml exec client ping -c 20 -W 1 172.28.10.30
```

Save the controller/NFV JSON, logs, response-time CSV files, ping output, and
health screenshots. Do not claim improvement unless the repeated measurements
support it.

## Complete evidence automation

Run the capture and measurement scripts from the repository root:

```sh
bash experiments/sdn-nfv-evidence.sh evidence/sdn-nfv
```

This creates raw baseline, enabled, block, recovery, controller, NFV,
Docker, routing, and packet-capture evidence under `evidence/sdn-nfv/`.
For repeated runs, keep an evidence directory per run and record Docker,
Python, and host versions.

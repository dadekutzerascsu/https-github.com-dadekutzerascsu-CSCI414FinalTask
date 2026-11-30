# SDN + NFV Demonstration Script

**Target length:** 5–7 minutes  
**Before recording:** Start from the repository root with Docker Engine and
Docker Compose V2 available. Replace the speaker labels with team members'
names and make sure each person explains their actual contribution.

## Preparation

Start the application and wait until the services are healthy:

```sh
docker compose -f docker/docker-compose.yml up --build -d
docker compose -f docker/docker-compose.yml ps
```

Confirm that the API, NFV, and SDN controller show as healthy. Keep a terminal
ready for the commands below. The full automated demonstration is also
available with `bash experiments/sdn-nfv-test.sh`.

## Mock presentation

### 1. Introduction and architecture — Speaker 1 (about 1 minute)

**Say:**

> Hello, we are [team names]. This project extends our existing distributed
> DNS monitoring application; it does not replace it. We added a controller
> and a containerized network function to demonstrate policy-controlled
> application traffic.
>
> The existing application is a FastAPI service backed by MongoDB. In the
> baseline path, the client reaches the API through the Docker bridge gateway.
> In the enabled path shown here, the client sends the request to our NFV
> reverse proxy, which forwards it to the API. The controller manages the
> policy by communicating with the NFV's control endpoint.
>
> The controller is our control-plane component. The containers and their
> network links carry data-plane traffic. To be precise about the
> implementation, this is a controller-managed Linux/container forwarding
> demonstration; it does not install OpenFlow rules on an OVS switch.

**Show:** Open `network/topology.drawio` or the architecture diagram in
`docs/module-g.md`. Point out the client, controller, NFV, API, and MongoDB.

### 2. Baseline application — Speaker 1 (about 45 seconds)

**Say:**

> First we establish that the existing application works without sending this
> request through the NFV. The baseline policy is selected, and the client
> requests the API through the Docker gateway.

**Run:**

```sh
docker compose -f docker/docker-compose.yml exec client \
  curl -fsS -X POST -H 'Content-Type: application/json' \
  -d '{"mode":"baseline"}' http://172.28.10.40:8080/policy
docker compose -f docker/docker-compose.yml exec client \
  curl -i http://172.28.10.1:8000/health
```

**Say:**

> The health endpoint responds successfully. This gives us the direct-path
> baseline to compare with the NFV-enabled request.

### 3. Controller and NFV state — Speaker 2 (about 1 minute)

**Say:**

> The controller exposes its current policy state. When we change the policy,
> it updates the NFV through the control channel. The NFV is an HTTP
> reverse-proxy firewall: in pass mode it forwards requests and records
> counters; in block mode it denies the request.

**Run:**

```sh
docker compose -f docker/docker-compose.yml exec client \
  curl -fsS http://172.28.10.40:8080/state
docker compose -f docker/docker-compose.yml exec client \
  curl -fsS http://172.28.10.30:9000/nfv-state
```

**Point out:** The current controller mode, the NFV mode, and the NFV request
counters. Field names or counters may differ as requests are made.

### 4. Enable and demonstrate NFV forwarding — Speaker 2 (about 1 minute)

**Say:**

> We now set the controller policy to enabled and make the health request to
> the NFV's data endpoint. In this lab, the client explicitly selects the NFV
> address; this is not an automatic transparent redirect.

**Run:**

```sh
docker compose -f docker/docker-compose.yml exec client \
  curl -fsS -X POST -H 'Content-Type: application/json' \
  -d '{"mode":"enabled"}' http://172.28.10.40:8080/policy
docker compose -f docker/docker-compose.yml exec client \
  curl -i http://172.28.10.30:8000/health
docker compose -f docker/docker-compose.yml exec client \
  curl -fsS http://172.28.10.40:8080/state
```

**Say:**

> The request succeeds through the NFV, and the response includes
> `X-NFV-Processed: true`, showing that the proxy processed it. The controller
> state also reflects the enabled policy.

### 5. Policy change: block and recover — Speaker 3 (about 1 minute)

**Say:**

> Next we demonstrate a policy change. The controller tells the NFV to block
> traffic. We expect the health request to receive HTTP 403 rather than a
> successful response.

**Run:**

```sh
docker compose -f docker/docker-compose.yml exec client \
  curl -fsS -X POST -H 'Content-Type: application/json' \
  -d '{"mode":"block"}' http://172.28.10.40:8080/policy
docker compose -f docker/docker-compose.yml exec client \
  curl -i http://172.28.10.30:8000/health
docker compose -f docker/docker-compose.yml exec client \
  curl -fsS http://172.28.10.30:9000/nfv-state
```

**Say:**

> The 403 response confirms the deny policy is active at the NFV, and its state
> shows the blocked request was counted. We now restore the enabled policy and
> verify that service recovers.

**Run:**

```sh
docker compose -f docker/docker-compose.yml exec client \
  curl -fsS -X POST -H 'Content-Type: application/json' \
  -d '{"mode":"enabled"}' http://172.28.10.40:8080/policy
docker compose -f docker/docker-compose.yml exec client \
  curl -i http://172.28.10.30:8000/health
```

**Say:**

> The request succeeds again after the policy change. This demonstrates both
> traffic denial and recovery without stopping the existing application.

### 6. Measurements and conclusion — Speaker 3 (about 1 minute)

**Say:**

> We compared baseline and NFV-enabled measurements using the same client and
> request type. The evidence includes ping results, repeated HTTP response-time
> samples, load-test summaries, controller and NFV state, and logs. These
> measurements describe our recorded test environment; they are not a
> guarantee of performance on other machines.
>
> In the recorded sample in our report, baseline throughput was about 1014
> requests per second, compared with about 543 requests per second with the
> NFV enabled. This illustrates the processing overhead in this run, not a
> performance improvement. Our measured functional result is that the NFV
> processed enabled requests, denied blocked requests with HTTP 403, and
> returned to service after the policy was restored.
>
> The report, setup instructions, source code, and evidence files provide the
> details needed to reproduce the experiment. Thank you.

**Show:** `evidence/sdn-nfv/measurements-summary.md` and the relevant saved
logs or evidence files. If the results in the current evidence directory differ
from the example figures above, read the current measured results instead.

## Optional evidence commands

Use these after the live policy demo if time allows:

```sh
docker compose -f docker/docker-compose.yml logs --tail=30 sdn-controller nfv
ls -1 evidence/sdn-nfv
```

To regenerate the experiment evidence from the repository root:

```sh
bash experiments/sdn-nfv-evidence.sh evidence/sdn-nfv
```

This command changes policy modes and leaves the policy enabled at completion.
Use it before recording or during a prepared demo, not while another test is
using the stack.

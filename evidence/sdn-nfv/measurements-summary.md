# SDN/NFV Captured Measurements

| Experiment | RTT average | Packet loss | ApacheBench throughput | Mean request time | Failed requests | Result |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| Baseline | 0.060 ms | 0% | 1014.27 req/s | 9.859 ms per request; 9 ms total mean | 0 / 100 | Healthy |
| Enabled NFV | 0.074 ms | 0% | 543.04 req/s | 18.415 ms per request; 10 ms total mean | 0 / 100 | Healthy with `X-NFV-Processed: true` |
| Block | Not separately measured | Not separately measured | Not applicable | 403 response captured | N/A | HTTP 403 |
| Recovery | 228 ms policy HTTP check | 0% | Not applicable | 228 ms measured one-shot request | N/A | Restored HTTP 200 |

## Evidence-based interpretation

- The ping RTT average increased from 0.060 ms to 0.074 ms in this single
  Docker-host run.
- Packet loss remained 0% for both ping runs.
- ApacheBench throughput decreased from 1014.27 to 543.04 requests/second.
- ApacheBench reported the enabled route's mean request time as 18.415 ms
  per request versus 9.859 ms in baseline mode.
- The NFV block policy returned HTTP 403, while recovery restored HTTP 200.
- These are one-run local Docker measurements. Repeat several runs before
  claiming statistically significant regression or improvement.

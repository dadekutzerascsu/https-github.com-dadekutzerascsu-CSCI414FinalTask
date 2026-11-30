# CSCI 414/514 — Final Task Checklist

**SDN + NFV Final Exam Project Extension**

## 1. Project Scope and Learning Outcomes
☑  Reuse and preserve the existing Final Exam application, datasets, network topology, distributed services, security, and observability components.
☑  Write a short architecture description identifying every component that will be extended.
☑  Keep SDN and NFV additions as part of the working project; do not replace the project with an unrelated system.
☑  Be able to distinguish the control plane, data plane, SDN, and NFV.
☑  Demonstrate automated or policy-based traffic control.
☑  Document reproducible setup and results.

## 2. Existing Platform Baseline
☑  Inventory and verify the existing application, services, hosts, topology, datasets, security controls, and monitoring.
☑  Capture the original architecture diagram.
☐  Record baseline configuration and software versions.
☑  Measure baseline behavior before adding SDN/NFV.
☑  Save baseline evidence: logs, screenshots, packet captures, tables, or command output.

## 3. Implement SDN
☑  Choose a suitable Linux-based implementation: Open vSwitch (OVS), Ryu, POX, Floodlight, OpenDaylight, ONOS, or an equivalent approved approach.
☑  Identify the controller, forwarding devices, hosts, links, and control channel.
☑  Install and configure the controller and forwarding devices.
☑  Demonstrate programmable forwarding through flow rules, path changes, traffic selection, or access policies.
☑  Show the flow table or controller state before and after a policy change.
☑  Verify that forwarding behavior is controlled by the SDN system, not merely installed packages.
☑  Test policy change, blocked traffic, or traffic rerouting.

## 4. Implement NFV
☑  Choose at least one operational virtualized network function.
☐  Suitable function options: virtual firewall/router, load balancer, VPN gateway, IDS/IPS, or another approved network function.
☐  Suitable implementations may use VyOS, OPNsense, nftables, HAProxy, FRRouting, Suricata, or OpenStack when appropriate.
☑  Run the network function in a VM or container.
☑  Configure and verify the function as part of the production traffic path.
☑  Capture logs, configuration, and evidence that the function processes traffic.

## 5. Integrate SDN and NFV
☑  Map the end-to-end path: application client → SDN-controlled switch → virtual network function → application server.
☑  Identify the SDN controller, forwarding devices, NFV function, and traffic direction in the architecture diagram.
☑  Use an SDN policy to steer selected traffic through the virtual network function.
☑  Verify that normal, blocked, rerouted, or transformed traffic produces the expected result.
☑  Confirm that the existing application still works after integration.
☑  Test an automation, recovery, or failure scenario when feasible.

## 6. Required Three Experiments
☑  Experiment 1 — Baseline: measure the original platform before SDN/NFV integration.
☑  Experiment 2 — Enabled: enable SDN and NFV and repeat comparable measurements under controlled conditions.
☑  Experiment 3 — Change/Failure: demonstrate a policy change, blocked traffic, component failure, or recovery.

## 7. Measurements and Evidence
☑  Measure round-trip time (RTT).
☑  Measure packet loss.
☑  Measure throughput/goodput.
☑  Measure application response time.
☑  Measure forwarding behavior and traffic-path changes.
☑  Measure recovery time for a failure or policy-change scenario.
☑  Use ping and/or iperf3 for network measurements.
☑  Use tcpdump or Wireshark for packet evidence.
☑  Save controller logs and flow-table output.
☑  Save application logs and NFV logs/configuration.
☑  Repeat measurements under comparable controlled conditions.
☑  Present before/after results in tables or charts.
☑  Analyze tradeoffs; do not claim improvement unless the measurements support it.

## 8. Required D2L Deliverables
☑  Submit a technical report in PDF format.
☑  Include an updated architecture diagram.
☑  Submit source code and configuration.
☑  Include setup instructions and prerequisites.
☑  Include reproduction instructions sufficient for a fresh, compatible environment.
☑  Include experimental evidence: logs, screenshots, packet captures, tables, and/or charts.
☐  Submit a short demonstration video.
☐  Ensure every team member explains their own contribution in the report and/or presentation.

## 9. Final Report Checklist
☐  Explain the original platform and final architecture.
☐  Explain how SDN separates the control and data planes.
☐  Explain the controller, forwarding devices, and installed policy/flow rules.
☐  Explain which network function was virtualized and how it processes traffic.
☐  Show and explain the integrated end-to-end traffic path.
☐  Document exact tools, versions, commands, and configuration locations.
☐  Document limitations and failure modes.
☐  Compare baseline, enabled, and change/failure results.
☐  State conclusions based only on measured evidence.

## 10. Grading Rubric — 100 Points

## 11. Four-Week Development Plan
☐  Week 1: review architecture; select, install, and test SDN/NFV tools.
☐  Week 2: integrate programmable forwarding and virtual network functions.
☐  Week 3: complete integration; run experiments; troubleshoot failures.
☐  Week 4: analyze results; finish the report, evidence, and demonstration.

## 12. Final Submission Review
☐  The existing application and platform remain operational.
☐  SDN rules demonstrably control or change traffic.
☐  The NFV function demonstrably processes traffic.
☐  Baseline and integrated results are directly comparable.
☐  The change/failure experiment is demonstrable.
☐  Evidence supports every performance or security claim.
☐  The report, architecture diagram, source code, configuration, and reproduction instructions are complete.
☐  The short demo is complete and every team member is represented.
☐  Submission is complete before 11:59 PM CST.

## Avoid These Pitfalls
☐  Do not submit package-installation screenshots as a substitute for a working demonstration.
☐  Do not replace the Final Exam project with an unrelated project.
☐  Do not omit baseline or before/after measurements.
☐  Do not claim latency, throughput, security, or recovery improvements without measured evidence.

| Scope | Same 3-student team; extend the existing Final Exam project |
| --- | --- |
| Schedule | Due in 4 weeks at 11:59 PM CST |
| Total | 100 points |
| Sources | 28.pdf and 28.docx |

| Requirement | Points | Complete |
| --- | --- | --- |
| Original project reuse and integration | 10 | ☑ |
| Working SDN and programmable control | 20 | ☑ |
| Working NFV | 20 | ☑ |
| SDN + NFV integration and traffic demonstration | 15 | ☑ |
| Performance experiments and analysis | 20 | Partial |
| Documentation and architecture diagram | 10 | ☑ |
| Demonstration and reproducibility | 5 | Partial |

# Secure Agent Sandbox

Reference implementation for running **automated coding agents** on **Kubernetes** with controlled network egress, **HashiCorp Vault–compatible** secret injection patterns, and **Python-based PII redaction** for agent input and output.

[![Kubernetes](https://img.shields.io/badge/Kubernetes-326CE5?style=flat-square&logo=kubernetes&logoColor=white)](https://kubernetes.io/)
[![Kustomize](https://img.shields.io/badge/Kustomize-5C46CE?style=flat-square&logo=kubernetes&logoColor=white)](https://kustomize.io/)
[![Python](https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![HashiCorp Vault](https://img.shields.io/badge/HashiCorp_Vault-FFEC6E?style=flat-square&logo=hashicorp&logoColor=black)](https://www.hashicorp.com/products/vault)
[![GitHub Actions](https://img.shields.io/badge/GitHub_Actions-2088FF?style=flat-square&logo=github-actions&logoColor=white)](https://github.com/features/actions)

## Overview

This repository provides:

- **Kubernetes manifests** (Kustomize **base** plus **local** and **CI** overlays) for a restricted namespace, service account, sample batch **Jobs**, and **NetworkPolicies** (default-deny ingress, curated egress).
- **Documentation and examples** for integrating **Vault Agent Injector**–style annotations on workloads.
- A small **Python package** (`agent_io_scrubber`) and a **stdin/stdout filter script** for redacting emails, phone numbers, government identifiers, payment-card–shaped numbers, bearer tokens, AWS access key patterns, and private IPv4 addresses where configured.

The overlays keep **environment-specific** policy (for example, additional HTTPS egress for development) separate from the shared **base**, so **local validation** and **continuous integration** stay aligned.

## Architecture

```mermaid
flowchart TB
  subgraph Cluster ["Kubernetes cluster"]
    subgraph NS ["Pod Security restricted namespace"]
      Job["Batch Job"]
    end
    NP["NetworkPolicy"]
    Job --> NP
  end
  Vault["HashiCorp Vault"] -->|Secret injection| Job
  Scrub["PII scrubber"] -.->|Sanitized I/O| Job
  CI["CI pipeline"] -->|Build and test| Cluster
```

## Components

| Area | Description |
|------|-------------|
| **Kubernetes base** | Namespace with **Pod Security** restricted profile, **ServiceAccount**, sample **Job**, default-deny **ingress** policy, **egress** allowing cluster DNS and in-cluster Vault (TCP 8200). Adjust DNS selectors if your platform uses different labels. |
| **Local overlay** | Additional **egress** policy for **HTTPS** (TCP 443) with **cloud metadata link-local** address excluded. Suitable for development clusters when external APIs are required. |
| **CI overlay** | Renders the same **base** manifests used in production-oriented flows for **pipeline validation** (no extra dev-only egress). |
| **Python scrubber** | Library and optional **CLI filter** for sensitive-pattern redaction before logs or telemetry leave a controlled environment. |
| **Vault example** | Supplemental **Job** manifest illustrating **Vault Agent Injector** annotations and role binding expectations. |

**Note:** Many **kind** clusters use a CNI that does **not** fully enforce **NetworkPolicy**. Validate egress controls on a cluster whose CNI enforces policies (for example, **Calico** or **Cilium**) before relying on them for production isolation.

## Quick start

```bash
make test
make validate
```

Install the scrubber for local use:

```bash
python3 -m pip install -e ".[dev]"
```

Apply manifests (example: development overlay):

```bash
kubectl apply -k k8s/overlays/local
```

## Verification example

The following figure was produced by rendering **live** `kubectl` output from a **kind** cluster after applying the development overlay and completing two sample **Jobs** (template workload plus an additional validation **Job**). To regenerate the asset (requires **kubectl**, **kind**, and completed **Jobs** in namespace `secure-agent-system`):

```bash
python3 -m pip install -e ".[dev]"
python3 scripts/generate_readme_terminal_png.py
```

![Completed sample Jobs and pod logs in a kind cluster](./docs/images/kind-live-test.png)

## Programmatic scrubbing

```python
from agent_io_scrubber import scrub_text

clean, stats = scrub_text(raw)
```

## License

Licensed under the **Apache License, Version 2.0**. See [LICENSE](./LICENSE).

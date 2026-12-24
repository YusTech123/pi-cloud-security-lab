
# Raspberry Pi DevSecOps Security Lab

[![Container Security CI](https://github.com/YusTech123/pi-cloud-security-lab/actions/workflows/container-ci.yml/badge.svg)](https://github.com/YusTech123/pi-cloud-security-lab/actions/workflows/container-ci.yml)

![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![Kubernetes](https://img.shields.io/badge/Kubernetes-326CE5?logo=kubernetes&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-2496ED?logo=docker&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-4169E1?logo=postgresql&logoColor=white)
![GitHub Actions](https://img.shields.io/badge/GitHub_Actions-2088FF?logo=githubactions&logoColor=white)
![Raspberry Pi](https://img.shields.io/badge/Raspberry_Pi-A22846?logo=raspberrypi&logoColor=white)
![Trivy](https://img.shields.io/badge/Trivy-Security_Scanning-blue)

## Securing a Cloud-Native Application: From Code to Runtime

A hands-on DevSecOps and cloud-native security project built using a Raspberry Pi 5, Kubernetes (K3s), Python Flask, PostgreSQL and GitHub Actions.

The objective is to demonstrate how a cloud-native application can be designed, deployed, secured and assessed throughout its software development lifecycle.

Rather than simply deploying security tools, this project focuses on understanding realistic attack paths, implementing appropriate security controls, validating their effectiveness and reducing the potential blast radius of a compromise.

**Project status:** In progress — Application integration, containerisation, CI/CD security scanning and container registry publishing completed.

---

## Table of Contents

- [Project Objectives](#project-objectives)
- [Architecture](#architecture)
- [Technology Stack](#technology-stack)
- [Repository Structure](#repository-structure)
- [Implementation Progress](#implementation-progress)
- [CI/CD and Software Supply Chain](#cicd-and-software-supply-chain)
- [Security Controls and Evidence](#security-controls-and-evidence)
- [Vulnerability Detection and Remediation](#vulnerability-detection-and-remediation)
- [Identity and Blast Radius](#identity-and-blast-radius)
- [The 4Cs of Cloud-Native Security](#the-4cs-of-cloud-native-security)
- [Security Assurance](#security-assurance)
- [Residual Risks and Limitations](#residual-risks-and-limitations)
- [Local Development and Verification](#local-development-and-verification)
- [Project Roadmap](#project-roadmap)

---

## Project Objectives

- Design a cloud-native application architecture.
- Develop and containerise a Python REST API.
- Deploy application infrastructure using Kubernetes.
- Implement security controls across the software development lifecycle.
- Identify realistic attack paths and assess their potential impact.
- Apply least-privilege principles to application and infrastructure identities.
- Automate container security checks within CI/CD.
- Demonstrate security control effectiveness through practical testing.
- Assess residual risks and prioritise remediation.
- Document findings using recognised security frameworks.

---

## Architecture

The application consists of a Python Flask REST API backed by a PostgreSQL database.

GitHub provides source control, GitHub Actions handles container builds and security scanning, and GitHub Container Registry (GHCR) stores verified container images.

The Raspberry Pi acts as the local Kubernetes environment, providing a practical and cost-effective platform for implementing and testing cloud-native security controls.

### Target Architecture

```mermaid
flowchart TD
    A[Developer] --> B[GitHub Repository]

    subgraph CI["GitHub Actions - CI/CD"]
        C[ARM64 Container Build]
        D[Non-root Verification]
        E[Application Health Check]
        F[Trivy Vulnerability Scan]
        G{Security Gate}
        C --> D --> E --> F --> G
    end

    B --> C
    G -->|Passed| H[GitHub Container Registry]
    G -->|Failed| I[Remediation Required]

    subgraph PI["Raspberry Pi 5 - K3s Kubernetes"]
        subgraph NS["devsecops-lab Namespace"]
            J[Flask API Deployment]
            K[Internal Kubernetes Service]
            L[PostgreSQL StatefulSet]
            M[Persistent Volume]
            N[Application Database Secret]
            O[PostgreSQL Admin Secret]

            K --> J
            J -->|Restricted DB Identity| L
            L --> M
            N --> J
            O --> L
        end
    end

    H -. Deployment pending .-> J
    P[API Client] -. Planned access .-> K

    Q[Pod Security Admission] -.-> J
    Q -.-> L
    R[NetworkPolicies - Planned] -.-> J
    R -.-> L
```

### Current Architecture

- PostgreSQL is running inside the K3s cluster.
- Flask has been developed and tested on the Raspberry Pi host.
- Flask communicates with PostgreSQL through temporary Kubernetes port-forwarding during development.
- The Flask container image has been successfully built, tested and published to GHCR.
- Deployment of the Flask container into Kubernetes is the next milestone.

The API is not intentionally exposed to the public internet.

---

## Technology Stack

| Component | Technology |
|---|---|
| Hardware | Raspberry Pi 5 - 16 GB RAM |
| Operating System | Raspberry Pi OS - Debian 12 Bookworm |
| Kernel Architecture | ARM64 (aarch64) |
| Host Userspace | ARM 32-bit (armhf) |
| Container Orchestration | Kubernetes (K3s) |
| Kubernetes Version | v1.37.1+k3s1 |
| Container Runtime | containerd |
| Backend | Python Flask |
| Application Server | Gunicorn |
| Database | PostgreSQL 16 |
| Database Driver | Psycopg 3 |
| Containerisation | Docker |
| Container Architecture | Linux ARM64 |
| Persistent Storage | K3s Local Path Provisioner |
| Version Control | Git and GitHub |
| CI/CD | GitHub Actions |
| Container Registry | GitHub Container Registry (GHCR) |
| Vulnerability Scanning | Trivy |
| Security Policies | Kubernetes Pod Security Admission |
| Network Isolation | Kubernetes NetworkPolicies - planned |
| Runtime Detection | Planned |

---

## Repository Structure

```text
pi-cloud-security-lab/
├── .github/
│   └── workflows/
│       └── container-ci.yml
├── app/
│   └── main.py
├── db/
│   └── init.sql
├── k8s/
│   └── postgres.yaml
├── .dockerignore
├── .gitignore
├── Dockerfile
├── requirements.txt
└── README.md
```

Additional Kubernetes manifests, architecture documentation, threat models and security evidence will be added as the project progresses.

---

## Implementation Progress

### Phase 1 — Infrastructure Preparation

**Status: Completed**

- Configured the Raspberry Pi 5 development environment.
- Verified hardware, memory, storage and processor architecture.
- Enabled Linux memory cgroups.
- Installed K3s Kubernetes.
- Verified Kubernetes node readiness.
- Confirmed Kubernetes system workloads were operational.

#### Challenges Encountered

The Raspberry Pi initially had its memory cgroup controller disabled. This was resolved by updating the kernel boot parameters and rebooting the device.

The initial K3s installation also failed because the installer could not reach its release discovery endpoint.

The installation was completed by specifying a K3s release directly.

---

### Phase 2 — Kubernetes Security

**Status: Completed**

Created a dedicated application namespace:

`devsecops-lab`

Configured Kubernetes Pod Security Admission:

- Baseline policy enforcement.
- Restricted policy warnings.
- Restricted policy auditing.

#### Security Validation

Attempted to create a privileged container using Kubernetes server-side dry-run validation.

**Expected result:** Kubernetes rejects the privileged workload.

**Actual result:**

```text
Error from server (Forbidden):
violates PodSecurity "baseline:latest": privileged
```

**Conclusion:** The configured Baseline policy successfully rejected the tested privileged workload.

No privileged Pod was created during the test.

---

### Phase 3 — Flask REST API Development

**Status: Completed**

Developed a Python Flask customer management REST API.

The application initially used temporary in-memory customer records before being integrated with PostgreSQL.

#### API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | / | Application information |
| GET | /health | Application health check |
| GET | /customers | Retrieve all customers |
| GET | /customers/{id} | Retrieve an individual customer |

#### API Testing

| Endpoint | Expected Result | Actual Result |
|---|---|---|
| /health | HTTP 200 | Passed |
| /customers | HTTP 200 | Passed |
| /customers/1 | HTTP 200 | Passed |
| /customers/999 | HTTP 404 | Passed |

Only fictional customer records are used throughout this project.

---

### Phase 4 — PostgreSQL on Kubernetes

**Status: Completed**

Deployed PostgreSQL 16 using a Kubernetes StatefulSet.

Implemented:

- Internal headless Kubernetes Service.
- PersistentVolumeClaim requesting 2 GiB storage.
- Kubernetes Secret for database administrator credentials.
- Non-root container execution configuration.
- RuntimeDefault seccomp profile.
- Disabled privilege escalation.
- Dropped Linux capabilities.
- CPU and memory resource limits.
- Database readiness probe.

#### Verification Results

- PostgreSQL Pod running and ready.
- PersistentVolumeClaim successfully bound.
- Database accepting connections.
- Database connectivity verified using SQL queries.
- Customer database schema created.
- Fictional customer records inserted and verified.
- Duplicate record prevention verified.

The database uses persistent local storage rather than the container's ephemeral filesystem.

---

### Phase 5 — Database Identity and Application Integration

**Status: Completed**

Integrated the Flask REST API with PostgreSQL using Psycopg 3.

Implemented:

- Dedicated PostgreSQL application identity.
- Least-privilege database permissions.
- Environment-based database credentials.
- Parameterised SQL queries.
- Generic HTTP 503 responses for database errors.
- Persistent customer records.

The Flask application uses the `customer_api` database role rather than the PostgreSQL administrator account.

#### Database Permissions

| Permission | Application Account |
|---|---|
| Connect to customerdb | Granted |
| SELECT customer records | Granted |
| INSERT customer records | Granted |
| UPDATE customer records | Not granted |
| DELETE customer records | Not granted |
| Superuser privileges | Disabled |
| Create database | Disabled |
| Create roles | Disabled |

#### Security Validation

| Test | Result |
|---|---|
| SELECT customer records | Allowed |
| DELETE customer records | Denied |
| Independent database login | Successful |
| Python-to-PostgreSQL connection | Successful |
| Flask database-backed customer retrieval | Successful |
| Invalid customer ID handling | HTTP 404 |

The SELECT and DELETE tests were performed using PostgreSQL's `SET ROLE` functionality to verify authorisation.

A subsequent TCP connection using the application identity also succeeded. Password enforcement from a separate application Pod will be tested after Kubernetes deployment.

#### Technical Challenge

The initial installation of `psycopg[binary]` failed because a compatible binary dependency could not be resolved for the Raspberry Pi environment.

This was resolved by installing the PostgreSQL client library (`libpq5`) and using Psycopg's pure Python implementation.

---

### Phase 6 — Containerisation and Container Security

**Status: Completed**

Containerised the Flask application using Docker and Gunicorn.

The container image is built for Linux ARM64 using GitHub-hosted runners.

#### Container Security Configuration

- Python slim base image.
- Minimal system packages.
- Dedicated non-root user.
- Runtime user ID 10001.
- PostgreSQL client library.
- Python dependencies installed from a version-pinned requirements file.
- Unnecessary packaging tools removed.
- `.dockerignore` configured to exclude local environments and sensitive files.
- Gunicorn used instead of the Flask development server.

#### Verification Results

- ARM64 image successfully built.
- Container architecture verified.
- Non-root execution verified.
- Gunicorn successfully started.
- Container health endpoint returned HTTP 200.
- Trivy vulnerability scanning completed.

The container health test verifies application startup, not end-to-end database connectivity.

---


### Phase 7 — Kubernetes Application Deployment

**Status: Completed**

Successfully deployed the containerised Flask REST API into the Raspberry Pi K3s Kubernetes cluster.

#### Implementation

- Retrieved the verified ARM64 container image from GitHub Container Registry (GHCR).
- Deployed the application using an immutable SHA256 image digest.
- Created a Kubernetes Deployment and internal ClusterIP Service.
- Configured a dedicated Kubernetes ServiceAccount.
- Disabled automatic ServiceAccount token mounting.
- Configured non-root container execution using UID 10001.
- Disabled privilege escalation and dropped Linux capabilities.
- Enabled the RuntimeDefault seccomp profile.
- Configured CPU and memory resource limits.
- Injected restricted PostgreSQL credentials through a Kubernetes Secret.
- Configured readiness and liveness probes.
- Connected the Flask API to PostgreSQL using internal Kubernetes networking.

#### Functional Verification

| Test | Result |
|---|---|
| API health endpoint | HTTP 200 |
| GET /customers | HTTP 200 |
| GET /customers/1 | HTTP 200 |
| GET /customers/999 | HTTP 404 |
| PostgreSQL connectivity | Successful |

#### Security Verification

| Security Control | Evidence |
|---|---|
| Immutable container image | Deployment references SHA256 digest |
| Non-root execution | UID 10001 verified using kubectl exec |
| ServiceAccount token isolation | No Kubernetes API token mounted |
| Database least privilege | API uses restricted customer_api identity |
| Internal application networking | ClusterIP Service configured |

#### Security Outcome

The Flask REST API now runs inside Kubernetes alongside PostgreSQL.

The application uses a dedicated workload identity, restricted database credentials and container security controls to reduce unnecessary privileges.

The API is not intentionally exposed through a public Kubernetes Ingress or LoadBalancer.

#### Residual Risk

The customer endpoints currently lack application-level authentication and authorisation.

Network isolation and container hardening reduce exposure but do not prevent unauthorised access by clients that can reach the API.

API security will be addressed in the next implementation stage.

---


### Phase 8 — Kubernetes Network Isolation

**Status:** Completed and verified in K3s.

#### Security Objective

Reduce lateral movement by restricting network access to the PostgreSQL database. Unrelated workloads should not be able to establish direct connections to the database, while the authorised Flask application must remain functional.

#### Implementation

Implemented a Kubernetes ingress NetworkPolicy targeting PostgreSQL Pods.

**Configuration:** `k8s/networkpolicy-postgres.yaml`

- Selects database Pods labelled `app=postgres`.
- Permits TCP traffic on port `5432` from Pods labelled `app=customer-api` in the same namespace.
- Restricts other ordinary Pod-to-database ingress traffic.
- Preserves internal Flask-to-PostgreSQL connectivity.

#### Security Validation

| Test | Expected | Observed | Result |
|---|---|---|---|
| Unauthorised Pod → PostgreSQL | Denied | No response; exit code 2 | Passed |
| Flask API → PostgreSQL | Allowed | HTTP 200; customer records returned | Passed |
| NetworkPolicy configuration | Correct selectors and port | Verified using `kubectl describe` | Passed |

The unauthorised test Pod failed to establish a database connection after the policy was applied. Meanwhile, the Flask API continued retrieving customer records successfully.

#### Security Outcome

**Database ingress isolation was verified without disrupting the authorised application.**

This control reduces the ability of an unrelated compromised workload to move laterally towards the customer database.

#### Residual Risk

NetworkPolicies depend on Pod labels and the cluster's network policy enforcement. They do not provide application authentication or database authorisation.

A compromised authorised API Pod could still reach PostgreSQL. Additional work is required for default-deny egress rules, Kubernetes RBAC and stronger workload identity controls.

---

### Phase 9 — API Authentication and Authorisation

**Status:** Completed — Verified locally and in Kubernetes.

**Build milestone:** Stage 14

#### Security Objective

Protect customer information against unauthenticated requests and prevent authenticated users from accessing records they do not own.

This phase addresses:

- **OWASP API2:2023:** Broken Authentication.
- **OWASP API1:2023:** Broken Object Level Authorisation (BOLA).

#### Implementation

**Authentication — JWT**

Implemented authentication middleware using PyJWT.

- Requires Bearer tokens for customer endpoints.
- Validates the JWT signature using an explicitly configured HS256 algorithm.
- Validates expiration, issuer and audience claims.
- Requires a valid subject claim.
- Keeps the health endpoint accessible for monitoring.
- Stores the signing key outside source control and the container build context.

**Authorisation — Customer Ownership**

Introduced the `owner_subject` field in PostgreSQL using a transactional schema migration.

Migration: `db/migrations/001_customer_ownership.sql`

| Customer | Assigned identity |
|---|---|
| Test Customer One | `lab-user-1` |
| Test Customer Two | `lab-user-2` |

Updated customer queries to filter using the subject from the validated JWT.

Both `/customers` and `/customers/<id>` now enforce ownership.

#### Security Finding — Broken Object Level Authorisation

During testing, an authenticated request using `lab-user-1` successfully retrieved Customer 2's fictional information.

**Initial result:** HTTP 200 — unauthorised record returned.

The API verified the user's identity but did not verify ownership of the requested record.

This demonstrated that authentication alone was insufficient to protect customer-level resources.

#### Remediation

Updated the database queries to enforce both the requested customer ID and the authenticated owner's identity.

Unauthorised and nonexistent customer records now return HTTP 404 without exposing whether another user's record exists.

#### Security Validation

**JWT authentication tests**

| Test | Expected | Observed | Result |
|---|---|---|---|
| Public health check | HTTP 200 | HTTP 200 | Passed |
| Missing JWT | HTTP 401 | HTTP 401 | Passed |
| Invalid JWT | HTTP 401 | HTTP 401 | Passed |
| Expired JWT | HTTP 401 | HTTP 401 | Passed |
| Valid JWT | HTTP 200 | HTTP 200 | Passed |

**Object-level authorisation tests**

| Test | Expected | Observed | Result |
|---|---|---|---|
| User 1 → Customer 1 | HTTP 200 | HTTP 200 | Passed |
| User 1 → Customer 2 | HTTP 404 | HTTP 404 | Passed |
| User 2 → Customer 2 | HTTP 200 | HTTP 200 | Passed |
| User 2 → Customer 1 | HTTP 404 | HTTP 404 | Passed |
| User 1 → Customer listing | Customer 1 only | Customer 1 only | Passed |

#### Before and After Remediation

| Security behaviour | Before | After |
|---|---|---|
| Unauthenticated customer retrieval | Allowed | Rejected locally |
| Valid JWT required | No | Yes |
| Customer ownership validation | Missing | Implemented |
| User 1 accessing Customer 2 | HTTP 200 | HTTP 404 |
| Customer listing | All records | Owner-filtered records |

#### Security Outcome

**The BOLA vulnerability was reproduced, remediated and successfully retested in the local Flask environment.**

The application now combines authentication with ownership-aware database queries to restrict access to customer information.

This demonstrates an end-to-end security engineering workflow:

**Identify → Reproduce → Remediate → Validate**

#### Kubernetes Deployment Verification

**Verification date:** 19 December 2026

Deployed the JWT-secured Flask Customer API to Raspberry Pi K3s
using the verified ARM64 image published to GHCR.

The application uses an immutable SHA256 image reference and
retrieves its JWT signing secret from a Kubernetes Secret.

##### Security Test Results

| Security Test | Expected | Actual | Status |
|---|---|---|---|
| Kubernetes rollout | Successful | Successful | Passed |
| API health endpoint | HTTP 200 | HTTP 200 | Passed |
| Missing JWT | HTTP 401 | HTTP 401 | Passed |
| Invalid JWT | HTTP 401 | HTTP 401 | Passed |
| Expired JWT | HTTP 401 | HTTP 401 | Passed |
| User 1 → Customer 1 | HTTP 200 | HTTP 200 | Passed |
| User 1 → Customer 2 | HTTP 404 | HTTP 404 | Passed |
| User 2 → Customer 2 | HTTP 200 | HTTP 200 | Passed |
| User 2 → Customer 1 | HTTP 404 | HTTP 404 | Passed |
| User 1 customer listing | Customer 1 only | Customer 1 only | Passed |

##### Security Outcome

JWT authentication and customer ownership checks were successfully
verified against the Kubernetes-deployed application.

The BOLA vulnerability was reproduced before remediation and
blocked after implementing ownership-aware database queries.

This demonstrates the security engineering lifecycle:

**Identify → Reproduce → Remediate → Deploy → Verify**

#### Residual Risk

- JWTs are manually issued for controlled lab testing.
- The shared signing secret requires lifecycle management.
- Compromise of the authorised application or database credentials
  could still expose customer data.
- PostgreSQL Row-Level Security is not yet implemented.
- Automated security regression tests are not yet integrated into CI/CD.
- A production implementation would use a trusted identity provider.

---

### Phase 10 — Automated Security Regression Testing

**Status:** Implemented and verified locally and in GitHub Actions.

#### Security Objective

Prevent application changes from silently reintroducing
authentication or customer-level authorisation vulnerabilities.

#### Implementation

Introduced pytest-based security regression tests into the
GitHub Actions CI pipeline.

- Created 13 automated authentication and authorisation tests.
- Used Flask's test client to exercise the actual API endpoints.
- Used a simulated PostgreSQL connection to isolate test execution.
- Added security testing before container image construction.
- Configured test failures to stop the CI job.
- Kept test dependencies separate from production dependencies.

#### Security Validation

| Security Test | Result |
|---|---|
| JWT authentication tests | 7 passed |
| Customer ownership test cases | 6 passed |
| Secure application test suite | 13 passed |
| Deliberate BOLA regression | 4 failures detected |
| GitHub Actions regression detection | Failed as expected |
| Container build after test failure | Not executed |
| Image publishing after failure | Not executed |

#### Controlled Regression Experiment

A temporary branch, `test/bola-regression`, deliberately
removed the ownership restriction from the individual
customer lookup query.

The security test suite detected the missing ownership
condition and failed four test cases.

GitHub Actions reproduced the failure and exited with
status code 1 before the container build.

The experimental pull request was closed without merging,
and the temporary branch was deleted.

#### Security Outcome

**Automated regression detection successfully verified.**

The test suite now provides a repeatable mechanism for
detecting this specific BOLA regression during CI.

Evidence demonstrates both successful testing of secure
code and failure when the ownership control was removed.

#### Residual Risk

- Unit tests use a simulated database rather than real PostgreSQL.
- Additional integration testing is needed for database behaviour.
- The current test suite checks known authentication and
  authorisation scenarios, not every possible vulnerability.
- GitHub repository rules must enforce required status checks
  before merging to guarantee a pre-merge gate.

---

## CI/CD and Software Supply Chain

The CI/CD pipeline implements automated security checks before allowing a container image to be published.

```mermaid
flowchart TD
    A[Source Code Commit] --> B[Checkout Repository]
    B --> C[Build ARM64 Image]
    C --> D[Verify Architecture]
    D --> E[Verify Non-root User]
    E --> F[Application Smoke Test]
    F --> G[Trivy Vulnerability Scan]
    G --> H{Security Gate Passed?}

    H -->|No| I[Fail Pipeline]
    I --> J[Investigate and Remediate]
    J --> A

    H -->|Yes| K[Export Verified Image]
    K --> L[Upload Image Artifact]
    L --> M[Publish Job]
    M --> N[GitHub Container Registry]
    N -. Planned .-> O[Kubernetes Deployment]
```

### Pipeline Security Controls

| Control | Security Purpose |
|---|---|
| Read-only build token | Reduce CI/CD permissions |
| Separate publishing job | Restrict registry write access |
| Automated container scanning | Detect vulnerable image components |
| Security gate | Block images that violate the vulnerability threshold |
| Non-root verification | Validate container runtime identity |
| Application smoke test | Identify application startup failures |
| Image artifact transfer | Publish the image that was actually tested |
| Git commit SHA tagging | Associate images with source code revisions |
| Image digest | Support immutable deployments |
| GitHub-generated token | Avoid long-lived registry credentials |

### Vulnerability Policy

The current Trivy security gate blocks fixable HIGH and CRITICAL vulnerabilities.

Unfixed vulnerabilities are excluded from the blocking criteria and require separate assessment.

A successful pipeline does not guarantee that the image is free from all vulnerabilities.

### Container Registry

```text
ghcr.io/yustech123/pi-cloud-security-lab
```

Published images are tagged using their corresponding Git commit SHA.

Kubernetes deployments will reference the immutable image digest rather than a mutable tag.

[View GitHub Actions](https://github.com/YusTech123/pi-cloud-security-lab/actions)

---

## Security Controls and Evidence

| Security Control | Risk Addressed | Evidence / Status |
|---|---|---|
| Pod Security Admission | Privileged workload deployment | Verified - privileged Pod rejected |
| Non-root API container | Excessive container privileges | Verified - UID 10001 |
| Non-root PostgreSQL | Excessive database container privileges | Configured |
| Dropped Linux capabilities | Unnecessary system privileges | Configured for PostgreSQL |
| Seccomp | Unrestricted system calls | RuntimeDefault configured |
| Privilege escalation restrictions | Container privilege escalation | Configured for PostgreSQL |
| Kubernetes Secrets | Hardcoded database credentials | Configured for PostgreSQL |
| Database least privilege | Excessive database permissions | SELECT allowed, DELETE denied |
| Parameterised SQL queries | SQL injection | Implemented |
| Environment-based credentials | Hardcoded application passwords | Implemented |
| Generic error responses | Exposure of internal application details | Implemented; failure testing pending |
| Resource limits | Uncontrolled resource consumption | Configured for PostgreSQL |
| Persistent storage | Data loss during Pod replacement | PVC bound; recovery testing pending |
| Container vulnerability scanning | Vulnerable container components | Trivy gate verified |
| Vulnerability remediation | Known vulnerable dependencies | Two HIGH findings addressed; rescan passed |
| CI/CD security gate | Publishing vulnerable builds | Verified |
| Pipeline least privilege | Excessive CI/CD permissions | Separate build and publishing jobs |
| Immutable image deployment | Image substitution | Digest available; deployment pending |
| NetworkPolicies | Unnecessary network reachability | Planned |
| Kubernetes workload identity | Excessive workload permissions | Planned |
| API authentication | Unauthorised API access | Local JWT tests passed; Kubernetes rollout pending |
| API authorisation | Unauthorised access to customer records | Local BOLA remediation verified; Kubernetes rollout pending |
| SAST, SCA and secrets scanning | Vulnerable code and exposed credentials | Planned |
| Runtime detection | Undetected malicious activity | Planned |

These controls form part of a defence-in-depth strategy.

Additional testing will assess control effectiveness, potential bypasses and residual risks.

---

## Vulnerability Detection and Remediation

### Initial Security Finding

During the initial CI/CD pipeline execution, Trivy detected two HIGH-severity vulnerabilities within the container image.

| Vulnerability | Affected Component | Installed Version | Fixed Version |
|---|---|---|---|
| CVE-2026-23949 | jaraco.context | 5.3.0 | 6.1.0 |
| CVE-2026-24049 | wheel | 0.45.1 | 0.46.2 |

The affected components were associated with Python packaging dependencies.

The vulnerability scanner returned exit code 1, causing the pipeline to fail.

### Risk Assessment

The vulnerabilities involved malicious archive or package processing.

The Flask application does not currently process uploaded tar archives or Python wheel files during normal runtime.

This reduces the apparent direct runtime exposure of these vulnerabilities. However, retaining unnecessary vulnerable components increases the container's potential attack surface.

Removing the unnecessary components was considered an appropriate remediation because they were not required for normal application operation.

### Remediation

Updated the Dockerfile to remove unnecessary Python packaging tools after installing application dependencies.

```dockerfile
RUN python -m pip install --no-cache-dir -r requirements.txt \
    && python -m pip uninstall -y setuptools wheel \
    && python -m pip check
```

This reduced the runtime attack surface while retaining the dependencies needed by the application.

### Remediation Verification

| Security Check | Initial Build | Remediated Build |
|---|---|---|
| ARM64 container build | Passed | Passed |
| Non-root execution | Passed | Passed |
| Application health check | Passed | Passed |
| Trivy vulnerability scan | Failed | Passed |
| Overall pipeline | Failed | Passed |

### Security Outcome

The initial pipeline correctly identified vulnerabilities and failed its security checks.

Following remediation, the container was rebuilt, tested and rescanned successfully.

The verified image was subsequently published to GHCR through the updated CI/CD pipeline.

This demonstrates a practical vulnerability management lifecycle:

```text
Detect → Assess → Remediate → Verify → Publish
```

The successful rescan confirms compliance with the configured security gate, rather than the complete absence of vulnerabilities.

### Vulnerability References

- [CVE-2026-23949](https://nvd.nist.gov/vuln/detail/CVE-2026-23949)
- [CVE-2026-24049](https://nvd.nist.gov/vuln/detail/CVE-2026-24049)

---

## Identity and Blast Radius

Identity is an important factor when assessing the potential impact of a compromised application.

The application uses a dedicated PostgreSQL identity rather than administrator credentials.

```mermaid
flowchart TD
    A[Compromised Flask Application] --> B[Application Database Identity]
    B --> C[customer_api Role]

    C -->|Allowed| D[Read Customer Records]
    C -->|Granted| E[Insert Customer Records]
    C -->|Denied in Testing| F[Delete Customer Records]
    C -->|No Direct Grant| G[Update Customer Records]
    C -->|No Admin Privileges| H[Database Administration]
```

### Security Benefit

Restricting the application identity reduces the potential impact of a compromise by limiting the database operations available to an attacker.

### Residual Risk

An attacker who compromises the Flask application could still read customer records using the application's legitimate permissions.

The account also has INSERT permissions, which introduces a potential data integrity risk.

Because the current API only implements GET endpoints, the necessity of INSERT permissions will be reviewed before release.

Least privilege therefore reduces the blast radius of a compromise but does not eliminate the underlying risk.

---

## The 4Cs of Cloud-Native Security

This project follows the four layers of cloud-native security.

| Layer | Implemented Controls | Remaining Work |
|---|---|---|
| Code | Parameterised SQL queries, environment-based credentials, generic error handling | SAST, SCA, secrets scanning, authentication and authorisation |
| Container | Non-root execution, minimal base image, dependency remediation, Trivy scanning | Image signing, SBOM generation and additional runtime hardening |
| Cluster | Pod Security Admission, Kubernetes Secrets, PostgreSQL security contexts | API deployment, RBAC, NetworkPolicies and runtime detection |
| Cloud | GitHub-hosted CI/CD, restricted pipeline tokens, container registry | Production cloud IAM, logging, encryption and network architecture assessment |

The Raspberry Pi provides a local environment for demonstrating Kubernetes security.

Public cloud services such as Azure Kubernetes Service, managed databases, Key Vault and cloud-native identity services are not currently deployed.

Production cloud controls will be considered as part of the architecture assessment.

---

## Security Assurance

Security assurance focuses on demonstrating that controls are effective, rather than simply confirming that they exist.

| Control | Expected Behaviour | Evidence | Proposed Metric |
|---|---|---|---|
| Pod Security Admission | Reject privileged workloads | Forbidden admission response | Percentage of prohibited workloads rejected |
| Database least privilege | Deny unauthorised database operations | SELECT allowed; DELETE denied | Percentage of permission tests passed |
| Non-root execution | Application runs without root privileges | UID 10001 verified in CI | Percentage of release images running as non-root |
| Vulnerability scanning | Block fixable HIGH and CRITICAL vulnerabilities | Failed and successful Trivy runs | Percentage of release images scanned |
| CI/CD publishing gate | Publish only after successful security checks | Successful dependent publishing job | Percentage of releases passing required checks |

These metrics represent proposed ongoing assurance measurements.

Further work will introduce repeatable security tests, remediation ownership and exception-handling procedures.

---

## Residual Risks and Limitations

This project is a controlled learning environment rather than a production-ready deployment.

| Risk | Current Assessment | Planned Mitigation |
|---|---|---|
| Unauthorised API access | Customer endpoints lack authentication | Implement API authentication and authorisation |
| Excessive network reachability | Network isolation not yet enforced | Kubernetes NetworkPolicies |
| Compromised application identity | Application can read customer data | Restrict permissions and introduce additional access controls |
| Excessive database permissions | INSERT granted but not currently required | Review and reduce database grants |
| Credential exposure | Kubernetes Secrets are not a complete secrets-management solution | Assess encryption at rest and secret access |
| Vulnerable dependencies | Image scan cannot identify every vulnerability | SCA, regular rescanning and remediation |
| Software supply chain compromise | Third-party actions and base images use version tags | Immutable action and image references, provenance and signing |
| Undetected runtime attacks | Runtime detection not yet implemented | Logging, monitoring and detection tests |
| Storage failure | Database uses single-node local storage | Backup and recovery testing |
| Availability | Single-node Kubernetes architecture | Document production high-availability requirements |

Risk prioritisation will consider:

**Vulnerability + Exposure + Reachability + Identity + Sensitive Data + Blast Radius**

Scanner severity alone will not determine remediation priority.

---

## Local Development and Verification

### Clone the Repository

```bash
git clone https://github.com/YusTech123/pi-cloud-security-lab.git

cd pi-cloud-security-lab
```

### Prepare the Python Environment

On Debian-based systems:

```bash
sudo apt update

sudo apt install -y python3-venv libpq5

python3 -m venv .venv

source .venv/bin/activate

python -m pip install -r requirements.txt
```

### Check Kubernetes Resources

```bash
sudo kubectl get nodes

sudo kubectl get pods -n devsecops-lab

sudo kubectl get pvc -n devsecops-lab

sudo kubectl get svc -n devsecops-lab
```

### Verify PostgreSQL

```bash
sudo kubectl exec -n devsecops-lab postgres-0 -- \
  pg_isready -U postgres -d customerdb
```

```bash
sudo kubectl exec -n devsecops-lab postgres-0 -- \
  psql -U postgres -d customerdb \
  -c "SELECT id, name, email FROM public.customers;"
```

### Forward PostgreSQL for Local Development

In a separate terminal:

```bash
sudo kubectl port-forward \
  -n devsecops-lab \
  --address 127.0.0.1 \
  pod/postgres-0 5433:5432
```

These commands assume PostgreSQL, the customer schema and the application database role have already been configured.

### Run the Flask API

```bash
source .venv/bin/activate

read -rs -p "Database password: " DB_PASSWORD
echo
export DB_PASSWORD

python app/main.py
```

After stopping Flask, clear the password variable:

```bash
unset DB_PASSWORD
```

### Test API Endpoints

```bash
curl -i http://127.0.0.1:5000/health

curl -i http://127.0.0.1:5000/customers

curl -i http://127.0.0.1:5000/customers/1

curl -i http://127.0.0.1:5000/customers/999
```

### Security Considerations

- Never commit database credentials.
- Never commit Kubernetes Secret values.
- Never commit private SSH keys or Kubernetes credentials.
- Only use fictional customer records.
- Keep unauthenticated application endpoints restricted to the lab environment.

---

## Project Roadmap

### Infrastructure and Application

- [x] Configure Raspberry Pi 5.
- [x] Enable Linux memory cgroups.
- [x] Install K3s Kubernetes.
- [x] Verify Kubernetes cluster health.
- [x] Create dedicated application namespace.
- [x] Develop Flask REST API.
- [x] Configure GitHub repository.
- [x] Deploy PostgreSQL StatefulSet.
- [x] Configure persistent storage.
- [x] Create and verify customer database schema.
- [x] Integrate Flask with PostgreSQL.
- [x] Containerise Flask using Docker and Gunicorn.
- [x] Deploy Flask container into Kubernetes.
- [x] Verify end-to-end Kubernetes application connectivity.

### Security Implementation

- [x] Configure Pod Security Admission.
- [x] Verify privileged Pod rejection.
- [x] Implement least-privilege database access.
- [x] Verify restricted database permissions.
- [x] Implement parameterised SQL queries.
- [x] Implement environment-based credentials.
- [x] Configure PostgreSQL container security context.
- [x] Verify non-root API container execution.
- [x] Configure GitHub Actions CI pipeline.
- [x] Implement Trivy container scanning.
- [x] Remediate identified HIGH vulnerabilities.
- [x] Verify vulnerability remediation.
- [x] Separate build and publishing permissions.
- [x] Publish verified container image to GHCR.
- [x] Deploy application using an immutable image digest.
- [x] Configure a dedicated Kubernetes ServiceAccount.
- [x] Disable and verify unnecessary ServiceAccount token mounting.
- [x] Implement PostgreSQL Kubernetes NetworkPolicy.
- [x] Verify unauthorised Pod connectivity is blocked.
- [x] Verify authorised Flask-to-PostgreSQL connectivity.
- [ ] Enforce Restricted Pod Security Standards.
- [ ] Implement default-deny network policies and API egress restrictions.
- [ ] Review Kubernetes RBAC and workload identity permissions.
- [x] Implement and locally test JWT authentication.
- [x] Implement and locally test customer ownership authorisation.
- [x] Deploy and verify authentication and authorisation in Kubernetes.
- [ ] Implement additional API input validation.
- [ ] Implement SAST, SCA and secrets scanning.
- [ ] Harden the software supply chain with action SHA pinning and image signing.
- [ ] Implement runtime monitoring and detection.
- [ ] Perform database backup and recovery testing.

### Security Assurance and Documentation

- [x] Verify privileged container rejection.
- [x] Verify database least-privilege enforcement.
- [x] Verify container runtime identity.
- [x] Verify vulnerability detection and remediation.
- [x] Verify CI/CD security gate.
- [x] Verify container registry publishing.
- [x] Verify Kubernetes application deployment.
- [x] Verify database network isolation.
- [x] Implement 13 automated JWT and BOLA security tests.
- [x] Integrate security regression tests into GitHub Actions.
- [x] Verify CI failure using a controlled BOLA regression.
- [ ] Enforce required security checks with GitHub branch rules.
- [ ] Create detailed threat model covering five scenarios.
- [ ] Diagram a complete attack path.
- [ ] Perform realistic attack-path testing.
- [ ] Assess security control effectiveness.
- [ ] Document risk prioritisation and residual risk.
- [ ] Map controls to NIST SSDF and OWASP frameworks.
- [ ] Create security evidence documentation.
- [ ] Publish complete technical article on Medium.

---

## Framework Mapping

The project will be mapped against recognised security frameworks, including:

- [NIST Secure Software Development Framework (SSDF)](https://csrc.nist.gov/projects/ssdf)
- [OWASP Software Assurance Maturity Model (SAMM)](https://owaspsamm.org/)
- [OWASP DevSecOps Maturity Model (DSOMM)](https://dsomm.owasp.org/)
- [OWASP API Security Top 10](https://owasp.org/API-Security/)

The objective is to demonstrate how individual security controls contribute to a repeatable and measurable security programme.

Detailed framework mapping will be completed alongside the final security assessment.

---

## Key Lessons Learned

- A healthy Kubernetes cluster is not necessarily a secure Kubernetes cluster.
- Security controls should be tested rather than assumed to work.
- Least privilege reduces the potential impact of compromised identities.
- Container images can contain vulnerable dependencies unrelated to application functionality.
- Removing unnecessary software can reduce the attack surface.
- Security scanning should influence deployment decisions.
- Vulnerability severity must be assessed alongside architectural context.
- Passing a security scan does not mean an application is completely secure.
- Security is a continuous process throughout the application lifecycle.

---

## Project Documentation

A complete technical article will be published on Medium, covering:

- Architecture and security design.
- Threat modelling and realistic attack paths.
- Kubernetes and container security.
- Identity and blast-radius analysis.
- CI/CD and software supply chain security.
- Vulnerability remediation.
- API and database security.
- Runtime detection and response.
- Security assurance and residual risk.

**Medium article:** Coming soon.

---

## Author

**Yusuf M.**

DevOps Engineer | Cloud Security | DevSecOps | Kubernetes | Infrastructure as Code

[GitHub Profile](https://github.com/YusTech123)

[Linkedin Profile](https://www.linkedin.com/in/yusuf-m-tech/)

---

## Disclaimer

This project is intended for educational purposes and security experimentation within an authorised lab environment.

All customer records are fictional. No production systems or real customer data are used.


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

**Project status:** Active development — Stages 1–16 implemented and verified. Additional runtime and Kubernetes security hardening remains.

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

The lab runs on a Raspberry Pi 5 using K3s Kubernetes.

A Flask REST API retrieves fictional customer records from a
PostgreSQL StatefulSet. The application uses JWT authentication,
customer-level authorisation, restricted database permissions
and Kubernetes workload security controls.

GitHub Actions performs automated security testing before
building and publishing verified ARM64 container images.

### Current Architecture

```mermaid
flowchart TD
    A[Developer] --> B[GitHub Repository]
    B --> C[Security Regression Tests]
    C --> D[Bandit SAST]
    D --> E[pip-audit SCA]
    E --> F[Gitleaks Secret Scanning]
    F --> G[ARM64 Container Build]
    G --> H[Non-root and Health Checks]
    H --> I[Trivy Image Scan]
    I --> J{Security Gate}
    J -->|Failed| K[Block Release]
    J -->|Passed on main| L[Publish to GHCR]

    L -. Verified Image Digest .-> M[Flask API on K3s]

    subgraph Raspberry Pi 5
        M -->|Restricted DB Identity| N[PostgreSQL]
        N --> O[Persistent Storage]
        P[JWT Authentication] -.-> M
        Q[Customer Ownership Checks] -.-> M
        R[NetworkPolicy] -.-> N
    end
```

### Deployment Status

- Flask API deployed to K3s.
- PostgreSQL StatefulSet and persistent storage configured.
- Internal Kubernetes Service provides application connectivity.
- JWT authentication and BOLA protection verified in Kubernetes.
- PostgreSQL ingress NetworkPolicy implemented and tested.
- Non-root container execution and ServiceAccount token isolation verified.
- Kubernetes deployment references an immutable container digest.
- GitHub Actions publishes tested ARM64 images to GHCR.

**Important:** Publishing a newer image to GHCR does not
automatically deploy it to K3s. Deployment updates require
separate validation and rollout.

The API is not intentionally exposed to the public internet.

## Technology Stack

| Component | Technology |
|---|---|
| Hardware | Raspberry Pi 5, 16 GB RAM |
| Operating System | Raspberry Pi OS, Debian 12 |
| Architecture | ARM64 |
| Kubernetes | K3s |
| Container Runtime | containerd |
| Backend | Python Flask |
| Application Server | Gunicorn |
| Database | PostgreSQL 16 |
| Database Driver | Psycopg 3 |
| Authentication | PyJWT, HS256 lab tokens |
| Authorisation | Customer ownership filtering |
| Container Build | Docker on GitHub ARM64 runners |
| Registry | GitHub Container Registry |
| CI/CD | GitHub Actions |
| SAST | Bandit |
| SCA | pip-audit |
| Secret Scanning | Gitleaks |
| Container Scanning | Trivy |
| Regression Testing | pytest |
| Dependency Integrity | SHA256-hashed requirements.lock |
| Supply-chain Hardening | SHA-pinned GitHub Actions |
| Admission Security | Pod Security Admission Baseline |
| Network Isolation | PostgreSQL ingress NetworkPolicy |
| Runtime Monitoring | Planned |

## Repository Structure

```text
pi-cloud-security-lab/
├── .github/
│   └── workflows/
│       └── container-ci.yml
├── app/
│   └── main.py
├── db/
│   ├── init.sql
│   └── migrations/
│       └── 001_customer_ownership.sql
├── k8s/
│   ├── customer-api.yaml
│   ├── postgres.yaml
│   └── networkpolicy-postgres.yaml
├── tests/
│   └── test_security.py
├── .dockerignore
├── .gitignore
├── Dockerfile
├── requirements.txt
├── requirements.lock
├── requirements-dev.txt
└── README.md
```

Local database passwords and JWT signing keys are not
committed to the repository.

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

**Historical note:** These were initial API tests. Customer endpoints now require JWT authentication and enforce customer ownership following Stage 14.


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
- Python dependencies installed from a SHA256 hash-locked requirements file.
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

The customer endpoints now require JWT authentication and enforce customer ownership following Stage 14.

Network isolation and container hardening reduce exposure but do not prevent unauthorised access by clients that can reach the API.

See Phase 9 for the completed JWT and BOLA implementation.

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
- GitHub branch rules now enforce the required security check.

---


### Stage 16 — Secure SDLC and Software Supply Chain

**Status: Completed — Verified locally and through GitHub Actions.**

#### Security Objective

Introduce automated security checks throughout CI/CD and
reduce the risk of building or publishing untrusted software.

#### Implemented Controls

**Static Application Security Testing (SAST)**

Bandit scans the Python application for qualifying insecure
coding patterns.

Local scan evidence: 134 application code lines scanned,
with no qualifying findings reported.

**Software Composition Analysis (SCA)**

pip-audit checks production dependencies for known
vulnerabilities using `requirements.lock`.

The verified dependency audit reported no known vulnerabilities
at the time of testing.

**Secret Scanning**

Gitleaks scans Git history for potentially exposed secrets.

The local history scan covered 16 commits without identifying
leaks. A separate tracked working-file scan also found none.

**Automated Security Regression Tests**

pytest runs 13 JWT and BOLA tests covering:

- Missing and invalid access tokens.
- Expired tokens and invalid signatures.
- Incorrect JWT audiences.
- Required authentication.
- Customer ownership enforcement.
- Owner-filtered customer listings.

A deliberate BOLA regression caused four tests to fail
locally and in GitHub Actions.

The vulnerable changes were not merged.

**GitHub Actions Security**

- Main branch protected by a GitHub ruleset.
- Pull requests required before merging.
- `container-security` is a required status check.
- Force pushes and branch deletion blocked.
- Five third-party GitHub Actions pinned to commit SHAs.
- Build and publishing jobs use separate permissions.
- Publishing only occurs after successful security checks.

**Python Dependency Integrity**

- Production dependencies pinned in `requirements.txt`.
- SHA256 hashes generated in `requirements.lock`.
- Fresh installation verified using `--require-hashes`.
- Docker installs locked production dependencies.
- GitHub Actions audits and installs the locked dependencies.

**Container Release Verification**

- ARM64 image build succeeded.
- Non-root UID 10001 verified.
- API health endpoint returned HTTP 200.
- Trivy security gate passed.
- Verified image published to GHCR.

#### Security Evidence

| Verification | Evidence |
|---|---|
| JWT/BOLA tests | 13 passing tests |
| Controlled BOLA regression | 4 failures detected |
| Bandit | No qualifying findings |
| pip-audit | No known vulnerabilities |
| Gitleaks | No leaks found in tested history |
| Dependency lock | Hash-verified installation passed |
| GitHub branch protection | Required CI check enforced |
| SHA-pinned Actions | Successful CI/CD run |
| ARM64 image | Build and runtime checks passed |
| Trivy | Security policy passed |
| GHCR | Image published after successful checks |

#### Pull Request Evidence

- [BOLA regression testing](https://github.com/YusTech123/pi-cloud-security-lab/pull/2)
- [Automated security scanning](https://github.com/YusTech123/pi-cloud-security-lab/pull/3)
- [GitHub Actions SHA pinning](https://github.com/YusTech123/pi-cloud-security-lab/pull/4)
- [Hash-locked dependencies](https://github.com/YusTech123/pi-cloud-security-lab/pull/5)

[Verified Stage 16 publishing run](https://github.com/YusTech123/pi-cloud-security-lab/actions/runs/52001033369)

#### Residual Risks

The controls reduce risk but do not establish that
the application or release process is vulnerability-free.

Further improvements include:

- Production-grade OIDC identity integration.
- Container signing and signature verification.
- SBOM generation and provenance attestation.
- Broader Kubernetes default-deny policies.
- Runtime threat detection and alerting.
- Database restore testing.

---

## CI/CD and Software Supply Chain

GitHub Actions validates security controls before allowing
the verified container image to be published.

### Security Pipeline

```text
Pull Request
    |
    v
JWT / BOLA regression tests
    |
Bandit SAST
    |
pip-audit SCA
    |
Gitleaks secret scanning
    |
ARM64 Docker build
    |
Non-root and API health checks
    |
Trivy container scan
    |
Required security check
    |
Merge to protected main
    |
Verified image published to GHCR
```

### Security Controls

| Control | Implementation |
|---|---|
| Branch protection | Required pull requests and CI checks |
| Authentication testing | pytest JWT tests |
| Authorisation testing | pytest BOLA tests |
| SAST | Bandit |
| Dependency auditing | pip-audit |
| Secret detection | Gitleaks |
| Dependency integrity | SHA256 hash-locked packages |
| Action integrity | Full commit SHA pinning |
| Container verification | ARM64, non-root and health checks |
| Image security | Trivy HIGH/CRITICAL gate |
| Publishing permissions | Separate limited-permission job |
| Image versioning | Git commit SHA tags |
| Deployment references | Immutable image digests |

### Vulnerability Policy

Trivy blocks fixable HIGH and CRITICAL vulnerabilities.

Unfixed vulnerabilities require separate risk assessment
rather than being treated as automatically safe.

### Container Registry

`ghcr.io/yustech123/pi-cloud-security-lab`

Images are published after successful main-branch security
checks. The Kubernetes deployment must be updated separately
to use a newly published verified digest.

[View GitHub Actions](https://github.com/YusTech123/pi-cloud-security-lab/actions)

## Security Controls and Evidence

| Security Control | Evidence / Status |
|---|---|
| Pod Security Admission | Privileged Pod rejected |
| API non-root execution | UID 10001 verified |
| PostgreSQL security context | Configured |
| ServiceAccount token isolation | Verified in running API |
| JWT authentication | Verified locally and in K3s |
| BOLA protection | Cross-owner lookups rejected |
| Database least privilege | SELECT allowed, DELETE denied |
| Parameterised SQL | Implemented |
| PostgreSQL ingress NetworkPolicy | Unauthorised Pod blocked |
| Authorised API database access | Verified |
| Persistent storage | PVC bound |
| Automated security tests | 13 passed |
| BOLA regression detection | 4 failures reproduced |
| Bandit SAST | Passed |
| pip-audit SCA | Passed |
| Gitleaks secret scanning | Passed |
| Trivy image scanning | Passed |
| Python dependency hashes | Verified |
| GitHub Actions SHA pinning | Implemented and tested |
| Protected main branch | Required check enforced |
| GHCR image publishing | Verified |
| Restricted Pod Security enforcement | Pending |
| Broad default-deny network isolation | Pending |
| Runtime monitoring | Pending |
| Database restore testing | Pending |

Security verification is based on the recorded tests
and is not a guarantee against all possible attacks.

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
RUN python -m pip install --no-cache-dir --require-hashes -r requirements.lock \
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

| Layer | Implemented Controls | Remaining Work |
|---|---|---|
| Code | JWT, BOLA tests, parameterised SQL, Bandit, pip-audit, Gitleaks | Input validation, OIDC, broader integration tests |
| Container | Non-root UID, reduced capabilities, Trivy, hash-locked dependencies | Signing, SBOM, provenance, base-image digest pinning |
| Cluster | K3s, Pod Security Admission, ServiceAccount isolation, PostgreSQL NetworkPolicy | Restricted enforcement, default-deny, RBAC review |
| Cloud / Delivery | Protected GitHub branch, SHA-pinned Actions, security gates, GHCR | Cloud IAM assessment, centralised security monitoring |

The Raspberry Pi is a local laboratory rather than
a production Azure or AWS deployment.

## Security Assurance

Security assurance focuses on demonstrating that a
control works, not simply confirming that it is configured.

| Control | Evidence |
|---|---|
| Pod admission | Privileged workload rejected |
| Database permissions | Restricted role denied DELETE |
| Network isolation | Unauthorised Pod could not connect |
| API authentication | Missing and invalid JWTs rejected |
| Customer authorisation | Cross-owner requests rejected |
| Regression protection | Deliberately vulnerable code failed CI |
| Container identity | Non-root UID verified |
| SAST/SCA/secret scanning | Automated CI checks passed |
| Dependency integrity | Hash-locked installation verified |
| Supply-chain integrity | GitHub Actions pinned to commit SHAs |
| Release gate | Publishing depends on security checks |
| GHCR publishing | Successful verified-image release |

### Assurance Limitations

The pytest suite uses a simulated database connection,
not a real PostgreSQL instance.

Scanner results are point-in-time findings.

The lab does not yet provide continuous runtime detection,
production-grade identity management or verified disaster recovery.

## Residual Risks and Limitations

The project remains a controlled learning environment.

| Residual Risk | Planned Improvement |
|---|---|
| Local JWT signing and manual test tokens | OIDC / OAuth2 integration and rotation |
| Compromised authorised API can reach PostgreSQL | Reduce permissions and strengthen monitoring |
| Database INSERT permission exceeds current read-only API needs | Review database grants |
| No full namespace default-deny policy | Expand ingress and egress policies |
| Pod Security restricted level not enforced | Test and enforce Restricted profile |
| Kubernetes Secrets limitations | Assess encryption and access controls |
| Base image uses a version tag | Pin and update verified base-image digest |
| Unsigned container images | Add signing and signature verification |
| No continuous runtime threat detection | Implement monitoring and alerting |
| Database recovery not proven | Perform restore testing |
| Single-node Raspberry Pi cluster | Document availability and recovery requirements |

Risk prioritisation considers:

**Severity + Exposure + Reachability + Identity + Data + Blast Radius**

Passing CI/CD checks reduces known risks but does not
mean the application is production-ready.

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

python -m pip install --require-hashes -r requirements.lock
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

- [x] Configure Raspberry Pi 5 and K3s.
- [x] Verify cluster health and persistent storage.
- [x] Create Flask REST API.
- [x] Deploy PostgreSQL StatefulSet.
- [x] Integrate Flask with PostgreSQL.
- [x] Containerise the API for ARM64.
- [x] Deploy Flask into Kubernetes.
- [x] Verify application and database connectivity.

### Security Implementation

- [x] Configure Pod Security Admission Baseline.
- [x] Verify privileged Pod rejection.
- [x] Configure non-root container execution.
- [x] Implement least-privilege database identity.
- [x] Implement parameterised SQL queries.
- [x] Restrict Kubernetes ServiceAccount token mounting.
- [x] Implement PostgreSQL ingress NetworkPolicy.
- [x] Verify authorised and unauthorised connectivity.
- [x] Implement JWT authentication.
- [x] Implement customer-level BOLA protection.
- [x] Deploy JWT security configuration to Kubernetes.
- [x] Implement 13 JWT/BOLA security regression tests.
- [x] Demonstrate controlled CI failure using a BOLA regression.
- [x] Integrate Bandit SAST.
- [x] Integrate pip-audit dependency scanning.
- [x] Integrate Gitleaks secret scanning.
- [x] Implement Trivy container scanning.
- [x] Implement required GitHub Actions security gate.
- [x] Protect main using a GitHub branch ruleset.
- [x] Pin GitHub Actions to full commit SHAs.
- [x] Generate SHA256-hashed Python dependency lockfile.
- [x] Enforce hashed dependencies in Docker and CI.
- [x] Publish verified ARM64 image to GHCR.
- [x] Deploy an immutable container image digest.
- [ ] Enforce Restricted Pod Security Standards.
- [ ] Implement broader default-deny NetworkPolicies.
- [ ] Review workload RBAC permissions.
- [ ] Implement additional API input validation.
- [ ] Introduce production-style identity management.
- [ ] Generate an SBOM and verify container signatures.
- [ ] Implement runtime monitoring and detection.
- [ ] Complete database backup and recovery testing.

### Security Assurance and Documentation

- [x] Document key application security controls.
- [x] Verify database permissions.
- [x] Verify network isolation.
- [x] Test authentication and authorisation.
- [x] Demonstrate BOLA regression detection.
- [x] Verify SAST, SCA and secret scanning.
- [x] Verify protected pull-request checks.
- [x] Verify ARM64 image build and release publishing.
- [x] Document Stage 16 implementation and evidence.
- [ ] Complete detailed attack-path threat modelling.
- [ ] Perform broader runtime attack testing.
- [ ] Map completed controls to security frameworks.
- [ ] Publish final technical article on Medium.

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

The project documentation covers the architecture,
implementation stages, security controls, verification
results, CI/CD hardening and remaining risks.

### Evidence

- [GitHub Actions](https://github.com/YusTech123/pi-cloud-security-lab/actions)
- [Stage 16 security scanning PR](https://github.com/YusTech123/pi-cloud-security-lab/pull/3)
- [SHA-pinning PR](https://github.com/YusTech123/pi-cloud-security-lab/pull/4)
- [Dependency-locking PR](https://github.com/YusTech123/pi-cloud-security-lab/pull/5)

A complete Medium article is being prepared.

Documentation will be updated as the remaining
Kubernetes and runtime security controls are implemented.

## Author

**Yusuf M.**

DevOps Engineer | Cloud Security | DevSecOps | Kubernetes | Infrastructure as Code

[GitHub Profile](https://github.com/YusTech123)

[Linkedin Profile](https://www.linkedin.com/in/yusuf-m-tech/)

---

## Disclaimer

This project is intended for educational purposes and security experimentation within an authorised lab environment.

All customer records are fictional. No production systems or real customer data are used.

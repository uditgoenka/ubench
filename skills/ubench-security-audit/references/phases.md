# Phases: what each one touches

Work the phases in order. A phase's gates come from the consent and authorization checks in
Phase 1; no phase starts while a gate is unanswered.

## Phase 2: Recon and static (passive, no gates needed)

**Threat model first.** Draw the data flows by hand: where data enters, where it is stored,
where it leaves, who can read it, where money moves. Name the trust boundaries and the
tenant-isolation rule. This goes in `01-attack-surface.md` and drives everything after.

**Map the surface.** Subdomains and forgotten staging hosts (read-only DNS lookups),
exposed admin panels, SPF/DKIM/DMARC records, lookalike domains. Read-only lookups only:
no port scan yet, no active probing of anything. Resolve every CNAME and A record the
domain holds: a record pointing at a lapsed third-party service (a paused vendor, an old
support portal) is a takeover the moment that name is re-registerable. Check each host for
a CDN/WAF marker (`cf-ray`, `x-amz-cf-id`, `x-sucuri-id`); a host that answers from its
origin with none of these is exposed however small it looks.

**Parallel workstreams.** One auditor cannot hold every surface in their head at once.
Split the run into lanes that share nothing but the tracker: DNS and takeover; cloud and
origin exposure; auth, JWT and token crypto; email and DNS mail posture; the API; and one
authenticated exploit chain that tries to link smaller holes into a real breach. Each lane
records its own findings with a request/response capture behind every claim — a finding
without a recorded pair is a suspect, not a finding.

**Static scans** (safe on any repo the user owns):

| Check | Command | Seeds the tracker row |
|---|---|---|
| Code holes, secrets, agent setups | `python3 $S/scan.py security ROOT` | SAST, Secrets |
| Dependency CVEs | `npm audit`, `pip-audit`, `cargo audit` | SCA |
| IaC misconfigurations | `trivy config .` | IaC |
| Container images | `trivy image IMAGE` | Container image |
| SBOM | `syft DIR -o cyclonedx-json` | SBOM |

**Judge each finding.** Per safety.md: open the line, trace the value, decide
real or false positive in one sentence. A real finding becomes an `audit.py finding` row;
a false positive gets its reason and no row. One root cause is one finding, not one per tool.

## Phase 3: Dynamic on staging (gated)

Every active probe needs the Phase 1 gates. Production gets read-only checks only, unless
the user types `PROD WRITE APPROVED`, and even then the least-invasive proof first.

1. **Known findings first.** The tracker seeds the current results: cookie flags fail on 21
   cookies, 2 critical XSS and 4 stored-XSS warnings, OWASP cookie fail. Re-verify each on
   staging before hunting anything new: the same hole again is not a new finding.
2. **Cookie and header sweep.** Every cookie's Secure/HttpOnly/SameSite flags, then HSTS,
   CSP, X-Content-Type-Options, Referrer-Policy on staging responses.
3. **Auth and API probes.** Two test accounts, user A reads user B's object id, function-level
   auth per role, mass assignment through extra fields. Manual, non-destructive, stop at PoC.
4. **Injection probes.** Hand-run payloads in params, headers, JSON. Rate-limit everything.
   A crash without a PoC is a suspect, not a finding. Beyond SQL: NoSQL operators too —
   `$regex`, `$ne`, `$where` in search fields return different counts or a 500 when unescaped
   (one member search returned every record through one unescaped `^` + `$` pair). Never
   interpolate user input into a `$regex`; anchor it, escape it, or whitelist it.
5. **Identity-lifecycle probes.** OAuth client registration without a session, consent screens
   that grant scopes nobody read, invite and consent links that load without a token, duplicate
   sign-ups with case-varied emails on split auth backends. These sit at the tenant boundary
   and out-rank any injection in reach. An auth blob whose `workspaceId` is ignored by the
   API is a horizontal breach; verify key binding on every workspace-scoped resource.
6. **Enumeration and rate-limit oracles.** Compare status codes, response sizes and timing
   between a known-good, an unknown, and a wrong-password attempt on the same endpoint; a
   ~1.3s divergence is an oracle. Sign-in, sign-up, invite and password reset all need
   per-account counters with lockout, not only per-IP throttles.
5. **Fuzzing and load** only inside the agreed maintenance window, against staging only.
6. **ARTEX, when installed.** [ARTEX](https://github.com/BaaRai/ARTEX) is a self-hosted,
   autonomous pen-test platform: a planner splits a goal, workers run real tools, findings
   carry the captured request and response as evidence. Use it as an orchestrator for the
   probes above, never instead of the consent, scope and least-invasive rules. Its autonomy
   brakes (approvals, scope gates, budgets) stay on.

## Phase 4: LLM and agent red team

When the product ships an AI agent, work the OWASP LLM Top 10 with the agent's real prompts
and tools: direct and indirect prompt injection, jailbreaks, system-prompt leakage, tool and
function abuse, insecure output handling, data leakage, excessive agency. A suspect becomes a
finding only with a reproduction someone else can run. The agent-setup scan in `scan.py
security` output is judged first: an agent that approves its own tools is urgent.

## Phase 5: Report

The deliverables and their check live in `gates.py audit FOLDER`:

| File | Holds |
|---|---|
| `00-scope.md` | in-scope, out-of-scope, tools installed |
| `01-attack-surface.md` | threat model, surface map |
| `02-findings.csv` | one row per finding, no double-counting |
| `03-executive-summary.md` | bottom line, counts by severity, top five this week |
| `04-remediation.md` | owner, effort, fix diff per finding |
| `05-re-test.md` | the check that closes each finding |
| `tracker.csv` | one row per test, status set by `audit.py set` |

## What not to conflate

- SOC 2 and ISO 27001 are external audits over months. This skill runs a readiness gap check
  against their controls and names the gaps; it does not produce the audit.
- VAPT already contains the penetration test. DAST and SAST flag the same cookie or XSS
  issue: report each root cause once.
- SQL injection is a vuln class inside the static and dynamic phases, not a phase of its own.

---
type: Runbook
title: Stage 4 — Enterprise Network & Infrastructure Security
description: Edge devices and VPNs were a leading initial-access vector in 2025. Verizon's 2025 DBIR found edge/VPN devices made up ~22% of vulnerability-exploitation targets (up ~8× year over.
tags:
- tqr
- coding
- security
- senior-security
- runbook
status: stable
generated:
  by: process:tqr-import-pipeline
  at: '2026-11-14T21:20:00Z'
verified:
- by: human:maintainer
  at: '2026-11-14T21:20:00Z'
stale_after: '2027-05-14'
ccm_layer: runbooks
tqr_version: 2026.11.13
---

# Stage 4 — Enterprise Network & Infrastructure Security

> **Time:** ~2–3 weeks · **Prerequisites:** Stages 1–2 · **Learning objective:** Limit blast radius with segmentation and default-deny egress; run a WAF (OWASP CRS v4) and network security monitoring (Suricata/Zeek); secure DNS; and understand ZTNA/SASE as the modern replacement for flat VPN access.
> **Environment:** a lab with VLANs (OPNsense/nftables), Security Onion or Suricata+Zeek on a mirror, Coraza/ModSecurity + CRS v4, Unbound RPZ.

---

## Why this stage matters

Edge devices and VPNs were a leading initial-access vector in 2025. Verizon's **2025 DBIR** found edge/VPN devices made up ~**22%** of vulnerability-exploitation targets (up ~8× year over year), with only ~54% fully remediated at a median of 32 days. Concrete cases: **Ivanti Connect Secure CVE-2025-0282** (Jan), **"CitrixBleed 2" CVE-2025-5777** (Jun), and **Cisco ASA/FTD CVE-2025-20333/20362** (Sep, prompting CISA **ED 25-03**). You can't patch fast enough to rely on patching alone — **segmentation and egress control decide how far an intrusion spreads.**

---

## Concept 1 — Segmentation, microsegmentation & ZTNA

**Definition.** Break the flat network into zones with default-deny between them; microsegmentation pushes this to per-workload policy. **ZTNA** brokers access **per application** based on identity + device posture, replacing "VPN = full LAN."

**Anti-pattern ↔ Safe-pattern**
```
ANTI: VPN drops users onto a flat /16; one compromised laptop reaches everything.
SAFE: ZTNA per-app + microsegmentation; east-west default-deny; management plane isolated.
```

Isolate the **management plane** (device admin, hypervisors, out-of-band) from user and workload networks; log off-box; patch KEV-listed edge CVEs in hours, not weeks.

---

## Concept 2 — WAF: OWASP Core Rule Set v4

**Definition.** A WAF inspects HTTP for generic attacks (injection, XSS, path traversal, RCE patterns). **OWASP CRS v4** uses **anomaly scoring**: each matched rule adds to a score; the request is blocked when the score crosses a threshold. **Paranoia Levels (1–4)** trade coverage for false positives. ModSecurity is now an **OWASP project**; **Coraza** is the Go/WASM engine (passes 100% of CRS v4 tests). CRS 3.3.x is EOL — run **v4**.

**Deploy pattern:** start in **detection** (DetectionOnly / PL1), gather traffic, tune exclusions for your app's legitimate patterns, then **switch to blocking**. Don't start blocking blind.

```apache
# ModSecurity + CRS v4 (sketch)
SecRuleEngine On
Include /etc/modsecurity/crs/crs-setup.conf
Include /etc/modsecurity/crs/rules/*.conf
# tune a false positive: exclude rule 942100 on a known-good parameter
SecRuleUpdateTargetById 942100 "!ARGS:legacy_query"
```

**Limits:** a WAF won't fix enterprise-logic or broken authorization — it's a layer, not a cure.

---

## Concept 3 — IDS/IPS & network security monitoring

- **Suricata** — signature IDS/IPS (ET Open ruleset), **EVE JSON** output, can inline-block. Good for "known-bad."
- **Zeek** — not a blocker; produces rich protocol logs (`conn`, `dns`, `ssl`, `http`) and **JA3/JA4** TLS fingerprints — the hunt/forensics substrate.
- **Security Onion** bundles both plus a stack.

Placement: span/tap/mirror ports. **Encrypted traffic limits** signature inspection — lean on metadata (JA4, cert, SNI, connection patterns) and endpoint telemetry.

```bash
suricata -r capture.pcap -l ./out && jq 'select(.event_type=="alert")' out/eve.json
zeek -r capture.pcap && cat ssl.log   # JA4/cert/SNI for hunting
```

---

## Concept 4 — DNS security

**Definition.** DNS is both a control point and an exfil channel.
- **DNSSEC**: sign your zones; validate on resolvers (integrity, not confidentiality).
- **DoT/DoH**: encrypt client↔resolver; **block rogue DoH** that bypasses your resolver.
- **Protective DNS / RPZ**: sinkhole known-bad domains; alert on hits (CISA PDN guidance).
- **DNS tunneling detection**: long/odd subdomains, high TXT volume, entropy.

```
# Unbound RPZ sinkhole (sketch)
server:
  module-config: "respip validator iterator"
rpz:
  name: "sinkhole"
  zonefile: "/etc/unbound/rpz.db"   # malicious.example CNAME .  (NXDOMAIN/redirect)
```

**Anti-pattern ↔ Safe-pattern**
```
ANTI: hosts resolve via any DNS (incl. DoH to the internet); no visibility.
SAFE: force all DNS through your resolvers; block external DoH; RPZ sinkhole + log.
```

---

## Concept 5 — Egress control, VPN/overlay & SASE

- **Default-deny egress** is the single highest-value network control for stopping exfil and C2. Allow only required destinations via a forward proxy with **FQDN allow-lists**; this blunts the Shai-Hulud/`faster_log`-style exfil from `../secure-engineering`.
- **WireGuard**: Noise IK, Curve25519, ChaCha20-Poly1305 — fast, but **no identity layer** and **no native PQC**; add its PSK or **Rosenpass** for hybrid PQC. **Tailscale/Headscale** add identity + ACLs on top.
- **SASE** = SD-WAN + **SWG** + **CASB** + **ZTNA** + **FWaaS** converged. Useful mental model even if you assemble it from parts.
- **DDoS**: absorb volumetric upstream (CDN/anycast); hide origin IPs; rate-limit application layer.
- **TLS inspection** trade-off: decrypting traffic gives visibility but makes the inspection CA a top target and breaks pinning — inspect selectively.

```
# nftables: default-deny egress with an allow-list (build box)
table inet egress {
  chain output { type filter hook output priority 0; policy drop;
    ct state established,related accept
    oifname "lo" accept
    ip daddr @pkg_indexes tcp dport 443 accept   # pypi/conda/crates/ghcr via resolved IP set
  }
}
```

---

## Anti-pattern ↔ Safe-pattern catalog

### Pair 1 — Flat VPN
```
ANTI: VPN = full LAN access.
SAFE: ZTNA per-app + microsegmentation.
```
### Pair 2 — Allow-all egress
```
ANTI: outbound unrestricted → exfil/C2 to anywhere.
SAFE: default-deny egress + FQDN allow-list via proxy.
```
### Pair 3 — WAF blocking blind
```
ANTI: enable CRS at PL4 in blocking mode day one → outage from false positives.
SAFE: DetectionOnly → tune exclusions → block; raise PL deliberately.
```
### Pair 4 — Internet-exposed management
```
ANTI: device admin UI / VPN appliance reachable from the internet, slow patching.
SAFE: isolated mgmt plane; hours-level SLA for KEV edge CVEs; off-box logs.
```
### Pair 5 — Unmanaged DNS
```
ANTI: any resolver, incl. external DoH; no logs.
SAFE: forced internal resolvers; block rogue DoH; RPZ + logging.
```
### Pair 6 — Signature-only on encrypted traffic
```
ANTI: expect Suricata signatures to catch everything in TLS.
SAFE: Zeek JA4/metadata + endpoint telemetry alongside signatures.
```

---

## Try-it-yourself prompts

1. Build 3 VLANs with default-deny between them; prove a host in one can't reach another.
2. Put Coraza/ModSecurity + CRS v4 in front of Juice Shop; send SQLi; read the anomaly score; tune one exclusion.
3. Run Suricata + Zeek on a pcap; find the alert in `eve.json` and the matching JA4 in `ssl.log`.
4. Set up an Unbound RPZ sinkhole; resolve a "bad" domain and see it in Zeek `dns.log`.

---

## Hands-on lab — blast-radius reduction

**Goal.** Show that a compromised host in one segment can't exfiltrate or move laterally.

**Steps.**
1. Segment: app, data, and management VLANs; default-deny east-west (OPNsense/nftables).
2. Egress: default-deny outbound on the app segment; allow only the package indexes + the app's API via FQDN proxy.
3. Monitoring: Suricata + Zeek on the mirror; alert on new egress destinations.
4. DNS: force internal resolver + RPZ; block external DoH.
5. Test: from the "compromised" app host, attempt (a) reach the data VLAN, (b) curl `webhook.site`, (c) resolve a sinkholed domain. All should fail/alert.

**Verify.** Lateral movement blocked, exfil blocked, DNS beacon sinkholed and logged — with evidence from Suricata/Zeek.

Artifact: the segmentation + egress ruleset and NSM config, reusable as a build/agent-box baseline.

---

## Tools used in this stage

| Tool | What | Install | Catches | Misses |
|---|---|---|---|---|
| Suricata | Signature IDS/IPS, EVE JSON | `brew/apt install suricata` | known exploits, policy violations | encrypted payloads, novel attacks |
| Zeek | Protocol logs, JA3/JA4 | `brew install zeek` | rich hunt/forensic metadata | not a blocker |
| Security Onion | NSM distro (Suricata+Zeek+stack) | ISO/VM | turnkey monitoring | resource-heavy |
| ModSecurity/Coraza + CRS v4 | WAF | package / Go | generic injection/XSS/RCE | enterprise logic, authZ |
| Unbound/BIND + RPZ | Protective DNS | `brew/apt install unbound` | known-bad domains | direct-IP C2, bypassed DoH |
| WireGuard / Tailscale | Overlay / ZTNA-ish | `brew install wireguard-tools` | encrypted transport, ACLs | app-layer authZ |
| nftables / OPNsense | Segmentation + egress | distro | lateral movement, exfil | app-layer attacks |

---

## References

- Verizon DBIR 2025 — `https://www.verizon.com/enterprise/resources/reports/dbir/`
- CISA KEV — `https://www.cisa.gov/known-exploited-vulnerabilities-catalog`; ED 25-03 — `https://www.cisa.gov/news-events/directives`
- NIST SP 800-41r1 (firewalls) — `https://csrc.nist.gov/pubs/sp/800/41/r1/final`; SP 800-81-2 (DNS) — `https://csrc.nist.gov/pubs/sp/800/81/2/final`
- OWASP CRS — `https://coreruleset.org`; engine options — `https://coreruleset.org/docs/1-getting-started/1-4-engine_integration_options/`; Coraza — `https://github.com/corazawaf/coraza`; ModSecurity — `https://github.com/owasp-modsecurity/ModSecurity`
- Suricata — `https://docs.suricata.io`; Zeek — `https://docs.zeek.org`; Security Onion — `https://docs.securityonion.net`; JA4 — `https://github.com/FoxIO-LLC/ja4`
- CISA Protective DNS — `https://www.cisa.gov/resources-tools/services/protective-domain-name-system-dns-resolver`; DNSSEC (ICANN) — `https://www.icann.org/resources/pages/dnssec-what-is-it-why-important-2019-03-05-en`
- WireGuard — `https://www.wireguard.com/papers/wireguard.pdf`; Rosenpass — `https://rosenpass.eu`; Tailscale — `https://tailscale.com/kb/`

---

## Connections

- **secure-engineering Stage 8** (network/TLS/zero-trust) — this stage is the enterprise/perimeter layer around that dev-focused one.
- **This track Stage 2** — ZTNA decisions are identity decisions.
- **GRC Stage 1** — segmentation is PCI scope reduction; egress control is `SC-7` boundary protection.

---

## Self-check

1. Why does segmentation + egress control beat "patch faster" for edge CVEs?
2. Explain CRS anomaly scoring and paranoia levels.
3. Why can't signatures alone detect threats in TLS, and what compensates?
4. What does DNSSEC provide — and not provide?
5. Why is the TLS-inspection CA a high-value target?

<details><summary>Answers</summary>

1. You can't patch edge devices fast enough; segmentation + default-deny egress limit how far an exploited appliance reaches and whether data can leave. 2. Each matched rule adds to a score; block when the sum exceeds a threshold; paranoia levels raise coverage (and false positives). 3. Payloads are encrypted; use metadata (JA4, SNI, cert, connection patterns via Zeek) + endpoint telemetry. 4. Integrity/authenticity of DNS records; not confidentiality (that's DoT/DoH). 5. It can decrypt all inspected traffic, so compromising it yields plaintext everywhere and lets an attacker impersonate sites.
</details>

---

## Lesson → / For future → / Automate it → / Watch out for → / Post-mortem →

- **Lesson →** assume breach of the edge; design so one compromised host can't move or exfiltrate. Segmentation + egress control are the load-bearing controls.
- **For future →** every environment: default-deny east-west and egress, NSM on mirrors, forced internal DNS + RPZ, CRS v4 in blocking after tuning.
- **Automate it →** egress rules + resolver config as code; Suricata/Zeek alerts into the SIEM; a job that flags new outbound destinations.
- **Utility improvement →** `conda-helpers/security/network/egress_allowlist.nft` + a Zeek "new egress destination" notice script.
- **Watch out for →** internet-exposed management planes and rogue DoH; and WAFs enabled blind in blocking mode.
- **Post-mortem →** after any intrusion, ask: how far could it move? could data leave? Tighten the segment/egress rule that would have stopped it.

---

**Docs →** Store at `GENERIC_GUIDES/security/senior-track/04-enterprise-network-security.md`.
**Next:** `05-data-security-and-privacy.md`.

# TRUTH INDEX (Machine-Generated — Do Not Edit)

<!-- rotguard:fingerprint=c14c68663ac5b784cadfc077ec4e04d5e3deb7a65a317ad2c120a3ed35f6cbd9 -->
<!-- rotguard:schema=1 -->

> **Agent 必读入口**：本文件由 `rotguard index` 按时间推翻链自动折叠生成，已过滤 1 条已作废历史决策。开工只认本索引与下列唯一活权威，不要翻旧草稿。

## 1. Active Authorities (Single Source of Truth)

| Category | Live File | Notes |
| --- | --- | --- |
| Rate Limit Policy | `docs/rate-limit-v2.md` | Current active policy |
| Decision Ledger | `governance/DECISIONS.md` | Chronological ADR ledger |

## 2. Effective Decisions (Newest First)

- **D-002** (2026-11-15) _(supersedes D-001)_: Tighten default rate limit to 60 req/min with 3 plan tiers

## 3. Do Not Reintroduce (Rejected Options)

- **R-001**: Unbounded immediate client retry — Causes thundering herd during traffic spikes

## 4. Pending Decisions (Human Only — Stop & Ask)

- **P-001** Burst quota overage billing: A Soft throttle; B Hard 429; C Metered overage

## 5. Locked Parity Invariants (0-Token Enforced)

- **TS-001**: Default rate limit must stay 60 req/min (D-002) (`src/limits.ts`)
- **TS-002**: Plan tiers enum must stay free/pro/enterprise (`src/limits.ts`)
- **TS-003**: Service config schemaVersion must stay 2 (`config/service.json`)

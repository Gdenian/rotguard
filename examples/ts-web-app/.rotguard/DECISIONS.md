# Decision Ledger (ADR)

## Active & Superseded Decisions

| ID | Date | Status | Supersedes | Superseded By | Decision | Rationale |
| --- | --- | --- | --- | --- | --- | --- |
| D-001 | 2026-10-01 | superseded | — | D-002 | Default rate limit 120 req/min | Initial beta default |
| D-002 | 2026-11-15 | active | D-001 | — | Tighten default rate limit to 60 req/min with 3 plan tiers | Prevent upstream burst saturation |

## Rejected Options (Do Not Reintroduce)

| ID | Date | Rejected Option | Why Rejected | Related |
| --- | --- | --- | --- | --- |
| R-001 | 2026-11-15 | Unbounded immediate client retry | Causes thundering herd during traffic spikes | D-002 |

## Pending Decisions (Human Only)

| ID | Topic | Options | Blocking |
| --- | --- | --- | --- |
| P-001 | Burst quota overage billing | A Soft throttle; B Hard 429; C Metered overage | Q1 pricing review |

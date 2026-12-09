# Daily Plan & Evidence Contract

<!-- rotguard:authority=Daily Plan & Evidence -->

## Purpose
Define deterministic daily review caps, backlog caps, and five-level mastery states so learning evidence stays honest across iterations.

## Requirements

### Requirement: Daily Due Review Cap
The scheduler SHALL cap daily due review tasks at 6 items and cap visible backlog display at 12 items to prevent review debt burnout (D-016).

#### Scenario: Due queue exceeds daily limit
- **WHEN** a learner has 15 overdue items
- **THEN** the daily session displays at most 6 due items and caps the backlog badge at 12

### Requirement: Five-Level Mastery States
The system SHALL track mastery using exactly five distinct states (`notStarted`, `studied`, `helped`, `independent`, `verified`) and SHALL NOT merge hint-assisted answers into independent mastery (D-014).

#### Scenario: Learner answers after viewing hint
- **WHEN** a learner views an explanation before selecting the right option
- **THEN** the item transitions to `helped` rather than `independent`

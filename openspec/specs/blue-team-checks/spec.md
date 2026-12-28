# blue-team-checks Specification

## Purpose

TBD - created by archiving change add-blue-team-checks. Update Purpose after archive.

## Requirements

### Requirement: Every hostile sample is refused

Each checker of `guard` SHALL refuse every sample of its kind in the corpus.

#### Scenario: The corpus against the name check (hostile)
- **WHEN** each injection sample is given as a container name
- **THEN** each is refused

### Requirement: The static scan passes

`task check` SHALL run bandit on `src/seiaic-techlab` and fail on a finding of medium severity or more.

#### Scenario: A shell=True slips in (hostile)
- **WHEN** code calls subprocess with shell=True
- **THEN** `task check` fails

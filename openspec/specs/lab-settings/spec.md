# Lab settings

## Purpose

One place for the lab's settings of a machine, read the same way by Task, the shell scripts
and seiaic-techlab, with defaults that work when nothing was set.

## Requirements

### Requirement: Settings come from the shell, then .env, then .env.example

The lab SHALL take each setting from the shell's environment first, then from `.env`, then
from `.env.example`. `.env.example` is committed and SHALL hold no secret.

#### Scenario: Nothing set on this machine
- **WHEN** `.env` does not exist and the shell sets nothing
- **THEN** every setting has the value of `.env.example`

#### Scenario: A setting given in the shell
- **WHEN** `LAB_CONSOLE_MODE=password` is set in the shell and `.env` says `ssh`
- **THEN** the mode is `password`

### Requirement: .env is made from .env.example when missing

`seiaic-techlab config init` (and `task lab:up`) SHALL make `.env` as a copy of
`.env.example`, readable by its owner only, and SHALL never overwrite an existing `.env`.

#### Scenario: .env already exists
- **WHEN** `.env` exists with the member's own values
- **THEN** `config init` leaves it unchanged

### Requirement: A build sees settings that changed

`seiaic-techlab config stamp <file>` SHALL write the effective settings to the file only when
they changed, so a build that watches the file runs again when any setting changes, also a
setting given only in the shell.

#### Scenario: The mode changed in the shell only
- **WHEN** the console mode is given in the shell and differs from the last build's
- **THEN** the stamp file changes and the images are built again

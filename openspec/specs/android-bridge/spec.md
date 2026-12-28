# Android bridge

## Purpose

Commands on Android devices over ADB/TCP with the lab's own key, to loopback or private
addresses only, arguments quoted and output bounded.

## Requirements

### Requirement: Only devices on private networks

A device's address SHALL be loopback or private (RFC 1918, link-local excluded).

#### Scenario: A public address (hostile)
- **WHEN** `android info 8.8.8.8`
- **THEN** refused, no connection is made

### Requirement: Arguments are never a shell string

Arguments SHALL be quoted for the device's shell.

#### Scenario: Injected command (hostile)
- **WHEN** an argument `; reboot`
- **THEN** passed as one literal argument

## ADDED Requirements

### Requirement: Only listed devices reach HTTP

The web gate SHALL require a TLS client certificate signed by the device CA whose fingerprint is listed in `secrets/gate/devices`; without one, the handshake SHALL fail before any HTTP is read.

#### Scenario: A listed device
- **WHEN** a browser presents a listed device certificate
- **THEN** it gets the login page

#### Scenario: No certificate (hostile)
- **WHEN** a client connects without a certificate
- **THEN** the handshake fails and no page, version or error page is sent

#### Scenario: A revoked device (hostile)
- **WHEN** a device's line was removed from `secrets/gate/devices`
- **THEN** its next handshake fails

#### Scenario: A certificate from another CA (hostile)
- **WHEN** a client presents a certificate signed by the lab CA or self-signed
- **THEN** the handshake fails

### Requirement: The member proves a code

After the device, the gate SHALL require a TOTP code (RFC 6238); a code SHALL be accepted once, and five wrong codes SHALL lock the device's login for 15 minutes.

#### Scenario: A right code
- **WHEN** the member enters the current code
- **THEN** a session starts

#### Scenario: A replayed code (hostile)
- **WHEN** the same code is sent a second time
- **THEN** refused

#### Scenario: Guessing (hostile)
- **WHEN** six wrong codes are sent from one device
- **THEN** the sixth is refused without being checked, and the login stays locked for 15 minutes

### Requirement: The session cannot be driven from elsewhere

The session SHALL be a `__Host-` cookie, `Secure`, `HttpOnly`, `SameSite=Strict`, bound to the device's certificate; requests that change state SHALL carry the session's CSRF token and the gate's own `Origin`; every request SHALL name the gate in `Host`.

#### Scenario: A cookie from another device (hostile)
- **WHEN** a valid session cookie arrives over a handshake with another listed device
- **THEN** refused, and the session ends

#### Scenario: A foreign origin (hostile)
- **WHEN** a request that changes state comes with another `Origin` or without the CSRF token
- **THEN** 403

#### Scenario: DNS rebinding (hostile)
- **WHEN** a request names another host in `Host`
- **THEN** 421

### Requirement: The UI runs only its own scripts

Every answer SHALL carry a Content-Security-Policy without `unsafe-inline` or `unsafe-eval`, with `frame-ancestors 'none'`; the UI SHALL be built from Vue templates without JSX and SHALL load nothing from other origins.

#### Scenario: Injected markup (hostile)
- **WHEN** a machine's name in an answer is `<img src=x onerror=alert(1)>`
- **THEN** the UI shows it as text and no script runs

#### Scenario: JSX in the UI (hostile)
- **WHEN** a `.jsx` or `.tsx` file or a JSX plugin is added to the UI
- **THEN** `task check` fails

### Requirement: The gate binds where it is told

The web gate SHALL listen on `LAB_GATE_BIND` only; `0.0.0.0`, `::` and addresses that are neither the loopback nor a WireGuard address of the host SHALL be refused.

#### Scenario: Every address (hostile)
- **WHEN** `gate serve` is asked for `0.0.0.0`
- **THEN** refused before a socket opens

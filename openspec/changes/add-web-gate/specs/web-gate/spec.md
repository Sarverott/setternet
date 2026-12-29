## ADDED Requirements

### Requirement: Only listed devices reach HTTP

The web gate SHALL require a TLS client certificate signed by the device CA whose fingerprint is listed, not revoked, in the device registry; without one, the handshake SHALL fail before any HTTP is read.

#### Scenario: A listed device
- **WHEN** a browser presents a listed device certificate
- **THEN** it gets the login page

#### Scenario: No certificate (hostile)
- **WHEN** a client connects without a certificate
- **THEN** the handshake fails and no page, version or error page is sent

#### Scenario: A revoked device (hostile)
- **WHEN** a removed device presents its certificate
- **THEN** the handshake fails

#### Scenario: A certificate from another CA (hostile)
- **WHEN** a client presents a certificate signed by the lab CA or self-signed
- **THEN** the handshake fails

### Requirement: The member proves a password

After the device, the gate SHALL require the member's password, kept only as a scrypt hash; five wrong passwords SHALL lock the device's login for 15 minutes.

#### Scenario: The right password
- **WHEN** the member enters the password
- **THEN** a session starts

#### Scenario: Guessing (hostile)
- **WHEN** six wrong passwords are sent from one device
- **THEN** the sixth is refused without being checked, and the login stays locked for 15 minutes

#### Scenario: The password in logs (hostile)
- **WHEN** the gate's logs are searched for a password that was entered
- **THEN** it is not found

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

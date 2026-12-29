## ADDED Requirements

### Requirement: Only known users read and push

The git server SHALL refuse self-registration and SHALL require sign-in to view anything; the web installer SHALL never be served.

#### Scenario: A member pushes
- **WHEN** a user created by the admin pushes over SSH to `git.lab.internal:2222`
- **THEN** the push is accepted

#### Scenario: A stranger registers (hostile)
- **WHEN** someone opens the sign-up page or posts to it
- **THEN** registration is refused

#### Scenario: An anonymous clone (hostile)
- **WHEN** a clone over HTTPS has no credentials
- **THEN** it is refused

#### Scenario: The installer at first start (hostile)
- **WHEN** the first request after the container starts asks for `/install`
- **THEN** the installer is not served

### Requirement: The server does not reach out on its own

Migrations SHALL be refused from local, private and link-local addresses and from any domain not allowed; webhooks SHALL go only to listed lab names; avatars and assets SHALL NOT be fetched from the internet.

#### Scenario: A migration from the lab's inside (hostile)
- **WHEN** a user asks to migrate from `http://10.88.0.1/` or `http://169.254.169.254/`
- **THEN** it is refused

#### Scenario: A webhook to the outside (hostile)
- **WHEN** a webhook names a host outside the lab's names
- **THEN** it is refused or never delivered

### Requirement: Git over SSH gives no shell

Port 2222 SHALL serve git commands only.

#### Scenario: Asking for a shell (hostile)
- **WHEN** a client with a valid key asks port 2222 for an interactive shell or a command other than git's
- **THEN** it is refused

### Requirement: No secret lives in the repository

The server's configuration template SHALL contain no secret; secrets SHALL be generated in `secrets/` on the host and reach the server as Podman secrets.

#### Scenario: The template is searched (hostile)
- **WHEN** the template is scanned by the secret scanner and for `SECRET_KEY` or `INTERNAL_TOKEN` values
- **THEN** nothing is found

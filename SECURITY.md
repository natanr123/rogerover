# Security policy

## Reporting a vulnerability

[Report a vulnerability privately on GitHub](https://github.com/natanr123/rogerover/security/advisories/new). Keep sensitive details out of public issues and pull requests.

Include the RogerOver version or commit, operating system, client versions, whether the message was local or sent over SSH, and the smallest steps that reproduce the issue. Describe what you expected and what happened. Use test sessions and redact messages, names, paths and host addresses. Never attach private keys, tokens, live session identifiers or full configuration files.

## Scope

Reports are welcome for the skill instructions, installation steps, session discovery and messaging helpers. Examples include delivering a message to the wrong session, interpreting message text as a command, exposing credentials or changing Claude delivery settings without the user's choice.

RogerOver uses the permissions of the local user and any SSH accounts they configure. Review incoming messages before acting on them. Enabling automatic delivery in Claude applies to all peer senders for that profile. See [client requirements](README.md#what-each-client-needs) and [SSH setup](skills/rogerover/references/ssh.md).

## Supported versions

Security fixes target the latest release. Include your installed version in a report even if you cannot update immediately.

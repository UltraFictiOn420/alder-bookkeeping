# Security reporting

This is a local evaluation release. Use fictional records, a trusted encrypted workstation and a private database directory. Do not expose the WSGI server to a network. The local data, backups and TOTP seeds have no separate application-level encryption. Documents are signature-checked but not malware-scanned. There is no account recovery or centrally managed update channel.

Privately contact the maintainer who supplied your installation through an established secure channel. Include version, affected component, impact, minimal reproduction with synthetic data and relevant system versions. Do not post sensitive findings to a public issue. A public security contact must be established before publication.

On suspected compromise, stop the process, preserve the original, revoke access and follow the incident and recovery plan in docs/09-security.md. Do not rely on audit rows to establish integrity after a host compromise.

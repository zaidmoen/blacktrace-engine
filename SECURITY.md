# Security and data handling

BLACKTRACE v0.1 consumes bounded, local categorical evidence only. No network access, scanning, form submission, credential collection, or remote script execution is implemented. It is not an attack or takedown tool.

Never paste private information, credentials, untrusted executable files, or victim identifiers into a public repository. Evidence tokens should be categorical or non-reversible sanitized identifiers. Correlation is an investigative lead and must not be used to attribute an operator automatically.

A future collector should enforce authorized scope, egress deny-by-default, per-job sandbox isolation, explicit opt-in for passive public retrieval, SSRF protection, DNS/rebinding validation, resource limits, no real form submission, and retention/redaction controls. Do not execute unknown resources on the host. Do not use an in-process JavaScript VM as a production security boundary.

Report security issues privately to the repository maintainer.

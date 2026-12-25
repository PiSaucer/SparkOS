# Security Policy

## Reporting a Vulnerability

Please report security issues privately to the repository maintainer rather than opening a public issue containing exploit details. Include:

- Affected component or file path
- Steps to reproduce (using an isolated temporary `HOME` where possible)
- Impact assessment

## Security Principles

- Core learning features operate **100% offline** with no mandatory cloud account or telemetry.
- Never store passwords in profile JSON, logs, settings, or CLI arguments.
- Never execute helpers from a user-writable checkout as `root`.
- Never ship blanket passwordless `sudo` rules.
- Treat learner-generated code execution as unprivileged, not sandboxed (see [docs/execution-policy.md](docs/execution-policy.md)).

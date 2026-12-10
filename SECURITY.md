# Security Policy

## Reporting Vulnerabilities

If you discover a security vulnerability in NEXUS OS, please report it responsibly.

**DO NOT** open a public GitHub issue for security vulnerabilities.

Instead, please email security@nexus-os.dev with:

- Description of the vulnerability
- Steps to reproduce
- Potential impact
- Suggested fix (if any)

## Response Timeline

- **Acknowledgment**: Within 48 hours
- **Initial Assessment**: Within 1 week
- **Fix or Mitigation**: Within 2 weeks for critical issues

## Security Model

NEXUS OS implements the following security controls:

- OAuth2/OIDC authentication
- JWT-based session management
- Role-based access control (RBAC)
- Tool-level authorization with permission policies
- Agent-level permissions
- Risk-classified approval workflows (LOW → MEDIUM → HIGH → CRITICAL)
- Sandboxed code execution
- Full audit logging of all actions
- Prompt injection defenses
- Repository content treated as untrusted data
- Container and dependency scanning

## Security Architecture

See `docs/architecture/security-architecture.md` for detailed security design.

## Scope

The following are in scope:

- Authentication and authorization bypass
- Privilege escalation
- Code execution vulnerabilities
- Data exposure
- API security issues

## Out of Scope

- Denial of service attacks
- Social engineering
- Issues in third-party dependencies (report to upstream)

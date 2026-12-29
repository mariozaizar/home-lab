# Security Policy

The maintainers of `home-lab` take the security of this repository seriously.

## Reporting a Vulnerability

**Please do not report security vulnerabilities or accidentally exposed secrets via public GitHub issues, discussions, or pull requests.**

Please submit reports confidentially through GitHub's [Private Vulnerability Reporting](https://github.com/mariozaizar/home-lab/security/advisories/new):

1. Navigate to the **Security** tab of the repository on GitHub.
2. Select **Advisories** from the left-hand menu.
3. Click **Report a vulnerability** to open a private disclosure draft.

## Scope

### In Scope
- Accidentally exposed credentials, tokens, API keys, or PII in repository files or git history
- Unsafe defaults or dangerous misconfigurations in provided Docker Compose recipes
- HTML/script injection issues in `scripts/build_docs.py` or generated `docs/` pages
- Supply-chain or permission issues in repository GitHub Actions workflows

### Out of Scope
- Vulnerabilities in upstream third-party Docker images or self-hosted applications (please report those directly to their respective maintainers)

## Response Process

1. **Initial Acknowledgment**: Within **48 hours**.
2. **Investigation & Triage**: Within **5 business days**.
3. **Remediation**: Confirmed issues are resolved promptly, and exposed secrets (if any) are rotated and purged.

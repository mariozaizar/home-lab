# Contributing

Thank you for considering contributing to `home-lab`!

## Development Setup

1. Clone the repository and create a feature branch from `main`:
   ```bash
   git clone https://github.com/mariozaizar/home-lab.git
   cd home-lab
   git checkout -b feat/your-change
   ```
2. Add or edit a guide under `guides/<recipe>/`:
   ```text
   guides/
     <recipe>/
       <recipe>.md            # Required: guide with YAML frontmatter
       <recipe>.yaml          # Optional: Docker Compose file
       <recipe>.<alt>.yaml    # Optional: alternative Compose variant
       *.example.yaml         # Optional: sanitized config templates
       *.sh                   # Optional: helper scripts
   ```
3. Rebuild the static `docs/` site using Python 3 (standard library only, no external dependencies):
   ```bash
   python3 scripts/build_docs.py
   ```
4. Preview locally:
   ```bash
   python3 -m http.server -d docs 8000
   ```

### Frontmatter Format

```yaml
---
title: Service Name
category: Media & Books
summary: One-sentence description shown in the catalog table.
tags: docker, example, tag
---
```

- Do not duplicate the category name or Docker image provider in `tags`; `scripts/build_docs.py` adds both automatically.
- Keep Docker Compose files self-contained with plain, safe placeholder values (`change_me_*`, `your_*`, `./data`).

## Secret & Privacy Checklist

Before opening a pull request, verify that your changes contain **no**:

- Real passwords, API keys, VPN private keys, or session secrets
- Personal domains, DuckDNS URLs, email addresses, or private public IPs
- Hardware serial numbers, MAC addresses, or personal home directory paths

## Code of Conduct

This project adheres to the Contributor Covenant Code of Conduct. By participating, you are expected to uphold this code. Please review [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) for details.

## AI Contribution Policy

AI-assisted contributions are welcome when backed by human review, local verification, and human communication; unattended automated pull requests are not permitted. See [AI_POLICY.md](AI_POLICY.md) for details.

## Security Vulnerabilities

If you discover a potential security vulnerability or accidentally exposed secret, please do not open a public issue. Refer to our [Security Policy](SECURITY.md) for instructions on confidential disclosure.

## Submitting Pull Requests

1. Create a feature branch from `main`.
2. Keep PRs focused on a single guide, fix, or site improvement.
3. Run `python3 scripts/build_docs.py` and commit the updated files in `docs/` (CI verifies `docs/` is up to date on every PR).
4. Attach **before / after screenshots** when making visual or layout changes to `docs/`.
5. Follow the [Pull Request Template](.github/PULL_REQUEST_TEMPLATE.md).

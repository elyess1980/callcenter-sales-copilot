# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2026-12-27

### Added
- Initial public release
- Call center sales copilot (multi-agent)
- Product answers, customer history, follow-up email drafts, CRM notes
- Human-in-the-loop approval before any write action
- FastAPI with employee and reviewer API keys
- HMAC-signed webhooks
- Groq LLM integration
- Docker Compose deployment
- Windows start.bat / stop.bat scripts
- 22 tests and evaluation suite
- GitHub Actions CI (pytest)
- LICENSE, CONTRIBUTING, CODE_OF_CONDUCT, SECURITY

### Changed
- N/A

### Deprecated
- N/A

### Removed
- N/A

### Fixed
- N/A

### Security
- No write action without human approval (re-verified in code)
- HMAC-signed webhook verification
- API key authentication (no JWT)
- Secrets kept in `.env` (gitignored and docker-ignored)
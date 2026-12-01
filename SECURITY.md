# Security Policy

## Supported Versions

| Version | Supported          |
| ------- | ------------------ |
| 1.0.x   | :white_check_mark: |
| < 1.0   | :x:                |

## Reporting a Vulnerability

If you discover a security vulnerability in this project, please report it responsibly:

1. **Do NOT** open a public issue
2. Email the maintainer at: [security@tharoon.dev](mailto:security@tharoon.dev)
3. Include details about the vulnerability:
   - Description of the issue
   - Steps to reproduce
   - Potential impact
   - Suggested fix (if any)

We will acknowledge receipt within 48 hours and provide a timeline for fixing the issue.

## Security Features

### Backend Security

- **Security Headers**: Content Security Policy (CSP), HSTS, X-Frame-Options, X-Content-Type-Options, Referrer-Policy, Permissions-Policy, COOP, CORP
- **Rate Limiting**: Configurable rate limits (default: 100 requests/hour, 10 generate requests/minute)
- **Input Validation**: Prompt validation with length checks, suspicious pattern detection, and special character filtering
- **CORS Configuration**: Restricted to configured origins (localhost in development, production domains in production)
- **Proper Logging**: Structured logging with rotation, no sensitive data in logs
- **Request Size Limits**: JSON payload limited to 1MB, total request to 16MB
- **Error Handling**: Generic error messages to users, detailed logs for debugging

### Frontend Security

- **Content Security Policy**: Meta tag CSP matching backend headers
- **XSS Protection**: HTML sanitization for colored ASCII output (only allows safe `<span>` tags with color styles)
- **Secure Defaults**: No inline event handlers, no eval(), no dangerous DOM APIs

### Configuration Security

- **Environment Variables**: All secrets loaded from `.env` file (never committed)
- **Configuration Validation**: Startup warnings for insecure production configurations
- **Separate Configs**: Development, Production, and Testing configurations

## Secure Deployment Checklist

Before deploying to production, ensure:

- [ ] Set `FLASK_ENV=production`
- [ ] Generate and set a strong `SECRET_KEY`
- [ ] Set `FORCE_HTTPS=true`
- [ ] Configure `CORS_ORIGINS` with your production domain(s)
- [ ] Set `API_KEY_ENABLED=true` and provide a strong `API_KEY`
- [ ] Set `LOG_FILE` path for persistent logging
- [ ] Set appropriate `RATELIMIT_*` values for your traffic
- [ ] Configure AI service API tokens (`REPLICATE_API_TOKEN`, `HF_API_TOKEN`, etc.)
- [ ] Ensure `.env` file is NOT in version control
- [ ] Use a reverse proxy (nginx) with SSL termination
- [ ] Set up monitoring and alerting

## Security Headers Reference

| Header | Value | Purpose |
|--------|-------|---------|
| Content-Security-Policy | Restrictive policy allowing only necessary sources | Prevent XSS, data injection |
| Strict-Transport-Security | max-age=31536000; includeSubDomains; preload | Enforce HTTPS |
| X-Frame-Options | DENY | Prevent clickjacking |
| X-Content-Type-Options | nosniff | Prevent MIME sniffing |
| Referrer-Policy | strict-origin-when-cross-origin | Control referrer information |
| Permissions-Policy | Disables all browser features | Restrict browser APIs |
| Cross-Origin-Opener-Policy | same-origin | Isolate browsing context |
| Cross-Origin-Resource-Policy | same-origin | Control resource loading |

## Known Limitations

1. **No Authentication by Default**: The API is open by default. Enable `API_KEY_ENABLED` for production.
2. **Rate Limiting Uses Memory**: Default storage is in-memory. Use Redis for distributed deployments.
3. **Content Moderation**: Basic pattern matching only. Integrate with a proper content moderation service for production.
4. **Single Server**: No distributed session/rate limit support without external storage.

## Dependency Security

- Dependencies are pinned to specific versions in `requirements.txt`
- Regularly run `pip-audit` or `safety check` to scan for vulnerabilities
- Update dependencies when security patches are released

## Security Testing

Run security checks:
```bash
# Install security tools
pip install pip-audit safety bandit

# Scan dependencies
pip-audit
safety check

# Static analysis
bandit -r backend/
```

## Contact

For security concerns, contact: [security@tharoon.dev](mailto:security@tharoon.dev)
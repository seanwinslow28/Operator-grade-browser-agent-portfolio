# Security Configuration Guide

## ⚠️ IMPORTANT: Protecting Your Credentials

This project uses various API keys and secrets for functionality. **NEVER commit real credentials to version control.**

### Required Actions Before First Commit

1. **Copy `.env.example` to `.env`:**
   ```bash
   cp .env.example .env
   ```

2. **Add your real API keys to `.env` (this file is git-ignored)**

3. **NEVER add real credentials to:**
   - Any file that gets committed
   - Git configuration files
   - Source code files
   - Documentation

### Environment Variables

The following sensitive values should only exist in your local `.env` file:

- `LANGFUSE_PUBLIC_KEY` / `LANGFUSE_SECRET_KEY` - Observability platform keys
- `OPENAI_API_KEY` - OpenAI API access
- `ANTHROPIC_API_KEY` - Anthropic API access
- `GEMINI_API_KEY` - Google Gemini API access
- `GITHUB_TOKEN` - GitHub personal access token
- `WEBUI_JWT_SECRET` - JWT signing secret for Web UI
- `DB_PASSWORD` - Database password

### Git Configuration

**Use HTTPS without tokens or SSH for git operations:**

```bash
# HTTPS (will prompt for credentials)
git remote set-url origin https://github.com/username/repo.git

# SSH (recommended)
git remote set-url origin git@github.com:username/repo.git
```

**Never use URLs with embedded tokens like:**
```
https://username:token@github.com/username/repo.git  # DON'T DO THIS
```

### Checking for Exposed Secrets

Before committing, always check:

```bash
# Check what will be committed
git status
git diff --staged

# Verify .env is ignored
git check-ignore .env

# Run secret detection
detect-secrets scan --baseline .secrets.baseline .
```

### If You Accidentally Commit Secrets

1. **Immediately revoke/rotate the exposed credentials**
2. Remove the secrets from history:
   ```bash
   git filter-branch --force --index-filter \
     "git rm --cached --ignore-unmatch .env" \
     --prune-empty --tag-name-filter cat -- --all
   ```
3. Force push to remote (coordinate with team)
4. All team members must re-clone the repository

### Demo/Test Credentials

The following files contain intentional demo/test credentials that are safe to commit:
- `docker-compose.yml` - Default "changeme" passwords (for local dev only)
- `test_webui_auth.py` - Test password "testpass123"
- PowerShell test scripts - "dev-secret-change-me" JWT secrets
- `src/operator_ops/webui/users.yaml` - Hashed demo passwords

These are clearly marked as test/demo values and should not be used in production.

### Security Best Practices

1. **Use a password manager** for storing API keys
2. **Enable 2FA** on all service accounts
3. **Rotate keys regularly**
4. **Use environment-specific keys** (dev/staging/prod)
5. **Implement least-privilege access**
6. **Audit access logs regularly**

### Reporting Security Issues

If you discover a security vulnerability, please report it privately to the maintainers rather than opening a public issue.

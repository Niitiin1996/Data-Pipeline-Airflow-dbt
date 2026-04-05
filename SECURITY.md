# Security Setup Guide

This document outlines the security measures to take before pushing this project to GitHub.

## 📋 Checklist

- [x] Created `.gitignore` to exclude sensitive files
- [x] Created `.env.example` template for environment variables
- [x] Updated `docker-compose.yaml` to use environment variables
- [x] Refactored `elt_script.py` to load credentials from environment
- [ ] Created `.env` file (DO NOT COMMIT)
- [ ] Generated secure Airflow FERNET_KEY and SECRET_KEY
- [ ] Created `custom_postgres/profiles.yml` (DO NOT COMMIT)
- [ ] Reviewed all Python files for hardcoded secrets
- [ ] Before first push, validate all changes are ignored

## 🔐 Before You Push to GitHub

### 1. Create `.env` File (Local Only)

Copy `.env.example` to `.env` and fill with **real, secure values**:

```bash
cp .env.example .env
# Edit .env with your actual credentials
```

**Never commit `.env` to Git!**

### 2. Create dbt Profile (Local Only)

Copy the example profile:

```bash
cp custom_postgres/profiles.yml.example custom_postgres/profiles.yml
# Edit profiles.yml with your database credentials
```

**Never commit `custom_postgres/profiles.yml` to Git!**

### 3. Generate Secure Keys for Airflow

If deploying to production, generate new keys instead of using defaults:

```bash
# Generate FERNET_KEY
python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"

# Generate SECRET_KEY
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

Update `.env` with these values.

### 4. Update Airflow User Password

In `docker-compose.yaml`, there's still a hardcoded default user password in the init command:
```yaml
airflow users create --username airflow --password password ...
```

In production, use environment variables or secrets management service.

### 5. Verify `.gitignore` Coverage

Before committing, verify sensitive files are ignored:

```bash
# Check what would be committed
git status

# Verify ignored files
git check-ignore -v .env
git check-ignore -v custom_postgres/profiles.yml
git check-ignore -v logs/
```

### 6. Clean History (If Already Committed Secrets)

If you accidentally committed secrets, remove them from history:

```bash
# Using git-filter-branch or BFG Repo-Cleaner
git filter-branch --force --index-filter \
  'git rm --cached --ignore-unmatch .env docker-compose.override.yml' \
  --prune-empty --tag-name-filter cat -- --all

# Force push (be careful!)
git push origin --force --all
```

Then notify GitHub to expire cached data.

## 📁 Files Structure After Setup

```
project-root/
├── .env                          # ❌ NO COMMIT (in .gitignore)
├── .env.example                  # ✅ COMMIT (template only)
├── .gitignore                     # ✅ COMMIT
├── docker-compose.yaml            # ✅ COMMIT (uses ${ENV_VAR})
│
├── custom_postgres/
│   ├── profiles.yml               # ❌ NO COMMIT (in .gitignore)
│   ├── profiles.yml.example       # ✅ COMMIT (template only)
│   └── ...
│
├── elt/
│   ├── elt_script.py              # ✅ COMMIT (loads from env)
│   └── ...
│
└── airflow/
    └── ...
```

## 🔑 Environment Variables Used

See `.env.example` for all variables. Key ones:

- `SOURCE_DB_PASSWORD` - Source database password
- `DESTINATION_DB_PASSWORD` - dbt target database password
- `AIRFLOW_DB_PASSWORD` - Airflow metadata database password
- `AIRFLOW_CORE_FERNET_KEY` - Airflow encryption key (generate new one)
- `AIRFLOW_WEBSERVER_SECRET_KEY` - Airflow web server key (generate new one)

## 🐳 Running with `.env`

Docker Compose automatically loads `.env` from the project directory:

```bash
docker compose up
```

Python scripts load using `python-dotenv`:

```python
from dotenv import load_dotenv
import os

load_dotenv()
password = os.getenv('SOURCE_DB_PASSWORD')
```

## 🛡️ Additional Recommendations

1. **Use GitHub Secrets for CI/CD**: If you have GitHub Actions, store secrets there
2. **Enable Branch Protection**: Require pull requests and reviews
3. **Use CODEOWNERS**: Require approval from specific users for security files
4. **Enable Vulnerability Scanning**: GitHub's security tab + Dependabot
5. **Commit `.env.example` but NOT `.env`**: Document required variables
6. **Rotate Keys Regularly**: Especially in production
7. **Use AWS Secrets Manager/Azure KeyVault**: For production deployments

## ✅ Final Pre-Push Checklist

```bash
# Verify .env is NOT tracked
git status | grep ".env"  # Should show nothing

# Verify profiles.yml is NOT tracked
git status | grep "profiles.yml"  # Should show only profiles.yml.example

# Verify no passwords in staged files
git diff --cached | grep -i password  # Should show nothing

# List what will be committed
git diff --cached --name-only

# If all looks good:
git push origin main
```

---

**Never push `.env`, `profiles.yml`, or any hardcoded secrets to GitHub!**

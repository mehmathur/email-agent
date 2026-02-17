# GitHub Publishing Guide

Complete guide to publish your Email Agent to GitHub as a public project.

## Pre-Publication Checklist

✅ **Security**
- [ ] `.env` file is NOT in the repo (only `.env.example` with placeholders)
- [ ] `config/credentials.json` is in `.gitignore`
- [ ] `config/token.pickle` is in `.gitignore`
- [ ] No hardcoded API tokens in any Python files
- [ ] No real user paths in scripts
- [ ] `.gitignore` prevents sensitive data

✅ **Documentation**
- [ ] README.md has complete setup instructions
- [ ] QUICKSTART.md provides 5-minute start
- [ ] LICENSE file included
- [ ] Code comments are clear

✅ **Code Quality**
- [ ] All imports work correctly
- [ ] No debug print statements (except in user-facing messages)
- [ ] No hardcoded test data
- [ ] Scripts are executable

## Step 1: Initialize Git Repository

```bash
cd /Users/mehulmathur/EmailAgent-Public

# Initialize git
git init

# Add the GitHub remote
git remote add origin https://github.com/yourusername/email-agent.git

# Verify remote
git remote -v
```

## Step 2: Configure Git

```bash
git config user.email "your-email@example.com"
git config user.name "Your Name"
```

## Step 3: Create .github Directory (Optional but Recommended)

```bash
mkdir -p .github/workflows
```

Create `.github/workflows/python-test.yml`:
```yaml
name: Python Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    strategy:
      matrix:
        python-version: ['3.8', '3.9', '3.10', '3.11']
    
    steps:
    - uses: actions/checkout@v3
    - name: Set up Python
      uses: actions/setup-python@v4
      with:
        python-version: ${{ matrix.python-version }}
    - name: Install dependencies
      run: |
        python -m pip install --upgrade pip
        pip install -r requirements.txt
    - name: Check imports
      run: |
        python3 -c "import sys; sys.path.insert(0, 'src'); from agent import EmailAgent; print('✓ All imports OK')"
```

## Step 4: Add All Files

```bash
# Check what will be added
git status

# Add everything
git add .

# Verify
git status
```

## Step 5: Initial Commit

```bash
git commit -m "Initial commit: Email Agent

- Automated email sync from Gmail to Notion and Google Sheets
- Intelligent categorization (Case Studies, AI Learning, etc.)
- Scheduled sync via cron or LaunchAgent
- Full documentation and setup guides"
```

## Step 6: Push to GitHub

### First Time Setup (New Repository)

1. Go to [GitHub](https://github.com/new)
2. Create new repository:
   - Name: `email-agent`
   - Description: `Automated email sync from Gmail to Notion and Google Sheets`
   - **Public** (not private)
   - DO NOT initialize with README (you already have one)
   - DO NOT add .gitignore (you have one)
   - DO NOT add license (you have one)

3. Push to GitHub:
   ```bash
   git branch -M main
   git push -u origin main
   ```

### Already Has Remote Repository

```bash
git push -u origin main
```

## Step 7: Verify on GitHub

1. Go to `https://github.com/yourusername/email-agent`
2. Verify:
   - [ ] All files are there
   - [ ] No `.env` file (security ✓)
   - [ ] No `config/credentials.json` (security ✓)
   - [ ] README.md displays correctly
   - [ ] LICENSE shows as MIT

## Step 8: Add GitHub Topics (Optional)

Go to your repo → About (gear icon) → Topics:
- `python`
- `gmail`
- `notion`
- `google-sheets`
- `automation`
- `email-sync`
- `productivity`

## Step 9: Create GitHub Release (Optional)

```bash
git tag -a v1.0.0 -m "Initial release"
git push origin v1.0.0
```

Go to GitHub → Releases → Create from v1.0.0

## Step 10: Share & Promote

- Add to GitHub profile `README.md`
- Share on social media
- Add to portfolio
- Consider adding to Awesome lists

## Ongoing Maintenance

### Updating the Repo

```bash
# Make changes
# Test locally
git add .
git commit -m "Description of changes"
git push origin main
```

### Create New Features

```bash
git checkout -b feature/feature-name
# Make changes
git add .
git commit -m "Add feature description"
git push -u origin feature/feature-name
# Create Pull Request on GitHub
```

## Important: Keep Secrets Safe

**NEVER push to public repo:**
- `.env` with real values
- `config/credentials.json`
- `config/token.pickle`
- Any file with API tokens or credentials

These are already in `.gitignore` — just verify before each push:

```bash
git status
# Should NOT show any .env or credentials files
```

## Making it Private Later (If Needed)

1. Go to GitHub repo → Settings → Danger Zone
2. Click "Make private"
3. Or delete and start fresh

## Example Commands Reference

```bash
# Check staged changes before commit
git diff --cached

# See all commits
git log --oneline

# Change last commit message
git commit --amend -m "New message"

# Remove file from git history (WARNING: careful with secrets)
git rm --cached filename
git commit -m "Remove filename"

# View what's committed vs not
git status

# See what will be pushed
git log origin/main..HEAD

# Undo last commit (keep changes)
git reset --soft HEAD~1

# Clone your own repo to test
git clone https://github.com/yourusername/email-agent.git test-clone
cd test-clone
pip install -r requirements.txt
python src/agent.py
```

## Security Verification Checklist

Before pushing to public GitHub:

```bash
# Check for secrets
grep -r "ntn_" . --exclude-dir=.git
grep -r "AKIA" . --exclude-dir=.git
grep -r "password" . --exclude-dir=.git
grep "/Users/mehulmathur" src/*.py
grep "/Users/mehulmathur" *.py

# Should return NO results
```

## Success Indicators

✅ GitHub shows green "Code" tab
✅ README renders without errors
✅ No warnings about missing files
✅ `.gitignore` is active (no sensitive files visible)
✅ LICENSE badge appears
✅ All documentation is clear and complete

---

**Your project is now public and ready for the world!** 🚀

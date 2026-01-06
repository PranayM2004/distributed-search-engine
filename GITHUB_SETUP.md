# GitHub Setup Instructions

Follow these steps to push this project to GitHub:

## Step 1: Create Repository on GitHub

1. Go to https://github.com/new
2. Repository name: `distributed-search-engine` (or your preferred name)
3. Choose Public or Private
4. **DO NOT** check "Initialize with README" (we already have files)
5. Click "Create repository"

## Step 2: Run These Commands

Open PowerShell or Git Bash in your project directory and run:

```bash
# Initialize git repository (if not already initialized)
git init

# Add all files
git add .

# Create initial commit
git commit -m "Initial commit: Distributed Search Engine Platform"

# Add your GitHub repository as remote (replace YOUR_USERNAME with your GitHub username)
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO_NAME.git

# Or if using SSH (if you have SSH keys set up):
# git remote add origin git@github.com:YOUR_USERNAME/YOUR_REPO_NAME.git

# Push to GitHub
git branch -M main
git push -u origin main
```

## Alternative: Using GitHub CLI

If you have GitHub CLI installed:

```bash
# Initialize and push in one command
gh repo create distributed-search-engine --public --source=. --remote=origin --push
```

## Troubleshooting

**If you get authentication errors:**
- Use GitHub Personal Access Token instead of password
- Or set up SSH keys: https://docs.github.com/en/authentication/connecting-to-github-with-ssh

**If you need to update the remote URL:**
```bash
git remote set-url origin https://github.com/YOUR_USERNAME/YOUR_REPO_NAME.git
```

**If you need to force push (be careful!):**
```bash
git push -u origin main --force
```

## After Pushing

1. Go to your repository on GitHub
2. Verify all files are there
3. Consider adding topics/tags: `search-engine`, `microservices`, `kubernetes`, `python`, `java`, `cpp`
4. Update the repository description if needed


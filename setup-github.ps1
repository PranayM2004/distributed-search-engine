# PowerShell script to set up and push to GitHub
# Usage: .\setup-github.ps1 -GitHubUsername "yourusername" -RepoName "distributed-search-engine"

param(
    [Parameter(Mandatory=$true)]
    [string]$GitHubUsername,
    
    [Parameter(Mandatory=$true)]
    [string]$RepoName
)

Write-Host "Setting up Git repository and pushing to GitHub..." -ForegroundColor Green

# Check if git is installed
try {
    $gitVersion = git --version
    Write-Host "Git found: $gitVersion" -ForegroundColor Green
} catch {
    Write-Host "Error: Git is not installed. Please install Git first." -ForegroundColor Red
    exit 1
}

# Initialize git if not already initialized
if (-not (Test-Path .git)) {
    Write-Host "Initializing git repository..." -ForegroundColor Yellow
    git init
} else {
    Write-Host "Git repository already initialized" -ForegroundColor Green
}

# Add all files
Write-Host "Adding all files..." -ForegroundColor Yellow
git add .

# Check if there are changes to commit
$status = git status --porcelain
if ($status) {
    Write-Host "Creating initial commit..." -ForegroundColor Yellow
    git commit -m "Initial commit: Distributed Search Engine Platform"
} else {
    Write-Host "No changes to commit" -ForegroundColor Yellow
}

# Set branch to main
Write-Host "Setting branch to main..." -ForegroundColor Yellow
git branch -M main

# Check if remote already exists
$remoteExists = git remote | Select-String -Pattern "origin"
if ($remoteExists) {
    Write-Host "Remote 'origin' already exists. Updating URL..." -ForegroundColor Yellow
    git remote set-url origin "https://github.com/$GitHubUsername/$RepoName.git"
} else {
    Write-Host "Adding remote repository..." -ForegroundColor Yellow
    git remote add origin "https://github.com/$GitHubUsername/$RepoName.git"
}

# Push to GitHub
Write-Host "Pushing to GitHub..." -ForegroundColor Yellow
Write-Host "Repository URL: https://github.com/$GitHubUsername/$RepoName.git" -ForegroundColor Cyan
Write-Host ""
Write-Host "IMPORTANT: Make sure you've created the repository on GitHub first!" -ForegroundColor Yellow
Write-Host "Create it at: https://github.com/new" -ForegroundColor Yellow
Write-Host ""
$continue = Read-Host "Have you created the repository on GitHub? (y/n)"

if ($continue -eq "y" -or $continue -eq "Y") {
    try {
        git push -u origin main
        Write-Host ""
        Write-Host "Success! Your code has been pushed to GitHub!" -ForegroundColor Green
        Write-Host "Repository: https://github.com/$GitHubUsername/$RepoName" -ForegroundColor Cyan
    } catch {
        Write-Host ""
        Write-Host "Error pushing to GitHub. You may need to:" -ForegroundColor Red
        Write-Host "1. Create the repository on GitHub first" -ForegroundColor Yellow
        Write-Host "2. Set up authentication (Personal Access Token or SSH)" -ForegroundColor Yellow
        Write-Host "3. Verify the repository name is correct" -ForegroundColor Yellow
    }
} else {
    Write-Host "Skipping push. Run this script again after creating the repository." -ForegroundColor Yellow
}


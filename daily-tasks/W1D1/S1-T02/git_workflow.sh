#!/usr/bin/env bash
# Run these commands from the repository root. Replace the remote URL first.
set -e
git config --global user.name "Your Name"
git config --global user.email "you@example.com"
git init
printf "# Sprint 1 practice\n" > README.md
printf ".venv/\n__pycache__/\n*.pyc\n.env\n" > .gitignore
git add README.md .gitignore
git commit -m "Initialize practice repository"
git branch -M main
# Create the empty GitHub repository in GitHub, then:
# git remote add origin https://github.com/USERNAME/REPOSITORY.git
# git push -u origin main
git switch -c feature/repo-setup
printf "\nFeature branch workflow practiced.\n" >> README.md
git add README.md
git commit -m "Add feature branch practice note"
# Push branch, open and merge a Pull Request in GitHub UI:
# git push -u origin feature/repo-setup
# After PR merge:
# git switch main && git pull && git branch -d feature/repo-setup

# Git workflow commands
```bash
git --version
git config --global user.name "Your Name"
git config --global user.email "you@example.com"
mkdir sprint1-practice && cd sprint1-practice
git init
echo "# Sprint 1 Practice" > README.md
printf "__pycache__/\n.venv/\n.env\n" > .gitignore
git add README.md .gitignore
git commit -m "Initialize practice repository"
git branch -M main
git remote add origin <YOUR_GITHUB_REPOSITORY_URL>
git push -u origin main
git clone <YOUR_GITHUB_REPOSITORY_URL>
git switch -c feature/add-notes
echo "Git workflow practice" > notes.md
git add notes.md && git commit -m "Add Git workflow notes"
git push -u origin feature/add-notes
# Open a Pull Request on GitHub, merge it, then:
git switch main
git pull
git branch -d feature/add-notes
```
Replace placeholders with your own GitHub URL and identity. Never commit passwords or tokens.

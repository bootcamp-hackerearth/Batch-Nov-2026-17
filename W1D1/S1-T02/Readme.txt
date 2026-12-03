# S1-T02: Git and GitHub Fundamentals

## 1. Git Configuration

Configured Git username and email to identify commits.

```bash
git config --global user.name "Lakshminarayanan"
git config --global user.email "lakshminarayananm30@gmail.com"
git config --global --list
```

## 2. Repository Initialization

Created a project directory and initialized a Git repository.

```bash
mkdir Git-Practice
cd Git-Practice
git init
```

## 3. README and .gitignore

Created README.md for project documentation and .gitignore to exclude unnecessary files.

```bash
New-Item README.md
New-Item .gitignore
```

## 4. Check Repository Status

Checked the current changes in the working directory.

```bash
git status
```

## 5. Staging and Committing

Added project files to the staging area and committed the changes.

```bash
git add .
git status
git commit -m "Initial commit"
```

## 6. Create GitHub Repository and Connect Remote

Created a repository on GitHub and connected it to the local repository.

```bash
git remote add origin <repository-url>
git remote -v
git branch -M main
```

## 7. Push Code to GitHub

Uploaded the local main branch to GitHub.

```bash
git push -u origin main
```

## 8. Clone Repository

Created a local copy of the remote GitHub repository.

```bash
git clone <repository-url>
```

## 9. Create and Switch Feature Branch

Created a separate feature branch to work without modifying the main branch.

```bash
git branch
git switch -c feature/git-practice
```

## 10. Make Changes and Push Feature Branch

Added changes, committed them and uploaded the feature branch to GitHub.

```bash
git add .
git commit -m "Add Git practice changes"
git push -u origin feature/git-practice
```

## 11. Pull Request and Merge

Created a Pull Request on GitHub to merge the feature branch into the main branch.

- Opened the GitHub repository.
- Selected Compare & Pull Request.
- Created a Pull Request.
- Reviewed the changes.
- Merged the Pull Request.
- Deleted the feature branch after merging.

## 12. Additional Git Commands

```bash
git fetch origin
git pull origin main
git log --oneline
git branch -a
git switch main
git branch -d feature/git-practice
```
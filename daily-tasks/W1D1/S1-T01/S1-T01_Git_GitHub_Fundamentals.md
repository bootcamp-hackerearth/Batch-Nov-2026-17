# W1D1 – Git & GitHub Fundamentals (S1-T01)

## 1. What it means
**Git** is a version-control system. It records changes to files so a developer can compare versions, restore earlier work and work safely on a feature. **GitHub** hosts Git repositories online and adds collaboration features such as pull requests, reviews and issue tracking.

## 2. Important terms
- **Repository:** project folder tracked by Git.
- **Working tree:** files currently being edited.
- **Staging area:** selected changes prepared for a commit.
- **Commit:** a saved snapshot with a message.
- **Branch:** an independent line of work.
- **Remote:** a repository hosted elsewhere, commonly on GitHub.
- **Pull request:** a request to review and merge a branch.
- **.gitignore:** patterns for files Git should not track, such as `.env`, virtual environments and cache folders.

## 3. Common workflow
```bash
git status
git switch -c feature/reading-validation
git add .
git commit -m "Add reading validation"
git push -u origin feature/reading-validation
```
After pushing, open a pull request, review the diff, merge it and update the local main branch.

## 4. MFG-CP-05 example
Use a separate branch for sensor validation or threshold detection. Commit only related files so reviewers can understand the change. Never commit real database passwords or `.env` files.

## 5. Quick revision
Git tracks history; GitHub hosts and collaborates; branches isolate work; commits explain changes; pull requests support review; `.gitignore` protects local-only files.

# S1-T01 — Git & GitHub Fundamentals

**Name:** Sriharinni  
**POD:** 17  
**Project:** MFG-CP-05 — Predictive Maintenance and Condition Monitoring  
**Sprint:** 1  
**Day:** W1D1  
**Task ID:** S1-T01  
**Branch:** sriharinni_day1-git-github

## 1. What is version control?

Version control is a system that tracks changes made to project files. It helps developers maintain previous versions, identify changes and collaborate without losing existing work.

## 2. What is Git?

Git is a distributed version control system. It allows developers to create branches, track changes, make commits and maintain project history locally.

## 3. What is GitHub?

GitHub is an online platform that hosts Git repositories. It allows developers to share code, collaborate, review changes through pull requests and maintain a common project repository.

## 4. Important Git concepts

- Repository: Stores project files and version history.
- Branch: An independent line of development.
- Commit: A recorded snapshot of staged changes.
- Staging area: Prepares changes before committing.
- Remote: A reference to an external repository.
- Merge: Combines development histories.
- Pull request: Requests review and integration of changes.
- README.md: Explains the project.
- .gitignore: Specifies untracked files that Git should ignore.

## 5. Important Git commands

| Command | Purpose |
|---|---|
| git clone | Copy a remote repository |
| git status | Check the working directory |
| git branch | List branches |
| git switch -c | Create and switch to a branch |
| git switch | Switch between branches |
| git add | Stage changes |
| git commit | Record staged changes |
| git push | Publish local changes |
| git fetch | Download remote information |
| git pull | Fetch and integrate remote changes |
| git merge | Integrate branch histories |
| git log | View commit history |

## 6. Basic Git workflow

1. Clone the repository.
2. Create a working branch.
3. Create or modify files.
4. Check the changes using git status.
5. Stage the required files using git add.
6. Commit the changes with a meaningful message.
7. Push the branch to GitHub.
8. Request review and merge after approval.

## 7. Application in MFG-CP-05

Our predictive maintenance project involves multiple developers working on different components.

Git branches allow each member to develop their assigned components independently. Git commits help track individual contributions. GitHub pull requests support code review and integration into the common POD branch.

For example, during S1-T03, the repository structure and project README can be developed on a separate project feature branch. After verification and approval, the changes can be integrated into the common POD branch.

## 8. Personal branching workflow

My personal Sprint 1 branch is `sriharinni_sprint1`.

My Day 1 working branch is `sriharinni_day1-git-github`.

I will complete the two individual Day 1 tasks on the daily branch and integrate the completed work into my personal Sprint 1 branch after approval.

Collaborative project contributions will be maintained separately.

## 9. Doubts and discussion

- Should the feature/ prefix be used only for collaborative project tasks?
- Should individual learning branches be merged into the common POD branch or maintained separately?

Discussion status: Pending confirmation from POD or trainer.

## 10. Key learning summary

1. Git tracks file changes and maintains version history.
2. GitHub supports online collaboration and code review.
3. Branches allow independent development.
4. Commits record meaningful changes.
5. Pull requests and merges support controlled project integration.
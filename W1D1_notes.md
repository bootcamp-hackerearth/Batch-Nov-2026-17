Git Quick Notes

Core ideas

Git saves every version of your files, so you can undo mistakes and work in a team.
Commit = a snapshot of the whole project (not just changes).
Three areas: Working Directory → (git add) → Staging Area → (git commit) → Repository
HEAD = where you are now (usually the latest commit).

One-time setup

git config --global user.name "Your Full Name"
git config --global user.email "your.email@ust.com"

Daily workflow

git status
git add file
git status
git commit -m "type: message"
git log --oneline

Command	Use

git init	start a repo (once, at project root)
git diff	see unstaged changes
git diff --staged	see staged changes

The three areas

Working Directory --git add--> Staging Area --git commit--> Repository (.git)
   (you edit)                  (ready to save)               (saved forever)

Command	              What it does
git init	          starts a repo (run once, at the project root)
git status	          shows what's going on (use it all the time)
git add file	      moves a file to staging
git add .	          stages everything (check git status first!)
git commit -m         "message"	saves staged changes
git log --oneline	  shows short history
git show <hash>	      shows one commit's details
git diff	          shows changes not yet staged
git diff --staged	  shows changes already staged
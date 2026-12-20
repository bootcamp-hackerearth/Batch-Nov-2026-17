# Git / GitHub evidence checklist

This ZIP contains the source and Agile artifacts, not a fabricated remote repository history. Use your actual Pod 17 repository to create and capture the evidence below.

```powershell
git status
git switch -c feature/mfg-cp-05-sprint1-sprint2
git add app tests docs README.md requirements.txt .env.example migrations postman sql_assessment database
git commit -m "Integrate revised MFG-CP-05 Sprint 1 CLI and Sprint 2 Flask MySQL API"
git push -u origin feature/mfg-cp-05-sprint1-sprint2
```

Create a Pull Request against the team's agreed base branch. Include the test output, Postman run evidence, SQL row-count screenshot and a short explanation of F-01 to F-07. Ask a teammate to review the PR and capture the review/approval.

## Evidence to capture

- Repository URL and branch name.
- Meaningful commits (configuration, rules, API, database/migrations, tests/docs).
- Pull Request URL, review comments and approval.
- Project-board screenshot with user stories and acceptance criteria; use `PROJECT_BOARD.csv` as the local checklist.
- Sprint 1 carry-over record (`SPRINT1_CARRY_OVER.md`).
- Stand-up / team contribution evidence and the 10-minute demo.

Do not claim a push, PR, review, team contribution or project-board update until it actually exists in the team's GitHub/work-management system.

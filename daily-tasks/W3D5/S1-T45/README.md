# W3D5 – S1-T45: Testing with pytest & Sprint 1 Project Completion

## Task
Write pytest unit tests for every function finished this sprint; all tests green before External Review #1

## User story
As a trainee developer, I want to implement the project work for Testing with pytest & Sprint 1 Project Completion inside MFG-CP-05 (Predictive maintenance & condition monitoring) so that the day’s learning becomes part of a realistic end-to-end manufacturing maintenance & asset management application.

## Work done
- Implemented the project change assigned to this backlog item.
- Kept the change aligned with the MFG-CP-05 module and its existing structure.
- The integrated application and test suite are kept in the project folder created under `W1D1/S1-T03`.

## Implementation task
Write pytest unit tests for every function finished this sprint; all tests green before External Review #1

## Acceptance / evidence
MFG-CP-05 runs successfully and tests pass after the change; only the planned scope is implemented; branch is pushed; the new flow is testable; the trainee can explain how today’s project work supports the overall reliability engineer, maintenance planner, or plant management journey. Checkpoint: Sprint 1 checkpoint: 8 functional requirements implemented in Python with pytest green. Milestone: External Review #1 (Viva + Coding).

## Learning outcome
Learn how the same concept is applied in a real project, how one day’s work connects to earlier and later tasks, and how to deliver in a professional sprint-based manner.

## Implementation reference
Extend the MFG-CP-05 project based on the Project Task column of this workbook. Keep the implementation aligned to the correct layer (core Python module or CLI) and test the integration point after coding.


## Verification
The completed project test suite was run with:

```bash
python -m pytest -q
```

**Result:** 49 tests passed. The suite covers ingestion, validation, feature math, threshold rules, anomaly training/scoring, sensor health, false-alarm budgets, work orders, evaluation and storage.

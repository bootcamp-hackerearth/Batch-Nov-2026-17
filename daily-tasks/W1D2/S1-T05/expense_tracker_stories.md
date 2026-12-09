# Five CLI expense tracker user stories

1. **Add expense** — As a user, I want to record an expense with amount, date and category.
   Acceptance: amount must be positive; required fields cannot be blank; saved expense receives an ID.
2. **List expenses** — As a user, I want to view all expenses.
   Acceptance: show ID, date, category and amount; empty list shows a helpful message.
3. **Filter by category** — As a user, I want to see expenses in one category.
   Acceptance: category comparison is case-insensitive; no match returns an empty result.
4. **Update expense** — As a user, I want to correct an expense.
   Acceptance: existing ID is required; invalid amount is rejected; other records remain unchanged.
5. **Delete expense** — As a user, I want to remove an incorrect expense.
   Acceptance: only the selected ID is deleted; unknown IDs return a clear message.

## Scrum board
Columns: Backlog → To Do → Doing → Done.
Daily stand-up: yesterday's work, today's plan, blockers.
Retrospective: one thing to keep, one thing to improve, one action owner.

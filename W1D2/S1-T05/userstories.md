# CLI Expense Tracker – User Stories

## User Story 1: Add an Expense

**User Story:**

As a user, I want to add an expense with an amount, category, date, and description so that I can record my daily spending.

**Acceptance Criteria:**

1. The user should be able to enter an expense amount.
2. The user should select or enter an expense category.
3. The user should provide an expense date.
4. The user should be able to add an optional description.
5. The system should reject invalid or negative amounts.
6. The expense should be saved successfully.

## User Story 2: View All Expenses

**User Story:**

As a user, I want to view all my recorded expenses so that I can track my spending history.

**Acceptance Criteria:**

1. The system should display all saved expenses.
2. Each expense should show its amount, category, date, and description.
3. Expenses should be displayed in a readable format.
4. If there are no expenses, the system should display an appropriate message.

## User Story 3: Update an Expense

**User Story:**

As a user, I want to update an existing expense so that I can correct incorrect information.

**Acceptance Criteria:**

1. The user should be able to select an expense using its ID.
2. The system should display the selected expense details.
3. The user should be able to update the amount, category, date, or description.
4. The system should validate the updated information.
5. The updated expense should be saved successfully.
6. If the expense ID does not exist, an error message should be displayed.

## User Story 4: Delete an Expense

**User Story:**

As a user, I want to delete an expense so that I can remove incorrect or unnecessary records.

**Acceptance Criteria:**

1. The user should be able to select an expense using its ID.
2. The system should ask for confirmation before deleting.
3. The selected expense should be removed after confirmation.
4. The system should display a success message.
5. If the expense ID does not exist, an appropriate error message should be displayed.

## User Story 5: View Expense Summary

**User Story:**

As a user, I want to view a summary of my expenses so that I can understand how much money I spend.

**Acceptance Criteria:**

1. The system should calculate the total expenses.
2. The system should display expenses grouped by category.
3. The system should calculate the total amount for each category.
4. The summary should be displayed in a readable format.
5. If there are no expenses, the system should display an appropriate message.
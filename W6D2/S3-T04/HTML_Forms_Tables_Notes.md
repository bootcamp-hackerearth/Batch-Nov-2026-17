# S3-T04 – HTML Forms & Tables
## 1. HTML Forms

HTML forms are used to collect information from users, such as name, email, password, and feedback.

### Important Form Elements

| Element | Purpose |
|---|---|
| `<form>` | Creates a form. |
| `<label>` | Gives a name to an input field. |
| `<input>` | Accepts user input. |
| `<textarea>` | Accepts longer text. |
| `<select>` | Creates a drop-down list. |
| `<option>` | Adds an option to a drop-down list. |
| `<button>` | Creates a button. |

### Example Form

```html
<form>
    <label for="name">Name:</label>
    <input type="text" id="name" name="name">

    <label for="email">Email:</label>
    <input type="email" id="email" name="email">

    <button type="submit">Submit</button>
</form>
```

## 2. Common Input Types

- `text` – Text input.
- `email` – Email address.
- `password` – Password input.
- `number` – Number input.
- `date` – Date selection.
- `radio` – Select one option.
- `checkbox` – Select one or more options.
- `submit` – Submit the form.

## 3. HTML Tables

HTML tables are used to display information in rows and columns.

### Important Table Elements

| Element | Purpose |
|---|---|
| `<table>` | Creates a table. |
| `<tr>` | Creates a table row. |
| `<th>` | Creates a header cell. |
| `<td>` | Creates a data cell. |
| `<caption>` | Gives the table a title. |
| `<thead>` | Groups the header rows. |
| `<tbody>` | Groups the main data rows. |
| `<tfoot>` | Groups footer rows. |

### Example Table

```html
<table>
    <caption>Student Details</caption>
    <thead>
        <tr>
            <th>Name</th>
            <th>Department</th>
        </tr>
    </thead>
    <tbody>
        <tr>
            <td>Arun</td>
            <td>CSE</td>
        </tr>
        <tr>
            <td>Priya</td>
            <td>IT</td>
        </tr>
    </tbody>
</table>
```

## 4. Important Points

- Use `<label>` with each form input.
- Use the correct input type for the information required.
- Use `required` when a field must be filled.
- Use `<th>` for table headings and `<td>` for normal data.
- Use `<caption>` to describe a table.
- Use tables for tabular data, not for webpage layout.

## 5. Personal Notes

- Forms collect information from users.
- The `<input>` element accepts different types of data.
- The `<textarea>` element is used for longer messages.
- Tables organize data into rows and columns.
- `<tr>` means table row, `<th>` means table heading, and `<td>` means table data.

## 6. Hands-on Practice

1. Create an `index.html` file.
2. Add a form with name, email, and password fields.
3. Add a submit button.
4. Create a student details table with name, roll number, and department.
5. Open the page in a browser and check the form and table.

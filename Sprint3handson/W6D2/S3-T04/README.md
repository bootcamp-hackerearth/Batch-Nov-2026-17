# HTML Forms & Tables

## Foundation Notes — S3-T04

## 1. Introduction

HTML Forms and Tables are important parts of web development.

- **HTML Forms** are used to collect information from users.
- **HTML Tables** are used to display structured information in rows and columns.

In the MFG-CP-05 Predictive Maintenance and Condition Monitoring application, forms can collect asset, sensor and reading details, while tables can display assets, sensor readings, alerts and maintenance work orders.

---

## 2. HTML Forms

### 2.1 What is an HTML Form?

An HTML form is used to collect user input and submit the information for processing.

The `<form>` element acts as a container for input controls such as text fields, email fields, date fields, number fields and buttons.

### 2.2 Basic Form Syntax

```html
<form action="/submit" method="post">
    <label for="name">Name:</label>
    <input type="text" id="name" name="name">

    <button type="submit">Submit</button>
</form>
```

### 2.3 Important Form Elements

| Element | Description |
|---|---|
| `<form>` | Defines an HTML form. |
| `<label>` | Provides a description for an input field. |
| `<input>` | Accepts information from the user. |
| `<textarea>` | Accepts multi-line text input. |
| `<select>` | Creates a dropdown list. |
| `<option>` | Defines an option inside a dropdown list. |
| `<button>` | Creates a clickable button. |

### 2.4 Label and Input Association

Labels should be associated with their respective input controls using the `for` and `id` attributes.

Example:

```html
<label for="email">Email Address:</label>
<input type="email" id="email" name="email">
```

**Explanation:**

- `for="email"` connects the label to the input.
- `id="email"` identifies the input element.
- Clicking the label focuses the associated input field.
- This association improves form accessibility.

### 2.5 HTML Input Types

HTML provides different input types depending on the information being collected.

| Input Type | Purpose | Example |
|---|---|---|
| `text` | Accepts text | Student Name |
| `email` | Accepts an email address | student@example.com |
| `date` | Selects a date | Date of Registration |
| `number` | Accepts numeric values | Age or Sensor Value |
| `password` | Accepts password input | Account Password |
| `tel` | Accepts telephone numbers | Mobile Number |
| `radio` | Selects one option from a group | Gender or Category |
| `checkbox` | Selects one or more options | Skills |
| `submit` | Submits the form | Submit Button |

### 2.6 HTML Form Validation Attributes

HTML provides built-in validation attributes to restrict invalid input.

| Attribute | Purpose | Example |
|---|---|---|
| `required` | Makes a field mandatory. | `required` |
| `minlength` | Sets the minimum number of characters. | `minlength="3"` |
| `maxlength` | Sets the maximum number of characters. | `maxlength="20"` |
| `min` | Sets the minimum permitted value. | `min="1"` |
| `max` | Sets the maximum permitted value. | `max="100"` |
| `pattern` | Specifies a pattern the input must match. | `pattern="[A-Za-z]+"` |
| `type="email"` | Checks the format of an email address. | `type="email"` |

### 2.7 Form Validation Example

```html
<form>
    <label for="studentName">Student Name:</label>
    <input
        type="text"
        id="studentName"
        name="studentName"
        minlength="3"
        required
    >

    <label for="email">Email:</label>
    <input
        type="email"
        id="email"
        name="email"
        required
    >

    <label for="age">Age:</label>
    <input
        type="number"
        id="age"
        name="age"
        min="18"
        max="60"
        required
    >

    <button type="submit">Register</button>
</form>
```

**Explanation:**

1. The student name must contain at least three characters.
2. The email field must contain a valid email format.
3. The age must be between 18 and 60.
4. All three fields are mandatory.
5. The browser performs native validation when the form is submitted.

---

## 3. HTML Tables

### 3.1 What is an HTML Table?

An HTML table represents structured data using rows and columns.

Tables are useful when information needs to be presented in an organized format.

For example:
- Student records
- Asset details
- Sensor readings
- Condition alerts
- Maintenance work orders

### 3.2 Important HTML Table Elements

| Element | Description |
|---|---|
| `<table>` | Defines the table. |
| `<caption>` | Provides a title or description for the table. |
| `<thead>` | Groups the header rows. |
| `<tbody>` | Groups the main data rows. |
| `<tfoot>` | Groups the footer rows, often used for totals. |
| `<tr>` | Defines a table row. |
| `<th>` | Defines a header cell. |
| `<td>` | Defines a data cell. |

### 3.3 Basic HTML Table Example

```html
<table>
    <caption>Student Details</caption>

    <thead>
        <tr>
            <th scope="col">Student ID</th>
            <th scope="col">Name</th>
            <th scope="col">Department</th>
        </tr>
    </thead>

    <tbody>
        <tr>
            <td>101</td>
            <td>Arun</td>
            <td>Computer Engineering</td>
        </tr>

        <tr>
            <td>102</td>
            <td>Priya</td>
            <td>Information Technology</td>
        </tr>
    </tbody>
</table>
```

**Explanation:**

- `<caption>` identifies the table.
- `<thead>` contains the column headings.
- `<tbody>` contains the student records.
- `<tr>` creates each row.
- `<th>` defines column headings.
- `<td>` contains the actual data.
- `scope="col"` identifies a header as applying to its column.

---

## 4. Table Header Attributes

### 4.1 What is the Scope Attribute?

The `scope` attribute identifies whether a table header applies to a row or a column.

| Scope Value | Purpose |
|---|---|
| `scope="col"` | Identifies a column header. |
| `scope="row"` | Identifies a row header. |
| `scope="colgroup"` | Identifies a header for a group of columns. |
| `scope="rowgroup"` | Identifies a header for a group of rows. |

Example:

```html
<table>
    <tr>
        <th scope="col">Asset ID</th>
        <th scope="col">Temperature</th>
        <th scope="col">Vibration</th>
    </tr>

    <tr>
        <th scope="row">M-100</th>
        <td>75°C</td>
        <td>4.2 mm/s</td>
    </tr>
</table>
```

### 4.2 What is Colspan?

The `colspan` attribute allows a table cell to span multiple columns.

Example:

```html
<table>
    <tr>
        <th colspan="3">Sensor Information</th>
    </tr>

    <tr>
        <th>Sensor ID</th>
        <th>Temperature</th>
        <th>Vibration</th>
    </tr>
</table>
```

Here, the heading `Sensor Information` covers three columns.

### 4.3 What is Rowspan?

The `rowspan` attribute allows a table cell to span multiple rows.

Example:

```html
<table>
    <tr>
        <th rowspan="2">Asset M-100</th>
        <td>Temperature Sensor</td>
    </tr>

    <tr>
        <td>Vibration Sensor</td>
    </tr>
</table>
```

Here, `Asset M-100` covers two rows.

---

## 5. Grouped Table Headers

Grouped headers organize related columns under a common heading.

Example:

```html
<table>
    <caption>Asset Sensor Readings</caption>

    <thead>
        <tr>
            <th rowspan="2" scope="col">Asset ID</th>
            <th colspan="2" scope="colgroup">Sensor Readings</th>
        </tr>

        <tr>
            <th scope="col">Temperature</th>
            <th scope="col">Vibration</th>
        </tr>
    </thead>

    <tbody>
        <tr>
            <th scope="row">M-100</th>
            <td>75°C</td>
            <td>4.2 mm/s</td>
        </tr>
    </tbody>
</table>
```

**Explanation:**

- `rowspan="2"` makes the Asset ID heading cover two header rows.
- `colspan="2"` makes Sensor Readings cover two columns.
- `scope` helps identify the relationship between headers and data.

---

## 6. Table Footer Using Tfoot

The `<tfoot>` element groups footer rows. It can be used to display totals or summary information.

Example:

```html
<table>
    <caption>Maintenance Work Orders</caption>

    <thead>
        <tr>
            <th scope="col">Work Order ID</th>
            <th scope="col">Asset ID</th>
            <th scope="col">Estimated Cost</th>
        </tr>
    </thead>

    <tbody>
        <tr>
            <td>WO-101</td>
            <td>M-100</td>
            <td>5000</td>
        </tr>

        <tr>
            <td>WO-102</td>
            <td>M-200</td>
            <td>3000</td>
        </tr>
    </tbody>

    <tfoot>
        <tr>
            <th colspan="2" scope="row">Total Estimated Cost</th>
            <td>8000</td>
        </tr>
    </tfoot>
</table>
```

The footer displays the total estimated maintenance cost.

---

## 7. Forms and Tables in MFG-CP-05

MFG-CP-05 is a Predictive Maintenance and Condition Monitoring application. It monitors manufacturing assets using sensor readings such as vibration, temperature and motor current.

HTML forms and tables can support the following application workflows.

### 7.1 Forms in MFG-CP-05

| Form Field | Input Type | Purpose |
|---|---|---|
| Asset ID | `text` | Enter the asset identifier. |
| Sensor ID | `text` | Enter the sensor identifier. |
| Reading Date | `date` | Select the reading date. |
| Temperature | `number` | Enter the bearing temperature. |
| Vibration RMS | `number` | Enter the vibration reading. |
| Motor Current | `number` | Enter the motor current. |

### 7.2 Tables in MFG-CP-05

| Table | Information Displayed |
|---|---|
| Asset Table | Asset IDs and asset details. |
| Sensor Reading Table | Sensor IDs, timestamps and reading values. |
| Alert Table | Condition alerts and their status. |
| Work Order Table | Maintenance work order details. |

### 7.3 Why Are Forms and Tables Useful in MFG-CP-05?

1. Forms allow users to enter asset and sensor information.
2. Validation attributes help prevent incomplete or incorrectly formatted input.
3. Tables display sensor readings and asset information in an organized format.
4. Grouped headers make related sensor measurements easier to understand.
5. Table footers can display totals and summary information.

---

## 8. Best Practices

| No. | Best Practice | Reason |
|---:|---|---|
| 1 | Associate every form label with its input using `for` and `id`. | Improves accessibility. |
| 2 | Use suitable input types. | Provides appropriate browser controls and validation. |
| 3 | Apply `required`, `min`, `max` and other constraints where appropriate. | Helps validate user input. |
| 4 | Use `<caption>` for tables. | Gives the table a meaningful title. |
| 5 | Use `<thead>`, `<tbody>` and `<tfoot>`. | Organizes table content. |
| 6 | Use `<th>` for headings instead of ordinary data cells. | Identifies header information. |
| 7 | Use `scope`, `rowspan` and `colspan` appropriately. | Improves table structure and header relationships. |
| 8 | Test valid and invalid form submissions. | Checks whether validation works correctly. |

---

## 9. Explain in 3–5 Points

1. An HTML form collects user input through controls such as text, email, date and number fields.
2. Labels are associated with controls using the `for` and `id` attributes.
3. Native validation attributes such as `required`, `minlength`, `min`, `max` and `pattern` help restrict invalid input.
4. HTML tables organize information using elements such as `caption`, `thead`, `tbody`, `tfoot`, `th` and `td`.
5. In MFG-CP-05, forms collect asset and sensor details, while tables display readings, alerts and maintenance work orders.

---

## 10. Conclusion

HTML Forms and Tables are essential for collecting and displaying structured information in web applications.

Forms collect user input and use validation attributes to help prevent invalid submissions. Tables organize information into meaningful rows and columns using proper headings, grouped headers and footer sections.

In the MFG-CP-05 Predictive Maintenance and Condition Monitoring application, these concepts provide the foundation for entering asset and sensor details and displaying sensor readings, condition alerts and maintenance work orders.
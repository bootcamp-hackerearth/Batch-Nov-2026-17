# S2-T12 – MFG-CP-01 Practice Package

This is a standalone learning/practice package. It uses a local SQLite database
(`practice.db`) and does not connect to or modify your MFG-CP-05 MySQL database.

## Important specification note
The task description references MFG-CP-01's data section and TDD Section 14,
but the uploaded document was the MFG-CP-05 Technical Design Document. The exact
MFG-CP-01 `exception` fields, valid `lot_size_rule` values, and `lead_time`
range were therefore not available. This package uses clearly labelled sample
assumptions:
- `lot_size_rule`: `LOT_FOR_LOT`, `FIXED`, or `PERIOD`
- `lead_time`: integer from 0 to 365 days
- `exception`: generic exception record linked to an item

Confirm these against the MFG-CP-01 specification before treating them as final.

## Step 1 – Extract and open
Extract this ZIP and open the `S2-T12_MFG-CP01_Practice` folder in VS Code.

## Step 2 – Install
In Git Bash, from the extracted folder:
```bash
python -m venv venv
source venv/Scripts/activate
pip install -r requirements.txt
```

## Step 3 – Start Flask
```bash
python run.py
```
Keep this terminal running. API base URL: `http://127.0.0.1:5000`.

## Step 4 – Import Postman collection
1. Open Postman and click **Import**.
2. Select `postman/S2-T12_MFG-CP01_Item_API.postman_collection.json`.
3. Open the imported collection.
4. Run **Create Item - POST** first. Its test script automatically saves the returned
   `item_id` into the collection variable `itemId`.
5. Run the four PUT requests. They use `{{itemId}}` automatically.

Expected responses:
- Create Item: 201
- Valid Update: 200
- Invalid lot_size_rule: 422
- Invalid lead_time: 422
- Item Not Found: 404

## Step 5 – Run automated tests (optional)
In a second Git Bash terminal, activate the venv and run:
```bash
python -m unittest discover -s tests -v
```


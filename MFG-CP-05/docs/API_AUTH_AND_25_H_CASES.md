# API access and 25 Important H-Cases

## API access

The local project API does not require API keys, authentication headers, or role headers. Send requests directly to the API endpoints.

## Focused Postman suite

Import `postman/MFG-CP-05_25_Important_H_Cases.postman_collection.json`. It contains exactly 25 useful request-validation and business-boundary scenarios. The first four authentication scenarios have been replaced with date-validation cases because this project no longer uses API-key authentication.

State-changing requests must use disposable alert IDs. A successful confirm is expected to return 201 and a repeated confirm 409. False-alarm tests require a separate open alert.

# Testing checklist

Record the actual result and date after you perform each test. Do not mark a test as passed unless you have run it.

| Test | Expected result | Actual result |
|---|---|---|
| Start Flask application | Dashboard opens | |
| Add supplier | Supplier appears in register | |
| Add material | Material appears with zero opening stock | |
| Stock IN | Material balance increases | |
| Stock OUT | Material balance decreases | |
| Excess Stock OUT | Request is rejected | |
| Create purchase order | Order appears as Pending | |
| Record partial goods receipt | Order becomes Partially Received | |
| Record full goods receipt | Order becomes Received | |
| Receive more than ordered | Request is rejected | |
| Inspect receipt | Accepted and rejected quantities total received quantity | |
| Quality accepted quantity | Accepted quantity increases inventory | |
| Quality rejected quantity | Rejected quantity does not increase inventory | |
| Create production batch | Batch appears in register | |
| Production consumption | Raw-material balance decreases | |
| Consume more than available | Request is rejected | |
| Inventory report | Balances and low-stock items are displayed | |

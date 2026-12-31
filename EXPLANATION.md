# PlantDesk — Project Explanation

## 1. What problem does it address?

A steel plant handles many raw materials, suppliers, deliveries and production activities. PlantDesk is a small academic prototype that keeps these records connected. Instead of maintaining unrelated lists, a user can follow a material from a supplier purchase order through receipt and inspection, then see how it enters and leaves inventory.

The project uses fictional sample data. It is not integrated with RINL's live ERP or any real plant system.

## 2. Application structure

- `run.py` creates the Flask application and starts the local server.
- `app/__init__.py` configures Flask, connects SQLAlchemy, registers routes, creates tables and loads initial sample data into an empty database.
- `app/models.py` defines the eight database models and their relationships.
- `app/routes.py` contains the page routes and the business rules for material, purchasing, receipt, inspection, stock and production actions, including material edit and guarded delete checks.
- `app/seed.py` adds fictional suppliers, materials and opening stock movements for a first-time demo.
- `app/templates/` contains the Jinja HTML pages.
- `app/static/css/style.css` contains the responsive interface styles.
- `database/oracle_schema.sql` is a reference schema for Oracle learning; the default application database is SQLite.
- `tests/` contains automated checks for important workflows.

## 3. Database relationships

The eight main tables are:

1. `suppliers`: one supplier can be linked to multiple purchase orders.
2. `materials`: stores the material code, category, unit, minimum level and current balance.
3. `purchase_orders`: each order references one supplier and one material.
4. `goods_receipts`: each receipt references a purchase order.
5. `quality_inspections`: each receipt can have one inspection record.
6. `stock_transactions`: each stock movement references a material.
7. `production_batches`: stores the output and status of a production batch.
8. `production_consumptions`: links a production batch to each material consumed.

Each table has a primary key. Foreign keys keep related records connected and help prevent orphaned references.

## 4. How the inventory workflow works

### Purchase and receipt

A user selects a supplier and material to create a purchase order. When goods arrive, a goods receipt records the quantity received. The route checks that cumulative receipts do not exceed the ordered quantity.

### Quality inspection

The user enters accepted and rejected quantities. The application checks:

`accepted quantity + rejected quantity = received quantity`

Only the accepted quantity is added to the material's current stock. A corresponding `IN` stock transaction is recorded so the movement has a history entry.

### Stock movement

A manual stock `IN` increases the material balance. A stock `OUT` decreases it. Before an OUT movement is saved, the application checks that the requested quantity is not greater than the current balance.

### Production consumption

A production batch can include material consumption entries. Each quantity is checked against the material balance before the database transaction is committed. The application then reduces the stock and records an OUT movement for each material.

## 5. Why use Flask and SQLAlchemy?

Flask provides a small web framework for the routes and pages. SQLAlchemy maps Python classes to database tables, so the application can work with records using Python objects and relationships rather than building every SQL statement manually. SQLite makes the project easy to run locally without setting up a separate database server.

## 6. Two-minute recruiter explanation

"PlantDesk is a Flask and SQLAlchemy-based steel-plant inventory and production management prototype. I built it to practise relational database design and connect common inventory workflows.

It has eight main tables for suppliers, materials, purchase orders, goods receipts, quality inspections, stock transactions, production batches and production consumption. A purchase order is linked to a supplier and a material. When goods arrive, a receipt is created and then inspected. The important business rule is that only the accepted quantity is added to usable stock, while accepted plus rejected must equal the received quantity.

The stock module records IN and OUT movements and prevents an issue from exceeding available stock. The production module applies the same check when materials are consumed by a batch. I used Flask for the application, SQLAlchemy for database access, SQLite for the default database, and HTML/CSS/Jinja for the interface. The records are simulated and the project is not connected to a live steel-plant ERP."

## 7. Interview questions to practise

**Q: Why do you keep a stock transaction table if the material table already has current stock?**  
A: The material table gives the current balance, while the transaction table preserves the movement history. That makes it possible to understand why the balance changed.

**Q: Why is accepted quantity the only quantity added to inventory?**  
A: Rejected material should not be treated as usable stock. The inspection route adds only the accepted amount and records that amount as a stock IN movement.

**Q: How do you prevent negative stock?**  
A: Before saving a stock OUT or production consumption, the route compares the requested quantity with the material's current balance. If it is larger, the operation is rejected and the database session is rolled back.

**Q: What does SQLAlchemy do here?**  
A: It maps Python model classes to database tables and handles queries, relationships and database transactions.

**Q: Is this connected to RINL's ERP or Oracle production database?**  
A: No. It is an educational prototype with simulated data. The Oracle SQL file is a reference schema only; the default application uses SQLite.

**Q: What would you improve next?**  
A: Add authentication and role-based access, stronger audit logging, database migrations, persistent hosted storage, and more detailed reporting after validating the requirements.

## 8. Material editing and guarded deletion

The material edit page updates the material code, name, category, unit and minimum stock. It deliberately leaves the current stock balance unchanged. Duplicate material codes are rejected.

Deletion is a POST action with a browser confirmation prompt. Before deleting, the route counts linked purchase orders, goods receipts, quality inspections, stock transactions and production consumption records. Purchase orders, receipts, inspections and production consumption always block deletion to preserve operational history. If stock transactions are the only linked records, the user must tick a separate confirmation checkbox before those movements and the material are deleted together.

The optional one-time Render cleanup uses `PLANTDESK_CLEANUP_TEST_MATERIAL=RM-005`. It only matches the exact material code and expected name `poiuyg`, checks for purchase-order and production links, and removes only the matching test material and its stock transactions. The environment variable should be removed after the successful cleanup deployment.

## 9. Known limitations

- The app is a learning prototype, not a production inventory system.
- Sample data is fictional and is inserted only when the database has no material records.
- SQLite is the default database. The Oracle schema is not an active integration.
- Render's standard filesystem is ephemeral; persistent storage needs a managed database or persistent disk.
- Authentication, permissions and production-grade audit controls are not implemented.

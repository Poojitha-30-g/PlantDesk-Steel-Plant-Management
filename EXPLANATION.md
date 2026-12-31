# PlantDesk — Technical Project Explanation

## 1. Project Overview

PlantDesk is a web-based steel plant inventory and production management prototype developed using Python, Flask, SQLAlchemy, SQLite, HTML and CSS.

The project demonstrates how common steel plant inventory workflows can be managed through a connected database application. It brings supplier records, raw materials, purchase orders, goods receipts, quality inspections, stock movements and production consumption into one system.

The main objective was to practise relational database design, implement business rules and understand how different operational records are connected.

**Important:** PlantDesk is an academic prototype that uses fictional sample data. It is not connected to RINL's live ERP, production systems or confidential company information.

**Live Demo:** https://plantdesk-steel-plant-management.onrender.com

## 2. Problem Statement

In a steel plant environment, inventory activities involve multiple connected processes:

- Maintaining supplier and raw-material information.
- Creating purchase orders for required materials.
- Recording received quantities.
- Inspecting the quality of received materials.
- Updating inventory balances.
- Tracking material consumption during production.

Managing these activities through disconnected records can make it difficult to understand material availability and transaction history.

PlantDesk demonstrates how these workflows can be organised in a single application using a relational database.

## 3. Technology Stack

| Technology | Purpose |
| --- | --- |
| Python | Main programming language |
| Flask | Backend web framework |
| Flask-SQLAlchemy | Database integration |
| SQLAlchemy | ORM and database operations |
| SQLite | Default application database |
| HTML | Web page structure |
| CSS | Interface styling and responsiveness |
| Jinja | Dynamic HTML templates |
| Docker | Containerisation |
| Gunicorn | Application server |
| Render | Cloud deployment |
| Pytest | Automated testing |

## 4. Application Architecture

PlantDesk follows a simple Flask-based application structure.

### Main components

- **Frontend:** HTML templates, Jinja and CSS provide the user interface.
- **Backend:** Flask routes handle requests, application logic and validation.
- **Database layer:** SQLAlchemy models represent database tables and relationships.
- **Database:** SQLite stores application records in the default configuration.
- **Testing:** Pytest checks important application workflows and business rules.

### Important project files

| File or Folder | Responsibility |
| --- | --- |
| `run.py` | Creates the Flask application and starts the server |
| `app/__init__.py` | Configures Flask, initialises SQLAlchemy, registers routes and creates tables |
| `app/models.py` | Defines the eight database models and relationships |
| `app/routes.py` | Contains application routes and business logic |
| `app/seed.py` | Inserts fictional sample suppliers, materials and opening stock movements |
| `app/templates/` | Contains Jinja HTML templates |
| `app/static/css/style.css` | Contains interface styling and responsive layout |
| `database/oracle_schema.sql` | Reference Oracle database schema |
| `tests/` | Contains automated tests |

## 5. Database Design

The application uses eight main relational database tables.

| Table | Description |
| --- | --- |
| `suppliers` | Stores supplier contact and address information |
| `materials` | Stores material codes, names, categories, units, minimum stock and current balance |
| `purchase_orders` | Stores orders linked to suppliers and materials |
| `goods_receipts` | Records quantities received against purchase orders |
| `quality_inspections` | Stores accepted and rejected quantities |
| `stock_transactions` | Maintains stock IN and OUT movement records |
| `production_batches` | Stores production batch details |
| `production_consumptions` | Records materials consumed by production batches |

### Database relationships

1. One supplier can be associated with multiple purchase orders.
2. Each purchase order references one supplier and one material.
3. A purchase order can have goods receipt records.
4. Each goods receipt references its purchase order.
5. Each receipt can have one quality inspection record.
6. Each stock transaction references a material.
7. A production batch can contain multiple material consumption records.
8. Each production consumption record references a production batch and a material.

Primary keys uniquely identify records. Foreign keys connect related records and help maintain referential integrity.

## 6. Main Application Workflow

The main workflow is:

**Supplier → Purchase Order → Goods Receipt → Quality Inspection → Stock IN → Production Batch → Stock OUT**

### 6.1 Supplier Management

Supplier records contain contact and address information. These records are used when creating purchase orders.

### 6.2 Purchase Order Management

A user selects a supplier and material and creates a purchase order with the required quantity.

Each purchase order is connected to its supplier and material through foreign keys.

### 6.3 Goods Receipt

When materials arrive, a goods receipt records the received quantity against the purchase order.

The application checks that cumulative received quantities do not exceed the ordered quantity.

### 6.4 Quality Inspection

After receipt, the material undergoes a quality inspection.

The application checks the following condition:

`Accepted Quantity + Rejected Quantity = Received Quantity`

Only accepted material is added to usable inventory.

A corresponding stock IN transaction is recorded to maintain the movement history.

### 6.5 Stock Management

The stock module records two types of movements:

- **Stock IN:** Increases the available material balance.
- **Stock OUT:** Decreases the available material balance.

Before saving a stock OUT transaction, the application checks whether sufficient inventory is available.

If the requested quantity exceeds the current balance, the operation is rejected.

### 6.6 Production Management

Production batches record production details and the materials consumed.

Before saving production consumption, the application checks the available material balance.

After successful validation, the material balance is reduced and a corresponding stock OUT transaction is recorded.

## 7. Material Editing and Guarded Deletion

PlantDesk supports material editing and controlled deletion.

### Material editing

Users can update:

- Material code
- Material name
- Category
- Unit
- Minimum stock level

Editing material details does not change the existing stock balance.

Duplicate material codes are rejected.

### Guarded deletion

Material deletion uses a POST request and a browser confirmation prompt.

Before deletion, the application checks linked records, including:

- Purchase orders
- Goods receipts
- Quality inspections
- Stock transactions
- Production consumption records

Purchase, receipt, quality inspection and production links block deletion to preserve operational history.

If stock movements are the only linked records, deletion requires an additional explicit confirmation before the material and its linked stock movements are removed.

## 8. Important Business Rules

| Business Rule | Application Behaviour |
| --- | --- |
| Received quantity | Cannot exceed the ordered quantity |
| Quality inspection | Accepted + rejected must equal received quantity |
| Inventory update | Only accepted quantity is added to usable stock |
| Stock OUT | Cannot exceed available stock |
| Production consumption | Cannot exceed available material balance |
| Material editing | Does not modify current stock |
| Duplicate material code | Rejected during validation |
| Material deletion | Blocked when protected operational records are linked |

These rules help maintain consistency between related application records.

## 9. Why Flask and SQLAlchemy?

### Why Flask?

Flask is a lightweight Python web framework. It provides routing and request handling without requiring a large application structure.

It was suitable for building the different pages and workflows of PlantDesk.

### Why SQLAlchemy?

SQLAlchemy is an Object Relational Mapper (ORM).

It maps Python classes to database tables and allows the application to work with database records using Python objects.

It also supports relationships, queries and database transactions.

### Why SQLite?

SQLite is lightweight and does not require a separate database server. It makes the project easier to run locally and demonstrate.

The project also includes an Oracle SQL reference schema for database-learning purposes. The default Flask application does not use an active Oracle database connection.

## 10. Testing

Pytest is used to test important application workflows.

The test coverage includes:

- Dashboard loading.
- Stock IN updates.
- Prevention of stock OUT beyond available inventory.
- Accepted and rejected quality inspection quantities.
- Material editing.
- Duplicate material-code validation.
- Blocking deletion when protected records are linked.
- Explicit confirmation for deleting linked stock movements.
- Exact-match demo cleanup helper.

The test suite was run successfully with the following result:

**16 passed, 170 warnings, 9 subtests passed.**

The warnings included SQLAlchemy datetime deprecation warnings; they did not cause test failures.

## 11. Deployment

PlantDesk is deployed using Render.

The repository includes:

- `Dockerfile` for containerisation.
- `Procfile` for the application start command.
- `render.yaml` for Render service configuration.
- Gunicorn as the application server.

The live application is available at:

https://plantdesk-steel-plant-management.onrender.com

**Deployment limitation:** The current demo uses SQLite. Render's standard filesystem is ephemeral, so data may reset after a restart or redeployment. Persistent production data would require a supported persistent database configuration.

## 12. Known Limitations and Future Improvements

### Current limitations

- The project uses fictional sample data.
- It is not connected to a live steel plant or RINL ERP.
- SQLite is the default database.
- The Oracle SQL file is a reference schema, not an active integration.
- Authentication and role-based permissions are not implemented.
- Production-grade audit controls and persistent hosted database storage are not implemented.

### Possible future improvements

- Add user authentication and role-based access.
- Introduce a persistent PostgreSQL database.
- Add stronger audit logging.
- Improve reporting and inventory analytics.
- Add database migrations.
- Expand automated test coverage.


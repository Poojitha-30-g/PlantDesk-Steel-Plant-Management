# PlantDesk — Steel Plant Inventory & Production Management

**A database-driven web application for managing steel plant inventory, procurement, quality inspection and production workflows.**

PlantDesk is a full-stack academic project developed using Flask and SQLAlchemy. It demonstrates how different steel plant operations can be connected through a structured inventory and production management system.

The application brings together supplier management, raw material tracking, purchase orders, goods receipts, quality inspections, stock movements and production consumption in one interface.

**Live Demo:** [Open PlantDesk](https://plantdesk-steel-plant-management.onrender.com)

**Source Code:** [GitHub Repository](https://github.com/Poojitha-30-g/PlantDesk-Steel-Plant-Management)

> **Project Scope:** This is an academic project using simulated data. It is not connected to RINL's live ERP, production systems or confidential company information. The Oracle SQL file is a reference schema; the default application uses SQLite.

---

## Screenshots

### 1. Dashboard

Provides an overview of material availability, total stock, pending purchase orders, low-stock alerts and recent inventory activity.

![PlantDesk Dashboard](screenshots/dashboard.png)

### 2. Materials Management

Displays raw material information, current stock levels and material categories. Supports material search, stock filtering, editing and guarded deletion.

![Materials Management](screenshots/materials.png)

### 3. Purchase Orders

Provides an interface to create and manage purchase orders for materials from registered suppliers.

![Purchase Orders](screenshots/purchase-orders.png)

### 4. Stock Movements

Maintains stock IN and OUT transaction records and provides visibility into inventory movement history.

![Stock Movements](screenshots/stock-movements.png)

---

## Features

- **Inventory Dashboard:** Displays material summaries, low-stock alerts, pending purchase orders and recent stock activity.
- **Material Management:** Add, view, search, filter and edit raw material records.
- **Supplier Management:** Maintain supplier information and related procurement records.
- **Purchase Order Management:** Create and track purchase orders.
- **Goods Receipt Management:** Record material quantities received against purchase orders.
- **Quality Inspection:** Record accepted and rejected quantities during material inspection.
- **Stock Management:** Maintain stock IN and OUT transactions with inventory balance validation.
- **Production Management:** Create production batches and record raw material consumption.
- **Reports:** View inventory and purchase order information.
- **Data Validation:** Prevent invalid stock deductions and deletion of materials with linked records.
- **Responsive Interface:** Provides a usable interface across desktop and smaller screens.

---

## Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| Backend Framework | Flask |
| Database ORM | Flask-SQLAlchemy / SQLAlchemy |
| Database | SQLite |
| Frontend | HTML, CSS, JavaScript |
| Template Engine | Jinja |
| Containerization | Docker |
| Application Server | Gunicorn |
| Deployment | Render |
| Testing | Pytest |
| Version Control | Git and GitHub |

---

## How the Application Works

PlantDesk follows a connected procurement-to-production workflow.

**Supplier → Purchase Order → Goods Receipt → Quality Inspection → Stock IN → Production Batch → Stock OUT**

1. A supplier is registered in the application.
2. A purchase order is created for the required raw material.
3. Received quantities are recorded through goods receipts.
4. Quality inspections determine accepted and rejected quantities.
5. Only accepted quantities are added to usable inventory.
6. Production batches are created to record manufacturing activities.
7. Material consumption is recorded against production batches.
8. Available inventory is validated before stock deductions.

### Inventory Validation

The application maintains stock movement records and checks available inventory before processing stock OUT transactions.

During quality inspection, accepted and rejected quantities are recorded separately.

The application validates:

`Accepted Quantity + Rejected Quantity = Received Quantity`

Only accepted quantities are added to usable inventory.

Before saving stock OUT transactions or production consumption records, the application checks whether sufficient inventory is available.

These validations help maintain consistency between material records and inventory transactions.

### Database Design

The application uses eight main relational tables:

| Table | Purpose |
|---|---|
| `suppliers` | Supplier contact and address information |
| `materials` | Raw material details and current stock |
| `purchase_orders` | Purchase orders linked to suppliers and materials |
| `goods_receipts` | Received quantities against purchase orders |
| `quality_inspections` | Accepted and rejected inspection quantities |
| `stock_transactions` | Stock IN and OUT movement history |
| `production_batches` | Production batch information |
| `production_consumptions` | Raw material quantities consumed during production |

Primary keys identify each record. Foreign keys connect related tables and help maintain database relationships.

---

## Project Structure

```text
PlantDesk-Steel-Plant-Management/
│
├── app/
│   ├── __init__.py
│   ├── models.py
│   ├── routes.py
│   ├── seed.py
│   ├── templates/
│   └── static/
│
├── database/
│   ├── README.md
│   └── oracle_schema.sql
│
├── docs/
│   ├── PROJECT_SCOPE.md
│   ├── REPORT_OUTLINE.md
│   ├── TESTING_CHECKLIST.md
│   └── evidence/
│
├── screenshots/
│   ├── dashboard.png
│   ├── materials.png
│   ├── purchase-orders.png
│   ├── stock-movements.png
│   └── README.md
│
├── tests/
│   └── test_workflows.py
│
├── run.py
├── requirements.txt
├── Dockerfile
├── Procfile
├── render.yaml
├── .env.example
├── README.md
└── EXPLANATION.md
```

---

## Setup

### Prerequisites

- Python 3
- Git
- pip

### 1. Clone the repository

```bash
git clone https://github.com/Poojitha-30-g/PlantDesk-Steel-Plant-Management.git

cd PlantDesk-Steel-Plant-Management
```

### 2. Create and activate a virtual environment

```bash
python3 -m venv .venv

source .venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install --upgrade pip

pip install -r requirements.txt
```

### 4. Configure environment variables

```bash
cp .env.example .env
```

### 5. Run the application

```bash
python run.py
```

Open the application in your browser:

`http://127.0.0.1:5000`

The application creates its database tables on first launch and inserts sample suppliers and materials when the database has no material records.

---

## Running the Tests

PlantDesk uses Pytest to test important application functionality and inventory operations.

Run the test suite:

```bash
python -m pip install pytest

python -m pytest -q
```

Tests cover:

- Dashboard loading.
- Stock updates and inventory validation.
- Prevention of stock deductions beyond available inventory.
- Accepted and rejected quality inspection quantities.
- Material editing and duplicate-code validation.
- Prevention of deleting materials with linked records.
- Explicit confirmation for stock movement deletion.

---

## Deployment

The application is containerized using Docker and deployed on Render.

**Live Application:** [PlantDesk](https://plantdesk-steel-plant-management.onrender.com)

Deployment components:

- Docker for containerization.
- Gunicorn as the WSGI application server.
- Render for hosting the web application.

The repository includes `Dockerfile`, `render.yaml` and `Procfile` deployment configuration files.

The currently deployed Render service uses the Dockerfile and binds Gunicorn to the `PORT` environment variable provided by Render.

**Deployment Limitation:** The current demo uses SQLite. Render's standard filesystem is ephemeral, so database changes may not persist across restarts or redeployments. A persistent database is required for production use.

---

## Current Limitations

- Uses simulated data for academic demonstration.
- Not connected to RINL's live ERP or production systems.
- SQLite is used as the default application database.
- Oracle SQL is included as a reference schema and is not used by the running application.
- Authentication and role-based access control are not implemented.
- Production-grade audit controls are not implemented.
- Persistent hosted database storage is not configured.

---

## Future Improvements

- Implement authentication and role-based access control.
- Integrate a persistent relational database.
- Introduce detailed audit logs for inventory operations.
- Add advanced inventory analytics and reporting.
- Improve production planning and material forecasting.
- Extend the application with additional procurement and inventory workflows.

---

## About the Project

PlantDesk was developed as an academic project to understand how database concepts and full-stack web development can be applied to inventory and production management workflows.

The project focuses on relational database design, CRUD operations, connected business workflows, inventory validation, backend development, testing and deployment.

For a detailed explanation of the architecture, implementation, database relationships and interview preparation, refer to **[EXPLANATION.md](EXPLANATION.md)**.

**Built with Python, Flask, SQLAlchemy, SQLite and Docker.**

**Developed by:** Gedela Siva Sai Poojitha  
**B.Tech:** Computer Science and Engineering, IIIT Manipur

**GitHub:** [Poojitha-30-g](https://github.com/Poojitha-30-g)

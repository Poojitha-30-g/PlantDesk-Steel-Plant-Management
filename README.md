# PlantDesk — Steel Plant Inventory & Production Management

PlantDesk is a web-based inventory and production management prototype developed using Flask and SQLAlchemy. It demonstrates how suppliers, raw materials, purchase orders, goods receipts, quality inspections, stock movements and production consumption can be managed through connected database workflows.

**Live Demo:** https://plantdesk-steel-plant-management.onrender.com

> **Project Scope:** This is an academic project using simulated data. It is not connected to RINL's live ERP, production systems or confidential company information. The Oracle SQL file is a reference schema; the default application uses SQLite.

## Screenshots

| Dashboard | Materials |
| --- | --- |
| ![Dashboard](screenshots/dashboard.png) | ![Materials](screenshots/materials.png) |

| Purchase Orders | Stock Movements |
| --- | --- |
| ![Purchase Orders](screenshots/purchase-orders.png) | ![Stock Movements](screenshots/stock-movements.png) |

## Features

- Dashboard with material summaries, low-stock alerts and pending purchase orders.
- Stock-by-material chart and recent IN/OUT activity.
- Supplier and raw-material management.
- Purchase order creation and goods receipt tracking.
- Quality inspection with accepted and rejected quantities.
- Stock IN and OUT movements with inventory balance validation.
- Production batches and raw-material consumption tracking.
- Inventory and purchase-order reports.
- Material search, stock-level filters and transaction history.
- Material editing and guarded deletion.
- Responsive interface for desktop and smaller screens.

## Main Workflow

**Supplier → Purchase Order → Goods Receipt → Quality Inspection → Stock IN → Production Batch → Stock OUT**

A goods receipt does not automatically increase usable inventory. Quality inspection records accepted and rejected quantities. Only the accepted quantity is added to stock.

During production, the application checks that requested material consumption does not exceed the available inventory balance.

## Technology Stack

- **Backend:** Python, Flask
- **Database ORM:** Flask-SQLAlchemy / SQLAlchemy
- **Database:** SQLite
- **Frontend:** HTML, CSS, JavaScript and Jinja templates
- **Deployment:** Docker, Gunicorn and Render
- **Testing:** Pytest

## Database Design

The application uses eight main tables:

| Table | Purpose |
| --- | --- |
| `suppliers` | Supplier contact and address records |
| `materials` | Material details and current stock |
| `purchase_orders` | Material orders linked to suppliers and materials |
| `goods_receipts` | Quantities received against purchase orders |
| `quality_inspections` | Accepted and rejected quantities for a receipt |
| `stock_transactions` | Stock IN and OUT movement history |
| `production_batches` | Production batch details |
| `production_consumptions` | Material quantities used by production batches |

Primary keys identify each record. Foreign keys connect related tables and help maintain database relationships.

## Run Locally

### Prerequisites

- Python 3
- Git

### Installation

```bash
git clone https://github.com/Poojitha-30-g/PlantDesk-Steel-Plant-Management.git
cd PlantDesk-Steel-Plant-Management

python3 -m venv .venv
source .venv/bin/activate

python -m pip install --upgrade pip
pip install -r requirements.txt

cp .env.example .env
python run.py
```

Open the application at `http://127.0.0.1:5000`.

The application creates its database tables on first launch and inserts sample suppliers and materials when the database has no material records.

## Run Tests

```bash
python -m pip install pytest
python -m pytest -q
```

The tests cover dashboard loading, stock updates, prevention of stock-out beyond available inventory, accepted and rejected inspection quantities, material editing, duplicate-code validation, linked-record deletion blocking and explicit stock-movement deletion confirmation.

## Deployment

The repository includes `render.yaml` and `Procfile` for deployment.

1. Push the project to GitHub.
2. In Render, select **New → Blueprint**.
3. Connect the GitHub repository.
4. Review the service configuration.
5. Deploy and open the generated application URL.

**Deployment note:** The demo uses SQLite. Render's standard filesystem is ephemeral, so data may reset after a restart or redeployment. Persistent production data would require a supported persistent database and appropriate configuration.

## Limitations

- All sample records are fictional.
- The application is not connected to RINL ERP or any live steel-plant system.
- The Oracle schema is provided for database-learning reference only.
- The default application database is SQLite.
- Authentication, role-based access, production-grade audit controls and persistent hosted database storage are not implemented.
- The project is an educational prototype and is not intended for operational plant decisions.

## Project Explanation

For a detailed explanation of the architecture, database relationships, business workflows, stock validation rules and interview questions, see [EXPLANATION.md](EXPLANATION.md).

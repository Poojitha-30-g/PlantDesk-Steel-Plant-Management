# PlantDesk — Steel Plant Inventory & Production Management

PlantDesk is an academic inventory and production management prototype built to practise database design and business workflows used in a steel-plant setting. It brings supplier records, material balances, purchase orders, goods receipts, quality checks and production consumption into one Flask application.

> **Project scope:** PlantDesk uses simulated data. It is not connected to RINL's live ERP, production systems or confidential company information. The Oracle SQL file is a reference schema, not proof of a working Oracle deployment.

## Screenshots

Add real screenshots from your running application in this section:

| Dashboard | Materials |
| --- | --- |
| `screenshots/dashboard.png` | `screenshots/materials.png` |

| Purchase orders | Stock movements |
| --- | --- |
| `screenshots/purchase-orders.png` | `screenshots/stock-movements.png` |

## What the application covers

- Dashboard summary for materials, low-stock alerts, pending purchase orders and recorded stock.\n- Stock-by-material horizontal bar chart, recent IN/OUT activity feed and orange-highlighted low-stock alert card.
- Supplier and raw-material registers.
- Purchase order creation and goods receipt tracking.
- Quality inspection with accepted and rejected quantities.
- Stock IN and OUT movements with an inventory balance check.
- Production batches with raw-material consumption.
- Inventory and purchase-order reports.
- Material search, stock-level filters, transaction history, material editing and guarded deletion.
- Responsive layout designed for desktop and smaller screens.

## Material maintenance and safe deletion

Material details can be edited without changing the current stock balance. Material deletion is a POST-only action with a browser confirmation popup. Before deletion, PlantDesk checks purchase orders, goods receipts, quality inspections, stock transactions and production consumption records. Purchase, receipt, quality or production links always block deletion so operational history is retained. If stock movements are the only links, deletion requires an explicit checkbox confirming that those movements will also be removed.

To clean the known accidental demo record from an existing Render SQLite demo database, set the Render environment variable `PLANTDESK_CLEANUP_TEST_MATERIAL` to `RM-005` and deploy once. Startup cleanup matches both the exact code `RM-005` and exact name `poiuyg`, refuses to proceed if purchase orders or production records are linked, and removes only that material plus its linked stock movements. After the deployment log confirms cleanup, remove the environment variable and redeploy. Do not set this variable for any other material.

## Main workflow

**Supplier → Purchase Order → Goods Receipt → Quality Inspection → Stock IN → Production Batch → Stock OUT**

A goods receipt does not automatically increase usable inventory. The quality inspection records accepted and rejected quantities. Only the accepted quantity is added to stock. During production, the application checks that the requested material consumption does not exceed the available balance.

## Technology

- Python and Flask
- Flask-SQLAlchemy / SQLAlchemy
- SQLite for the default local database
- Jinja templates, HTML and CSS
- Docker and Gunicorn for deployment

## Database design

The application currently uses eight main tables:

| Table | Purpose |
| --- | --- |
| `suppliers` | Supplier contact and address records |
| `materials` | Material master and current stock |
| `purchase_orders` | Material orders linked to suppliers and materials |
| `goods_receipts` | Quantities received against purchase orders |
| `quality_inspections` | Accepted/rejected quantities for a receipt |
| `stock_transactions` | Auditable stock IN and OUT movements |
| `production_batches` | Production batch details |
| `production_consumptions` | Material quantities used by a batch |

Primary keys identify each record. Foreign keys connect purchase orders to suppliers/materials, receipts to purchase orders, inspections to receipts, stock movements to materials, and production consumptions to batches/materials.

## Run locally (Ubuntu)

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

Open `http://127.0.0.1:5000`.

The application creates its tables on first launch and inserts sample suppliers/materials when the database has no material records. The default SQLite database is suitable for local learning and demonstration.

## Run tests

```bash
python -m pip install pytest
python -m pytest -q
```

The tests cover dashboard loading, stock-in updates, prevention of stock-out beyond the available balance, accepted/rejected inspection quantities, material editing, duplicate-code validation, linked-record deletion blocking, explicit stock-movement deletion confirmation and the exact-match demo cleanup helper.

## Deploy to Render

The repository includes `render.yaml` and `Procfile`. To deploy:

1. Push the project to GitHub.
2. In Render, choose **New → Blueprint** and select this repository.
3. Review the service settings and deploy.
4. Open the generated service URL and check the dashboard.

The demo uses SQLite and sample records. Render's standard filesystem is ephemeral, so changes made in a free instance may reset after a restart or redeploy. For persistent production data, configure a supported persistent database and update `DATABASE_URL`.

## Important limitations

- All sample records are fictional.
- No connection exists to RINL ERP or a live steel-plant system.
- Oracle schema files are provided for database-learning reference; the default app uses SQLite.
- The project is an educational prototype and is not intended for operational plant decisions.
- Authentication, role-based access, audit controls and production-grade database backups are future work.

## Project explanation

See [`EXPLANATION.md`](EXPLANATION.md) for the architecture, workflow, stock validation rules and a short interview explanation.

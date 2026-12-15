# Steel Plant Inventory & Production Management System

A beginner-friendly academic DBMS project built with Flask, SQLAlchemy, HTML, CSS and JavaScript-ready templates. The default local database is SQLite. An Oracle 12c Release 2 reference schema is included.

## Features

- Dashboard and low-stock overview
- Supplier register
- Raw-material register
- Stock IN and OUT movements
- Purchase order creation
- Goods receipt tracking
- Quality inspection
- Accepted material quantity updates inventory
- Production batches with raw-material consumption
- Inventory and purchase reports

## 1. Requirements

- Ubuntu or another operating system with Python 3.10+
- Python virtual environment support
- A web browser
- Optional: Docker, Oracle Database 12c Release 2 and DBeaver for the Oracle stage

## 2. Open the project

Extract the ZIP. Open the extracted `Steel-Plant-Management-System` folder in VS Code.

Open VS Code Terminal and make sure the terminal is in the folder that contains `run.py` and `requirements.txt`.

## 3. Create and activate the virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

## 4. Install dependencies

```bash
pip install -r requirements.txt
```

## 5. Create local configuration

```bash
cp .env.example .env
```

The example configuration uses SQLite and is intended for local learning.

## 6. Run the application

```bash
python run.py
```

Open this address in your browser:

```text
http://127.0.0.1:5000
```

Keep the terminal open while using the application. Press `Ctrl+C` in the terminal to stop the development server.

## 7. First-use workflow

1. Review the sample suppliers and materials.
2. Add a supplier if required.
3. Add a material if required.
4. Create a purchase order.
5. Record a goods receipt.
6. Inspect the receipt. Accepted quantity enters inventory.
7. Register a production batch and enter material consumption.
8. Review stock movements and reports.

## 8. Oracle 12c

The project includes `database/oracle_schema.sql` as a reference schema for Oracle Database 12c Release 2 (12.2). The default configuration is SQLite so the application can be explored before Oracle is installed.

Oracle setup requires official Oracle installation media, the Oracle license terms, and a correctly built/running Oracle container. Follow the official Oracle Docker image instructions. Do not download database images from unofficial sources.

After Oracle is configured, create a dedicated application user, run the reference schema in that user's schema, then configure the `DATABASE_URL` in `.env` with the actual host, port, service name, username and password. Do not copy an example service name without checking your container.

Example URI shape (replace every placeholder with your own settings):

```text
oracle+oracledb://USERNAME:PASSWORD@HOST:1521/?service_name=YOUR_SERVICE_NAME
```

The Oracle path is a setup stage and must be tested in the target environment. Do not claim Oracle is connected merely because the driver is installed.

## 9. Important notes

- All initial data is simulated.
- This is an educational prototype, not official steel-plant software.
- Do not use real confidential company or supplier data.
- `.env` contains local settings and must not be committed to GitHub.
- Before changing databases, back up any data you need.
- Review `docs/PROJECT_SCOPE.md`, `docs/TESTING_CHECKLIST.md` and `docs/REPORT_OUTLINE.md`.

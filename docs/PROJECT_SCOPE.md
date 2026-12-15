# Project scope

## Project title
Steel Plant Inventory & Production Management System

## Purpose
This educational application demonstrates how a steel-plant stores supplier, raw-material, purchase, receipt, inspection, stock movement and production records.

## Implemented workflows
- Supplier master records.
- Raw-material master records.
- Manual stock IN and OUT transactions.
- Purchase order creation.
- Goods receipt against purchase orders.
- Quality inspection with accepted and rejected quantities.
- Accepted goods are added to usable inventory.
- Production batch registration with raw-material consumption.
- Inventory and purchase summary reports.
- Low-stock review against minimum stock level.

## Limitations
- This is a student educational prototype using simulated data.
- It is not official software for any steel company.
- It does not implement user login, role-based access, approval workflow, tax calculation, multiple warehouses, lot/batch traceability, or production planning.
- The quality workflow allows one inspection record per goods receipt in this version.
- The purchase and receipt workflows are intentionally simplified.
- SQLite is the default database for local development. Oracle 12c setup must be completed and tested separately.
- The application has not been independently audited or certified for production use.

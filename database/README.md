# Database scripts

The Flask application creates its tables from the SQLAlchemy models when it starts.
The SQL file in this folder is a reference schema for Oracle Database 12c Release 2.

## Important

1. Back up any database before running schema scripts.
2. Do not run this reference script against a database that already has tables with these names.
3. The default project configuration uses SQLite for local practice.
4. Oracle connection details depend on the service name and credentials configured in your own Oracle container.
5. This project has not been certified against every Oracle 12c patch level. Test the Oracle connection and schema in your own environment before relying on it.

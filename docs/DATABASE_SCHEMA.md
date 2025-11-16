# NISC ABS Database Schema Requirements

This document outlines the expected Oracle database schema for NISC ABS integration.

## Important Note

**These are assumed table and column names.** The actual NISC ABS schema may differ. You will need to:
1. Consult your NISC ABS documentation or database administrator
2. Update the SQL queries in `database.py` to match your actual schema
3. Ensure your Oracle database user has appropriate SELECT permissions

## Expected Tables and Columns

### WORK_ORDERS

Main work order table containing header information.

| Column Name | Data Type | Description |
|------------|-----------|-------------|
| WORK_ORDER_NO | VARCHAR2 | Unique work order number (Primary Key) |
| WORK_ORDER_DESC | VARCHAR2 | Description of work performed |
| STATUS | VARCHAR2 | Status: 'OPEN', 'IN_PROGRESS', 'PENDING_CLOSEOUT', 'CLOSED' |
| OPEN_DATE | DATE | Date work order was opened |
| ESTIMATED_COST | NUMBER | Total estimated cost |
| ACTUAL_COST | NUMBER | Total actual cost |
| PROJECT_TYPE | VARCHAR2 | Type of project |
| LOCATION | VARCHAR2 | Physical location of work |
| WORK_TYPE | VARCHAR2 | Type of work (e.g., 'NEW_CONSTRUCTION', 'MAINTENANCE') |
| PLANT_ACCOUNT | VARCHAR2 | RUS plant account number |
| CREATED_BY | VARCHAR2 | User who created the work order |
| APPROVED_BY | VARCHAR2 | User who approved the work order |
| APPROVAL_DATE | DATE | Date of approval |

### WORK_ORDER_MATERIALS

Material charges associated with work orders.

| Column Name | Data Type | Description |
|------------|-----------|-------------|
| WORK_ORDER_NO | VARCHAR2 | Work order number (Foreign Key) |
| LINE_NO | NUMBER | Line item number |
| MATERIAL_CODE | VARCHAR2 | Material/inventory item code |
| MATERIAL_DESC | VARCHAR2 | Material description |
| QUANTITY_ESTIMATED | NUMBER | Estimated quantity |
| QUANTITY_ACTUAL | NUMBER | Actual quantity used |
| UNIT_COST_ESTIMATED | NUMBER | Estimated unit cost |
| UNIT_COST_ACTUAL | NUMBER | Actual unit cost |
| TOTAL_ESTIMATED | NUMBER | Total estimated cost (qty × unit cost) |
| TOTAL_ACTUAL | NUMBER | Total actual cost |
| INVENTORY_ACCOUNT | VARCHAR2 | Inventory account number |
| TRANSACTION_DATE | DATE | Date of material transaction |

### WORK_ORDER_LABOR

Labor charges associated with work orders.

| Column Name | Data Type | Description |
|------------|-----------|-------------|
| WORK_ORDER_NO | VARCHAR2 | Work order number (Foreign Key) |
| LINE_NO | NUMBER | Line item number |
| EMPLOYEE_ID | VARCHAR2 | Employee identifier |
| EMPLOYEE_NAME | VARCHAR2 | Employee name |
| LABOR_DATE | DATE | Date labor was performed |
| HOURS_WORKED | NUMBER | Hours worked |
| HOURLY_RATE | NUMBER | Hourly labor rate |
| TOTAL_LABOR_COST | NUMBER | Total labor cost (hours × rate) |
| LABOR_TYPE | VARCHAR2 | Type of labor |
| COST_CENTER | VARCHAR2 | Cost center code |

### WORK_ORDER_OVERHEAD

Overhead allocations for work orders.

| Column Name | Data Type | Description |
|------------|-----------|-------------|
| WORK_ORDER_NO | VARCHAR2 | Work order number (Foreign Key) |
| LINE_NO | NUMBER | Line item number |
| OVERHEAD_TYPE | VARCHAR2 | Type of overhead |
| OVERHEAD_DESC | VARCHAR2 | Overhead description |
| ESTIMATED_AMOUNT | NUMBER | Estimated overhead amount |
| ACTUAL_AMOUNT | NUMBER | Actual overhead amount |
| ALLOCATION_METHOD | VARCHAR2 | Method of allocation (e.g., 'PERCENTAGE', 'DIRECT') |
| COST_CENTER | VARCHAR2 | Cost center code |

### WORK_ORDER_EQUIPMENT

Equipment charges for work orders.

| Column Name | Data Type | Description |
|------------|-----------|-------------|
| WORK_ORDER_NO | VARCHAR2 | Work order number (Foreign Key) |
| LINE_NO | NUMBER | Line item number |
| EQUIPMENT_ID | VARCHAR2 | Equipment identifier |
| EQUIPMENT_DESC | VARCHAR2 | Equipment description |
| HOURS_USED | NUMBER | Hours equipment was used |
| RATE_PER_HOUR | NUMBER | Equipment hourly rate |
| TOTAL_COST | NUMBER | Total equipment cost |
| EQUIPMENT_TYPE | VARCHAR2 | Type of equipment |

### PLANT_ACCOUNTS

RUS plant account master table.

| Column Name | Data Type | Description |
|------------|-----------|-------------|
| ACCOUNT_NUMBER | VARCHAR2 | RUS plant account number (Primary Key) |
| ACCOUNT_NAME | VARCHAR2 | Account name |
| ACCOUNT_TYPE | VARCHAR2 | Account type |
| ACCOUNT_CATEGORY | VARCHAR2 | Account category |
| ACTIVE | VARCHAR2 | Active flag ('Y'/'N') |

## Schema Mapping Instructions

If your NISC ABS schema uses different names:

1. **Open `database.py`**
2. **Locate each SQL query in the `WorkOrderRepository` class**
3. **Replace table and column names** to match your schema

### Example Mapping

If NISC ABS uses `WO_MASTER` instead of `WORK_ORDERS` and `WO_NUMBER` instead of `WORK_ORDER_NO`:

**Before:**
```sql
SELECT
    wo.WORK_ORDER_NO,
    wo.WORK_ORDER_DESC,
    ...
FROM WORK_ORDERS wo
WHERE wo.WORK_ORDER_NO = :work_order_no
```

**After:**
```sql
SELECT
    wo.WO_NUMBER AS WORK_ORDER_NO,
    wo.WO_DESC AS WORK_ORDER_DESC,
    ...
FROM WO_MASTER wo
WHERE wo.WO_NUMBER = :work_order_no
```

## Required Database Permissions

The Oracle database user needs SELECT permissions on:
- WORK_ORDERS (or equivalent)
- WORK_ORDER_MATERIALS (or equivalent)
- WORK_ORDER_LABOR (or equivalent)
- WORK_ORDER_OVERHEAD (or equivalent)
- WORK_ORDER_EQUIPMENT (or equivalent)
- PLANT_ACCOUNTS (or equivalent)

Grant permissions example:
```sql
GRANT SELECT ON WORK_ORDERS TO your_app_user;
GRANT SELECT ON WORK_ORDER_MATERIALS TO your_app_user;
GRANT SELECT ON WORK_ORDER_LABOR TO your_app_user;
GRANT SELECT ON WORK_ORDER_OVERHEAD TO your_app_user;
GRANT SELECT ON WORK_ORDER_EQUIPMENT TO your_app_user;
GRANT SELECT ON PLANT_ACCOUNTS TO your_app_user;
```

## Verifying Schema

To verify your NISC ABS schema, run these Oracle queries:

```sql
-- List all work order tables
SELECT table_name
FROM all_tables
WHERE table_name LIKE '%WORK%ORDER%';

-- Describe work order table structure
DESC WORK_ORDERS;  -- Replace with actual table name

-- View sample data
SELECT * FROM WORK_ORDERS WHERE ROWNUM <= 5;
```

## Data Type Considerations

- **Dates**: Oracle DATE or TIMESTAMP types are converted to Python datetime
- **Numbers**: Oracle NUMBER types are converted to Python Decimal for financial calculations
- **Strings**: Oracle VARCHAR2 types are converted to Python strings

## Indexes for Performance

For optimal performance, ensure indexes exist on:
- WORK_ORDERS.WORK_ORDER_NO (Primary Key)
- WORK_ORDERS.STATUS
- WORK_ORDER_MATERIALS.WORK_ORDER_NO (Foreign Key)
- WORK_ORDER_LABOR.WORK_ORDER_NO (Foreign Key)
- WORK_ORDER_OVERHEAD.WORK_ORDER_NO (Foreign Key)
- WORK_ORDER_EQUIPMENT.WORK_ORDER_NO (Foreign Key)

## Testing Your Schema Mapping

After updating `database.py` with your schema:

1. Test database connection:
```python
python -c "from database import NISCABSConnection; db = NISCABSConnection(); db.connect(); print('Success')"
```

2. Test work order query:
```python
python -c "from database import NISCABSConnection, WorkOrderRepository; db = NISCABSConnection(); db.connect(); repo = WorkOrderRepository(db); wos = repo.get_open_work_orders(); print(f'Found {len(wos)} work orders')"
```

## Support

For questions about your specific NISC ABS schema:
- Contact NISC support
- Consult your NISC ABS database administrator
- Review NISC ABS documentation

# Work Order Reconciliation System

A Python-based web application for reconciling construction work orders from NISC ABS, ensuring compliance with RUS (Rural Utilities Service) accounting requirements and PRECorp's internal procedures.

## Overview

This application provides work order clerks with a comprehensive tool to:
- Review and reconcile construction work orders
- Compare estimated vs. actual costs for materials, labor, overhead, and equipment
- Identify variances and potential issues before closing work orders
- Ensure RUS compliance per Bulletin 1767B-1 and related regulations
- Generate reconciliation reports and export data to Excel

## Features

### Core Functionality
- **NISC ABS Integration**: Direct Oracle database connection to pull work order data
- **Comprehensive Reconciliation**: Analyzes materials, labor, overhead, and equipment charges
- **Variance Analysis**: Identifies cost differences between estimates and actuals
- **RUS Compliance Checks**: Validates work orders against RUS accounting requirements
- **Interactive Web Interface**: User-friendly interface for work order clerks
- **Excel Export**: Generate detailed reconciliation reports in Excel format
- **Closeout Checklist**: Guided checklist for proper work order closure

### RUS Compliance Features
- Plant account validation
- Major plant addition identification ($100,000+ threshold)
- Construction Work Plan (CWP) requirements checking
- Approval tracking and validation
- Documentation completeness verification
- Compliance with RUS Bulletin 1767B-1 standards

## Technology Stack

- **Backend**: Python 3.9+, Flask 3.0
- **Database**: Oracle (NISC ABS)
- **Database Driver**: cx_Oracle 8.3
- **Frontend**: HTML5, CSS3, Jinja2 templates
- **Data Processing**: Pandas, openpyxl
- **Deployment**: On-premises server

## Project Structure

```
Reconciliation/
├── app.py                      # Flask application entry point
├── config.py                   # Configuration management
├── database.py                 # Oracle database connection and queries
├── models.py                   # Data models for work orders
├── reconciliation_service.py   # Business logic for reconciliation
├── requirements.txt            # Python dependencies
├── .env.example               # Environment variables template
├── .gitignore                 # Git ignore rules
├── templates/                 # HTML templates
│   ├── base.html
│   ├── index.html
│   ├── work_order_detail.html
│   ├── reconciliation_report.html
│   ├── 404.html
│   └── 500.html
├── static/
│   └── css/
│       └── style.css          # Application styles
└── docs/
    ├── INSTALLATION.md        # Installation guide
    ├── USER_GUIDE.md          # User documentation
    └── DATABASE_SCHEMA.md     # Expected database schema
```

## Quick Start

### Prerequisites
- Python 3.9 or higher
- Access to NISC ABS Oracle database
- Oracle Instant Client (for cx_Oracle)

### Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd Reconciliation
```

2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Configure environment:
```bash
cp .env.example .env
# Edit .env with your database credentials and settings
```

5. Run the application:
```bash
python app.py
```

6. Access the application at `http://localhost:5000`

## Configuration

Edit the `.env` file with your specific settings:

```ini
# Oracle Database Configuration (NISC ABS)
ORACLE_USER=your_username
ORACLE_PASSWORD=your_password
ORACLE_DSN=your_host:1521/your_service_name

# Flask Configuration
SECRET_KEY=change_this_to_a_random_secret_key

# Application Settings
WORK_ORDER_THRESHOLD=1000.00
VARIANCE_TOLERANCE_PERCENT=5.0
```

## Usage

### For Work Order Clerks

1. **View Open Work Orders**: The home page displays all work orders pending reconciliation
2. **Review Details**: Click "View" to see complete work order details including materials, labor, overhead
3. **Perform Reconciliation**: Click "Reconcile" to run automated checks and generate a report
4. **Review Issues**: Address any errors or warnings identified during reconciliation
5. **Complete Checklist**: Use the closeout checklist to ensure all requirements are met
6. **Export Reports**: Download Excel reports for documentation and review
7. **Close Work Order**: Once all issues are resolved, proceed with closing

### Key Reconciliation Checks

The system automatically validates:
- Material quantity and cost variances
- Labor charge accuracy and calculations
- Overhead allocation and rates
- Total cost reconciliation
- Plant account assignment
- Required approvals
- Documentation completeness
- RUS compliance requirements

## RUS Compliance

This system implements requirements from:
- **RUS Bulletin 1767B-1**: Uniform System of Accounts - Electric Program
- **7 CFR Part 1767**: Accounting Requirements for RUS Electric Borrowers
- **RUS Bulletin 1724D-101B**: Construction Work Plans
- **RUS Form 595**: Work order documentation requirements

### Variance Thresholds

- Default tolerance: 5% (configurable)
- Warnings: Variances between 5-10%
- Errors: Variances exceeding 10%
- Major additions: Work orders ≥ $100,000 require additional RUS reporting

## Database Schema

The application expects the following NISC ABS Oracle tables:
- `WORK_ORDERS`: Main work order information
- `WORK_ORDER_MATERIALS`: Material line items
- `WORK_ORDER_LABOR`: Labor charges
- `WORK_ORDER_OVERHEAD`: Overhead allocations
- `WORK_ORDER_EQUIPMENT`: Equipment charges
- `PLANT_ACCOUNTS`: RUS plant account master

See `docs/DATABASE_SCHEMA.md` for detailed schema requirements.

## Security Considerations

- Store database credentials securely in `.env` file (never commit to git)
- Use strong `SECRET_KEY` for Flask session management
- Restrict network access to on-premises deployment only
- Implement appropriate Oracle database user permissions
- Regular security updates for dependencies

## Troubleshooting

### Database Connection Issues
- Verify Oracle Instant Client is installed
- Check `ORACLE_DSN` format: `host:port/service_name`
- Ensure database user has SELECT permissions on required tables
- Test connection using Oracle SQL*Plus or similar tool

### Application Errors
- Check logs for detailed error messages
- Verify all required environment variables are set
- Ensure Python dependencies are correctly installed
- Review Oracle database table names and column mappings

## Support and Maintenance

### Updating Dependencies
```bash
pip install --upgrade -r requirements.txt
```

### Database Schema Changes
If NISC ABS schema changes, update queries in `database.py` accordingly.

### Customization
- Variance thresholds: Edit `config.py`
- RUS thresholds: Edit `config.py`
- Additional checks: Modify `reconciliation_service.py`
- UI customization: Edit templates and `static/css/style.css`

## Contributing

This is an internal PRECorp application. For changes or enhancements:
1. Create a feature branch
2. Test thoroughly with NISC ABS test environment
3. Document any schema or configuration changes
4. Submit for internal review

## License

Internal PRECorp application - All rights reserved

## Version History

- **v1.0.0** (2025): Initial release
  - NISC ABS Oracle integration
  - RUS compliance checks
  - Web-based reconciliation interface
  - Excel export functionality

## Contact

For technical support or questions, contact PRECorp IT Department.

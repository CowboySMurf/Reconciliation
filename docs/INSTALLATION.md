# Installation Guide

Complete installation instructions for the Work Order Reconciliation System.

## System Requirements

### Hardware
- Server or workstation with minimum 4GB RAM
- 10GB available disk space
- Network access to NISC ABS Oracle database

### Software Prerequisites
- **Operating System**: Linux (recommended), Windows Server, or macOS
- **Python**: Version 3.9 or higher
- **Oracle Instant Client**: Version 19.x or compatible with your NISC ABS Oracle version
- **Database Access**: NISC ABS Oracle database credentials with SELECT permissions

## Installation Steps

### 1. Install Python

#### Linux (Ubuntu/Debian)
```bash
sudo apt update
sudo apt install python3.9 python3.9-venv python3-pip
```

#### Linux (RHEL/CentOS)
```bash
sudo yum install python39 python39-pip
```

#### Windows
Download and install Python 3.9+ from [python.org](https://www.python.org/downloads/)

Make sure to check "Add Python to PATH" during installation.

### 2. Install Oracle Instant Client

Oracle Instant Client is required for cx_Oracle to connect to Oracle databases.

#### Linux
```bash
# Download Oracle Instant Client (replace with your version)
wget https://download.oracle.com/otn_software/linux/instantclient/1923000/instantclient-basic-linux.x64-19.23.0.0.0dbru.zip

# Extract
unzip instantclient-basic-linux.x64-19.23.0.0.0dbru.zip
sudo mv instantclient_19_23 /opt/oracle/

# Set environment variables
echo 'export LD_LIBRARY_PATH=/opt/oracle/instantclient_19_23:$LD_LIBRARY_PATH' >> ~/.bashrc
source ~/.bashrc
```

#### Windows
1. Download Oracle Instant Client from Oracle website
2. Extract to `C:\oracle\instantclient_19_23`
3. Add `C:\oracle\instantclient_19_23` to System PATH

#### Verify Installation
```bash
# Should show Oracle client library path
python -c "import cx_Oracle; print(cx_Oracle.clientversion())"
```

### 3. Clone or Download Application

```bash
# Clone from git (if applicable)
git clone <repository-url>
cd Reconciliation

# Or download and extract ZIP file
# Then navigate to the directory
cd Reconciliation
```

### 4. Create Virtual Environment

```bash
# Create virtual environment
python3 -m venv venv

# Activate virtual environment
# Linux/Mac:
source venv/bin/activate

# Windows:
venv\Scripts\activate
```

### 5. Install Python Dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

This will install:
- Flask and related web framework components
- cx_Oracle for Oracle database connectivity
- Pandas and openpyxl for Excel export
- Other required dependencies

### 6. Configure Environment Variables

```bash
# Copy example environment file
cp .env.example .env

# Edit with your settings
nano .env  # or use your preferred editor
```

Edit `.env` with your configuration:

```ini
# Oracle Database Configuration (NISC ABS)
ORACLE_USER=your_nisc_username
ORACLE_PASSWORD=your_secure_password
ORACLE_DSN=nisc_server:1521/NISC_SERVICE

# Flask Configuration
FLASK_APP=app.py
FLASK_ENV=production  # Use 'development' for testing
SECRET_KEY=generate_a_long_random_secret_key_here

# Application Settings
WORK_ORDER_THRESHOLD=1000.00
VARIANCE_TOLERANCE_PERCENT=5.0
```

**Generate a secure SECRET_KEY:**
```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

### 7. Update Database Schema Mapping

**Important**: NISC ABS table and column names may differ from the assumed schema.

1. Review your NISC ABS database schema
2. Edit `database.py` to match your actual table/column names
3. See `docs/DATABASE_SCHEMA.md` for detailed mapping instructions

### 8. Test Database Connection

```bash
# Activate virtual environment if not already active
source venv/bin/activate  # Linux/Mac
# or
venv\Scripts\activate  # Windows

# Test connection
python -c "from database import NISCABSConnection; db = NISCABSConnection(); db.connect(); print('Connection successful!'); db.disconnect()"
```

If successful, you should see "Connection successful!"

### 9. Run the Application

#### Development Mode (for testing)
```bash
python app.py
```

Access at: `http://localhost:5000`

#### Production Deployment

For production, use a WSGI server like Gunicorn:

**Install Gunicorn:**
```bash
pip install gunicorn
```

**Run with Gunicorn:**
```bash
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

- `-w 4`: 4 worker processes
- `-b 0.0.0.0:5000`: Bind to all interfaces on port 5000
- Adjust based on your server resources

## Production Deployment Options

### Option 1: Systemd Service (Linux)

Create `/etc/systemd/system/work-order-reconciliation.service`:

```ini
[Unit]
Description=Work Order Reconciliation System
After=network.target

[Service]
User=appuser
WorkingDirectory=/home/appuser/Reconciliation
Environment="PATH=/home/appuser/Reconciliation/venv/bin"
ExecStart=/home/appuser/Reconciliation/venv/bin/gunicorn -w 4 -b 0.0.0.0:5000 app:app
Restart=always

[Install]
WantedBy=multi-user.target
```

**Enable and start:**
```bash
sudo systemctl daemon-reload
sudo systemctl enable work-order-reconciliation
sudo systemctl start work-order-reconciliation
sudo systemctl status work-order-reconciliation
```

### Option 2: Nginx Reverse Proxy

Install Nginx and configure as reverse proxy:

```nginx
server {
    listen 80;
    server_name workorder.precorp.local;

    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }
}
```

### Option 3: Apache with mod_wsgi

Configure Apache with mod_wsgi for Flask deployment.

### Option 4: Windows Service

Use NSSM (Non-Sucking Service Manager) to run as Windows service.

## Security Hardening

### File Permissions

```bash
# Protect sensitive files
chmod 600 .env
chmod 700 venv/
```

### Firewall Configuration

```bash
# Allow only internal network access
sudo ufw allow from 192.168.0.0/16 to any port 5000
```

### Database User Permissions

Grant only SELECT permissions:
```sql
GRANT SELECT ON WORK_ORDERS TO reconciliation_user;
GRANT SELECT ON WORK_ORDER_MATERIALS TO reconciliation_user;
-- etc.
```

Do NOT grant INSERT, UPDATE, DELETE permissions unless required.

## Troubleshooting

### cx_Oracle Import Error

**Error**: `ImportError: DPI-1047: Cannot locate a 64-bit Oracle Client library`

**Solution**:
- Ensure Oracle Instant Client is installed
- Verify LD_LIBRARY_PATH (Linux) or PATH (Windows) includes Instant Client directory
- Ensure 64-bit Python matches 64-bit Oracle client

### Database Connection Timeout

**Error**: `ORA-12170: TNS:Connect timeout occurred`

**Solutions**:
- Verify network connectivity to Oracle server
- Check firewall rules allow Oracle port (default 1521)
- Verify DSN format: `host:port/service_name`
- Test with SQL*Plus or other Oracle tool first

### Permission Denied Errors

**Error**: `ORA-00942: table or view does not exist`

**Solutions**:
- Verify table names match your NISC ABS schema
- Ensure database user has SELECT permissions
- Check table owner/schema (may need to prefix tables: `SCHEMA.TABLE_NAME`)

### Module Not Found

**Error**: `ModuleNotFoundError: No module named 'flask'`

**Solution**:
- Ensure virtual environment is activated
- Run `pip install -r requirements.txt`

## Verification Checklist

- [ ] Python 3.9+ installed
- [ ] Oracle Instant Client installed and configured
- [ ] Virtual environment created and activated
- [ ] Dependencies installed from requirements.txt
- [ ] .env file configured with database credentials
- [ ] Database schema mapped correctly in database.py
- [ ] Database connection test successful
- [ ] Application starts without errors
- [ ] Can access web interface
- [ ] Can view work orders (or see appropriate error messages)

## Next Steps

After successful installation:
1. Review `docs/USER_GUIDE.md` for usage instructions
2. Test with a sample work order
3. Configure production deployment as needed
4. Train work order clerks on system usage

## Support

For installation issues:
- Review error logs in console output
- Check database connectivity separately
- Verify all prerequisites are installed
- Consult NISC support for database schema questions

## Upgrading

To upgrade to a newer version:

```bash
# Backup current installation
cp .env .env.backup
cp database.py database.py.backup

# Pull updates
git pull  # or download new version

# Update dependencies
source venv/bin/activate
pip install --upgrade -r requirements.txt

# Restart service
sudo systemctl restart work-order-reconciliation
```

"""
Work Order Reconciliation Web Application
Flask-based application for reconciling NISC ABS work orders
"""
from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from config import config
from database import NISCABSConnection, WorkOrderRepository
from models import WorkOrder, Material, Labor, Overhead, Equipment
from reconciliation_service import WorkOrderReconciliationService
from decimal import Decimal
from datetime import datetime
import logging
import os

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)
env = os.getenv('FLASK_ENV', 'development')
app.config.from_object(config[env])

# Initialize services
reconciliation_service = WorkOrderReconciliationService()


@app.context_processor
def utility_processor():
    """Add utility functions to template context"""
    def current_year():
        return datetime.now().year
    return dict(current_year=current_year)


def build_work_order_from_data(work_order_data, materials_data, labor_data,
                                overhead_data, equipment_data) -> WorkOrder:
    """
    Build a WorkOrder object from database query results

    Args:
        work_order_data: Dictionary of work order basic info
        materials_data: List of material records
        labor_data: List of labor records
        overhead_data: List of overhead records
        equipment_data: List of equipment records

    Returns:
        WorkOrder object with all data populated
    """
    # Build materials list
    materials = [
        Material(
            line_no=m['LINE_NO'],
            material_code=m['MATERIAL_CODE'],
            material_desc=m['MATERIAL_DESC'],
            quantity_estimated=float(m['QUANTITY_ESTIMATED']),
            quantity_actual=float(m['QUANTITY_ACTUAL']),
            unit_cost_estimated=Decimal(str(m['UNIT_COST_ESTIMATED'])),
            unit_cost_actual=Decimal(str(m['UNIT_COST_ACTUAL'])),
            total_estimated=Decimal(str(m['TOTAL_ESTIMATED'])),
            total_actual=Decimal(str(m['TOTAL_ACTUAL'])),
            inventory_account=m['INVENTORY_ACCOUNT'],
            transaction_date=m.get('TRANSACTION_DATE')
        )
        for m in materials_data
    ]

    # Build labor list
    labor = [
        Labor(
            line_no=l['LINE_NO'],
            employee_id=l['EMPLOYEE_ID'],
            employee_name=l['EMPLOYEE_NAME'],
            labor_date=l['LABOR_DATE'],
            hours_worked=float(l['HOURS_WORKED']),
            hourly_rate=Decimal(str(l['HOURLY_RATE'])),
            total_labor_cost=Decimal(str(l['TOTAL_LABOR_COST'])),
            labor_type=l['LABOR_TYPE'],
            cost_center=l['COST_CENTER']
        )
        for l in labor_data
    ]

    # Build overhead list
    overhead = [
        Overhead(
            line_no=o['LINE_NO'],
            overhead_type=o['OVERHEAD_TYPE'],
            overhead_desc=o['OVERHEAD_DESC'],
            estimated_amount=Decimal(str(o['ESTIMATED_AMOUNT'])),
            actual_amount=Decimal(str(o['ACTUAL_AMOUNT'])),
            allocation_method=o['ALLOCATION_METHOD'],
            cost_center=o['COST_CENTER']
        )
        for o in overhead_data
    ]

    # Build equipment list
    equipment = [
        Equipment(
            line_no=e['LINE_NO'],
            equipment_id=e['EQUIPMENT_ID'],
            equipment_desc=e['EQUIPMENT_DESC'],
            hours_used=float(e['HOURS_USED']),
            rate_per_hour=Decimal(str(e['RATE_PER_HOUR'])),
            total_cost=Decimal(str(e['TOTAL_COST'])),
            equipment_type=e['EQUIPMENT_TYPE']
        )
        for e in equipment_data
    ]

    # Build work order
    work_order = WorkOrder(
        work_order_no=work_order_data['WORK_ORDER_NO'],
        work_order_desc=work_order_data['WORK_ORDER_DESC'],
        status=work_order_data['STATUS'],
        open_date=work_order_data['OPEN_DATE'],
        estimated_cost=Decimal(str(work_order_data['ESTIMATED_COST'])),
        actual_cost=Decimal(str(work_order_data['ACTUAL_COST'])),
        project_type=work_order_data['PROJECT_TYPE'],
        location=work_order_data['LOCATION'],
        work_type=work_order_data['WORK_TYPE'],
        plant_account=work_order_data['PLANT_ACCOUNT'],
        created_by=work_order_data.get('CREATED_BY'),
        approved_by=work_order_data.get('APPROVED_BY'),
        approval_date=work_order_data.get('APPROVAL_DATE'),
        materials=materials,
        labor=labor,
        overhead=overhead,
        equipment=equipment
    )

    return work_order


@app.route('/')
def index():
    """Home page - list of open work orders"""
    try:
        with NISCABSConnection() as db:
            repo = WorkOrderRepository(db)
            work_orders = repo.get_open_work_orders()

        return render_template('index.html', work_orders=work_orders)

    except Exception as e:
        logger.error(f"Error loading work orders: {e}")
        flash(f"Error connecting to database: {str(e)}", 'error')
        return render_template('index.html', work_orders=[])


@app.route('/work_order/<work_order_no>')
def work_order_detail(work_order_no):
    """Work order detail page"""
    try:
        with NISCABSConnection() as db:
            repo = WorkOrderRepository(db)

            # Get work order and all related data
            wo_data = repo.get_work_order_details(work_order_no)
            if not wo_data:
                flash(f"Work order {work_order_no} not found", 'error')
                return redirect(url_for('index'))

            materials = repo.get_work_order_materials(work_order_no)
            labor = repo.get_work_order_labor(work_order_no)
            overhead = repo.get_work_order_overhead(work_order_no)
            equipment = repo.get_work_order_equipment(work_order_no)

        # Build work order object
        work_order = build_work_order_from_data(wo_data, materials, labor, overhead, equipment)

        return render_template('work_order_detail.html', work_order=work_order)

    except Exception as e:
        logger.error(f"Error loading work order {work_order_no}: {e}")
        flash(f"Error loading work order: {str(e)}", 'error')
        return redirect(url_for('index'))


@app.route('/work_order/<work_order_no>/reconcile', methods=['GET', 'POST'])
def reconcile_work_order(work_order_no):
    """Reconcile a work order"""
    try:
        with NISCABSConnection() as db:
            repo = WorkOrderRepository(db)

            # Get work order and all related data
            wo_data = repo.get_work_order_details(work_order_no)
            if not wo_data:
                flash(f"Work order {work_order_no} not found", 'error')
                return redirect(url_for('index'))

            materials = repo.get_work_order_materials(work_order_no)
            labor = repo.get_work_order_labor(work_order_no)
            overhead = repo.get_work_order_overhead(work_order_no)
            equipment = repo.get_work_order_equipment(work_order_no)

        # Build work order object
        work_order = build_work_order_from_data(wo_data, materials, labor, overhead, equipment)

        # Perform reconciliation
        reconciled_by = request.form.get('user_name', 'System')
        report = reconciliation_service.reconcile_work_order(work_order, reconciled_by)

        # Get closeout checklist
        checklist = reconciliation_service.get_closeout_checklist(work_order)

        return render_template(
            'reconciliation_report.html',
            report=report,
            checklist=checklist
        )

    except Exception as e:
        logger.error(f"Error reconciling work order {work_order_no}: {e}")
        flash(f"Error during reconciliation: {str(e)}", 'error')
        return redirect(url_for('work_order_detail', work_order_no=work_order_no))


@app.route('/work_order/<work_order_no>/export')
def export_reconciliation(work_order_no):
    """Export reconciliation report to Excel"""
    try:
        import pandas as pd
        from io import BytesIO
        from flask import send_file

        with NISCABSConnection() as db:
            repo = WorkOrderRepository(db)

            wo_data = repo.get_work_order_details(work_order_no)
            if not wo_data:
                flash(f"Work order {work_order_no} not found", 'error')
                return redirect(url_for('index'))

            materials = repo.get_work_order_materials(work_order_no)
            labor = repo.get_work_order_labor(work_order_no)
            overhead = repo.get_work_order_overhead(work_order_no)
            equipment = repo.get_work_order_equipment(work_order_no)

        work_order = build_work_order_from_data(wo_data, materials, labor, overhead, equipment)
        report = reconciliation_service.reconcile_work_order(work_order)

        # Create Excel file
        output = BytesIO()
        with pd.ExcelWriter(output, engine='openpyxl') as writer:
            # Summary sheet
            summary_data = {
                'Work Order': [work_order.work_order_no],
                'Description': [work_order.work_order_desc],
                'Estimated Cost': [float(work_order.estimated_cost)],
                'Actual Cost': [float(work_order.actual_cost)],
                'Variance': [float(work_order.cost_variance)],
                'Variance %': [work_order.variance_percent],
                'Status': [work_order.status]
            }
            pd.DataFrame(summary_data).to_excel(writer, sheet_name='Summary', index=False)

            # Issues sheet
            if report.issues:
                issues_data = {
                    'Severity': [i.severity for i in report.issues],
                    'Category': [i.category for i in report.issues],
                    'Description': [i.description for i in report.issues],
                    'Recommendation': [i.recommendation for i in report.issues]
                }
                pd.DataFrame(issues_data).to_excel(writer, sheet_name='Issues', index=False)

        output.seek(0)
        return send_file(
            output,
            mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
            as_attachment=True,
            download_name=f'reconciliation_{work_order_no}_{datetime.now().strftime("%Y%m%d")}.xlsx'
        )

    except Exception as e:
        logger.error(f"Error exporting reconciliation: {e}")
        flash(f"Error exporting report: {str(e)}", 'error')
        return redirect(url_for('work_order_detail', work_order_no=work_order_no))


@app.route('/api/work_orders')
def api_work_orders():
    """API endpoint to get list of open work orders"""
    try:
        with NISCABSConnection() as db:
            repo = WorkOrderRepository(db)
            work_orders = repo.get_open_work_orders()

        # Convert datetime objects to strings for JSON serialization
        for wo in work_orders:
            for key, value in wo.items():
                if isinstance(value, datetime):
                    wo[key] = value.isoformat()
                elif isinstance(value, Decimal):
                    wo[key] = float(value)

        return jsonify(work_orders)

    except Exception as e:
        logger.error(f"API error: {e}")
        return jsonify({'error': str(e)}), 500


@app.errorhandler(404)
def not_found(error):
    """404 error handler"""
    return render_template('404.html'), 404


@app.errorhandler(500)
def internal_error(error):
    """500 error handler"""
    logger.error(f"Internal error: {error}")
    return render_template('500.html'), 500


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)

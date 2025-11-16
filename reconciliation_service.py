"""
Work Order Reconciliation Service
Implements RUS compliance checks and reconciliation logic
"""
from typing import List
from decimal import Decimal
from models import WorkOrder, ReconciliationReport, Material, Labor, Overhead
from config import Config
import logging

logger = logging.getLogger(__name__)


class WorkOrderReconciliationService:
    """Service for reconciling work orders according to RUS requirements"""

    def __init__(self, variance_tolerance: float = None):
        """
        Initialize reconciliation service

        Args:
            variance_tolerance: Acceptable variance percentage (default from config)
        """
        self.variance_tolerance = variance_tolerance or Config.VARIANCE_TOLERANCE_PERCENT

    def reconcile_work_order(self, work_order: WorkOrder, reconciled_by: str = None) -> ReconciliationReport:
        """
        Perform complete reconciliation of a work order

        Args:
            work_order: WorkOrder to reconcile
            reconciled_by: User performing reconciliation

        Returns:
            ReconciliationReport with all issues identified
        """
        report = ReconciliationReport(
            work_order=work_order,
            reconciled_by=reconciled_by
        )

        # Run all reconciliation checks
        self._check_material_variances(work_order, report)
        self._check_labor_charges(work_order, report)
        self._check_overhead_allocation(work_order, report)
        self._check_cost_variances(work_order, report)
        self._check_rus_compliance(work_order, report)
        self._check_plant_account(work_order, report)
        self._check_documentation(work_order, report)
        self._check_cost_totals(work_order, report)

        logger.info(f"Reconciliation completed for WO {work_order.work_order_no}: "
                   f"{len(report.issues)} issues found")

        return report

    def _check_material_variances(self, work_order: WorkOrder, report: ReconciliationReport):
        """Check material quantity and cost variances"""
        for material in work_order.materials:
            # Check quantity variance
            if material.quantity_actual != material.quantity_estimated:
                qty_variance_pct = 0
                if material.quantity_estimated > 0:
                    qty_variance_pct = abs(
                        (material.quantity_variance / material.quantity_estimated) * 100
                    )

                if qty_variance_pct > self.variance_tolerance:
                    report.add_issue(
                        severity='WARNING',
                        category='MATERIAL',
                        description=f"Material {material.material_code} quantity variance: "
                                  f"{material.quantity_variance:+.2f} "
                                  f"({qty_variance_pct:+.1f}%)",
                        recommendation="Verify material usage and adjust estimate if needed",
                        line_reference=f"Material Line {material.line_no}"
                    )

            # Check cost variance
            if abs(material.variance_percent) > self.variance_tolerance:
                report.add_issue(
                    severity='WARNING',
                    category='MATERIAL',
                    description=f"Material {material.material_code} cost variance: "
                              f"${material.cost_variance:+,.2f} "
                              f"({material.variance_percent:+.1f}%)",
                    recommendation="Review pricing and ensure correct unit costs",
                    line_reference=f"Material Line {material.line_no}"
                )

            # Check for zero or negative costs
            if material.unit_cost_actual <= 0:
                report.add_issue(
                    severity='ERROR',
                    category='MATERIAL',
                    description=f"Material {material.material_code} has invalid unit cost: "
                              f"${material.unit_cost_actual}",
                    recommendation="Correct unit cost before closing work order",
                    line_reference=f"Material Line {material.line_no}"
                )

            # Check for missing inventory account
            if not material.inventory_account:
                report.add_issue(
                    severity='ERROR',
                    category='MATERIAL',
                    description=f"Material {material.material_code} missing inventory account",
                    recommendation="Assign proper inventory account per RUS requirements",
                    line_reference=f"Material Line {material.line_no}"
                )

    def _check_labor_charges(self, work_order: WorkOrder, report: ReconciliationReport):
        """Check labor charges for completeness and accuracy"""
        if not work_order.labor:
            report.add_issue(
                severity='WARNING',
                category='LABOR',
                description="No labor charges recorded for this work order",
                recommendation="Verify if labor was incurred and record appropriately"
            )
            return

        total_hours = sum(l.hours_worked for l in work_order.labor)

        # Check for zero labor hours
        if total_hours == 0:
            report.add_issue(
                severity='WARNING',
                category='LABOR',
                description="Total labor hours is zero",
                recommendation="Verify labor charges are complete"
            )

        # Check for invalid rates or costs
        for labor in work_order.labor:
            if labor.hourly_rate <= 0:
                report.add_issue(
                    severity='ERROR',
                    category='LABOR',
                    description=f"Invalid hourly rate for {labor.employee_name}: "
                              f"${labor.hourly_rate}",
                    recommendation="Correct hourly rate before closing",
                    line_reference=f"Labor Line {labor.line_no}"
                )

            # Validate calculation
            expected_cost = Decimal(str(labor.hours_worked)) * labor.hourly_rate
            if abs(expected_cost - labor.total_labor_cost) > Decimal('0.01'):
                report.add_issue(
                    severity='ERROR',
                    category='LABOR',
                    description=f"Labor cost calculation error for {labor.employee_name}: "
                              f"Expected ${expected_cost:.2f}, got ${labor.total_labor_cost:.2f}",
                    recommendation="Recalculate labor cost",
                    line_reference=f"Labor Line {labor.line_no}"
                )

    def _check_overhead_allocation(self, work_order: WorkOrder, report: ReconciliationReport):
        """Check overhead allocation and variances"""
        for overhead in work_order.overhead:
            # Check variance
            if overhead.variance != 0:
                variance_pct = 0
                if overhead.estimated_amount > 0:
                    variance_pct = abs(
                        float((overhead.variance / overhead.estimated_amount) * 100)
                    )

                severity = 'WARNING' if variance_pct <= self.variance_tolerance else 'ERROR'

                report.add_issue(
                    severity=severity,
                    category='OVERHEAD',
                    description=f"Overhead {overhead.overhead_type} variance: "
                              f"${overhead.variance:+,.2f} ({variance_pct:+.1f}%)",
                    recommendation="Review overhead allocation method and rates",
                    line_reference=f"Overhead Line {overhead.line_no}"
                )

            # Validate allocation method is specified
            if not overhead.allocation_method:
                report.add_issue(
                    severity='WARNING',
                    category='OVERHEAD',
                    description=f"Overhead {overhead.overhead_type} missing allocation method",
                    recommendation="Document allocation method per RUS requirements"
                )

    def _check_cost_variances(self, work_order: WorkOrder, report: ReconciliationReport):
        """Check overall cost variance between estimated and actual"""
        variance_pct = abs(work_order.variance_percent)

        if variance_pct > self.variance_tolerance:
            severity = 'WARNING' if variance_pct <= 10 else 'ERROR'

            report.add_issue(
                severity=severity,
                category='COST_VARIANCE',
                description=f"Total cost variance: ${work_order.cost_variance:+,.2f} "
                          f"({work_order.variance_percent:+.1f}%)",
                recommendation="Review and document reasons for variance. "
                             "Variances >10% require management approval per RUS guidelines."
            )

    def _check_cost_totals(self, work_order: WorkOrder, report: ReconciliationReport):
        """Verify that line item totals match work order total"""
        calculated_total = work_order.calculated_actual_cost
        recorded_total = work_order.actual_cost

        difference = abs(calculated_total - recorded_total)

        if difference > Decimal('0.01'):  # Allow for rounding
            report.add_issue(
                severity='ERROR',
                category='COST_VARIANCE',
                description=f"Work order total mismatch: "
                          f"Calculated ${calculated_total:,.2f} vs "
                          f"Recorded ${recorded_total:,.2f} "
                          f"(Difference: ${difference:,.2f})",
                recommendation="Reconcile line items with work order total before closing"
            )

    def _check_rus_compliance(self, work_order: WorkOrder, report: ReconciliationReport):
        """Check RUS-specific compliance requirements"""

        # Check for major plant additions (RUS reporting threshold)
        if work_order.actual_cost >= Config.RUS_MAJOR_PLANT_ADDITIONS_THRESHOLD:
            report.add_issue(
                severity='INFO',
                category='RUS_COMPLIANCE',
                description=f"Work order exceeds major plant addition threshold "
                          f"(${Config.RUS_MAJOR_PLANT_ADDITIONS_THRESHOLD:,.2f})",
                recommendation="Ensure proper documentation for RUS reporting on Form 595"
            )

        # Check work order has required approvals
        if not work_order.approved_by:
            report.add_issue(
                severity='ERROR',
                category='RUS_COMPLIANCE',
                description="Work order missing required approval",
                recommendation="Obtain management approval before closing per RUS Bulletin 1767B-1"
            )

        # Verify plant account is assigned
        if not work_order.plant_account:
            report.add_issue(
                severity='ERROR',
                category='RUS_COMPLIANCE',
                description="Plant account not assigned",
                recommendation="Assign appropriate RUS plant account per Uniform System of Accounts"
            )

        # Check for construction work plan requirements
        if work_order.work_type in ['NEW_CONSTRUCTION', 'MAJOR_EXTENSION']:
            report.add_issue(
                severity='INFO',
                category='RUS_COMPLIANCE',
                description="Construction work may require Construction Work Plan (CWP) documentation",
                recommendation="Verify CWP documentation per RUS Bulletin 1724D-101B"
            )

    def _check_plant_account(self, work_order: WorkOrder, report: ReconciliationReport):
        """Validate plant account assignment"""
        if not work_order.plant_account:
            return  # Already flagged in RUS compliance check

        # Basic validation of plant account format (RUS accounts are typically 3-digit)
        account = work_order.plant_account.strip()

        if not account.isdigit() or len(account) < 3:
            report.add_issue(
                severity='ERROR',
                category='RUS_COMPLIANCE',
                description=f"Invalid plant account format: {work_order.plant_account}",
                recommendation="Use valid RUS plant account number per Bulletin 1767B-1"
            )

    def _check_documentation(self, work_order: WorkOrder, report: ReconciliationReport):
        """Check for required documentation completeness"""

        # Check if description is adequate
        if not work_order.work_order_desc or len(work_order.work_order_desc.strip()) < 10:
            report.add_issue(
                severity='WARNING',
                category='DOCUMENTATION',
                description="Work order description is missing or inadequate",
                recommendation="Provide detailed description of work performed"
            )

        # Check location is specified
        if not work_order.location:
            report.add_issue(
                severity='WARNING',
                category='DOCUMENTATION',
                description="Work order location not specified",
                recommendation="Document location for asset tracking"
            )

    def get_closeout_checklist(self, work_order: WorkOrder) -> List[str]:
        """
        Generate closeout checklist for work order clerk

        Args:
            work_order: WorkOrder to generate checklist for

        Returns:
            List of checklist items
        """
        checklist = [
            "☐ Verify all materials are accounted for and properly charged",
            "☐ Confirm all labor hours are recorded and approved",
            "☐ Review overhead allocation and rates",
            "☐ Reconcile estimated vs actual costs",
            "☐ Obtain management approval for variances >10%",
            "☐ Verify RUS plant account assignment is correct",
            "☐ Ensure all required documentation is attached",
            "☐ Review work order description and location",
            "☐ Confirm project completion and asset placement",
            "☐ Update asset records if required",
        ]

        # Add conditional items
        if work_order.actual_cost >= Config.RUS_MAJOR_PLANT_ADDITIONS_THRESHOLD:
            checklist.append("☐ Complete RUS Form 595 documentation for major addition")

        if work_order.work_type in ['NEW_CONSTRUCTION', 'MAJOR_EXTENSION']:
            checklist.append("☐ Verify Construction Work Plan (CWP) compliance")

        if abs(work_order.variance_percent) > 10:
            checklist.append("☐ Document variance explanation for management review")

        return checklist

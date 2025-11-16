"""
Data models for Work Order Reconciliation System
"""
from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Optional
from decimal import Decimal


@dataclass
class Material:
    """Material line item for a work order"""
    line_no: int
    material_code: str
    material_desc: str
    quantity_estimated: float
    quantity_actual: float
    unit_cost_estimated: Decimal
    unit_cost_actual: Decimal
    total_estimated: Decimal
    total_actual: Decimal
    inventory_account: str
    transaction_date: Optional[datetime] = None

    @property
    def quantity_variance(self) -> float:
        """Calculate quantity variance"""
        return self.quantity_actual - self.quantity_estimated

    @property
    def cost_variance(self) -> Decimal:
        """Calculate cost variance"""
        return self.total_actual - self.total_estimated

    @property
    def variance_percent(self) -> float:
        """Calculate variance percentage"""
        if self.total_estimated == 0:
            return 0.0
        return float((self.cost_variance / self.total_estimated) * 100)


@dataclass
class Labor:
    """Labor charge for a work order"""
    line_no: int
    employee_id: str
    employee_name: str
    labor_date: datetime
    hours_worked: float
    hourly_rate: Decimal
    total_labor_cost: Decimal
    labor_type: str
    cost_center: str


@dataclass
class Overhead:
    """Overhead charge for a work order"""
    line_no: int
    overhead_type: str
    overhead_desc: str
    estimated_amount: Decimal
    actual_amount: Decimal
    allocation_method: str
    cost_center: str

    @property
    def variance(self) -> Decimal:
        """Calculate overhead variance"""
        return self.actual_amount - self.estimated_amount


@dataclass
class Equipment:
    """Equipment charge for a work order"""
    line_no: int
    equipment_id: str
    equipment_desc: str
    hours_used: float
    rate_per_hour: Decimal
    total_cost: Decimal
    equipment_type: str


@dataclass
class WorkOrder:
    """Work order with all associated charges"""
    work_order_no: str
    work_order_desc: str
    status: str
    open_date: datetime
    estimated_cost: Decimal
    actual_cost: Decimal
    project_type: str
    location: str
    work_type: str
    plant_account: str
    created_by: Optional[str] = None
    approved_by: Optional[str] = None
    approval_date: Optional[datetime] = None
    materials: List[Material] = field(default_factory=list)
    labor: List[Labor] = field(default_factory=list)
    overhead: List[Overhead] = field(default_factory=list)
    equipment: List[Equipment] = field(default_factory=list)

    @property
    def total_material_estimated(self) -> Decimal:
        """Calculate total estimated material cost"""
        return sum(m.total_estimated for m in self.materials)

    @property
    def total_material_actual(self) -> Decimal:
        """Calculate total actual material cost"""
        return sum(m.total_actual for m in self.materials)

    @property
    def total_labor_cost(self) -> Decimal:
        """Calculate total labor cost"""
        return sum(l.total_labor_cost for l in self.labor)

    @property
    def total_overhead_estimated(self) -> Decimal:
        """Calculate total estimated overhead"""
        return sum(o.estimated_amount for o in self.overhead)

    @property
    def total_overhead_actual(self) -> Decimal:
        """Calculate total actual overhead"""
        return sum(o.actual_amount for o in self.overhead)

    @property
    def total_equipment_cost(self) -> Decimal:
        """Calculate total equipment cost"""
        return sum(e.total_cost for e in self.equipment)

    @property
    def calculated_actual_cost(self) -> Decimal:
        """Calculate actual cost from line items"""
        return (
            self.total_material_actual +
            self.total_labor_cost +
            self.total_overhead_actual +
            self.total_equipment_cost
        )

    @property
    def cost_variance(self) -> Decimal:
        """Calculate total cost variance"""
        return self.actual_cost - self.estimated_cost

    @property
    def variance_percent(self) -> float:
        """Calculate variance percentage"""
        if self.estimated_cost == 0:
            return 0.0
        return float((self.cost_variance / self.estimated_cost) * 100)

    def is_ready_to_close(self) -> bool:
        """Check if work order is ready to close based on status"""
        return self.status in ['PENDING_CLOSEOUT', 'READY_TO_CLOSE']


@dataclass
class ReconciliationIssue:
    """Represents an issue found during reconciliation"""
    severity: str  # 'ERROR', 'WARNING', 'INFO'
    category: str  # 'MATERIAL', 'LABOR', 'OVERHEAD', 'COST_VARIANCE', 'RUS_COMPLIANCE'
    description: str
    recommendation: Optional[str] = None
    line_reference: Optional[str] = None


@dataclass
class ReconciliationReport:
    """Reconciliation report for a work order"""
    work_order: WorkOrder
    issues: List[ReconciliationIssue] = field(default_factory=list)
    reconciliation_date: datetime = field(default_factory=datetime.now)
    reconciled_by: Optional[str] = None
    is_approved: bool = False

    @property
    def has_errors(self) -> bool:
        """Check if report has any errors"""
        return any(issue.severity == 'ERROR' for issue in self.issues)

    @property
    def has_warnings(self) -> bool:
        """Check if report has any warnings"""
        return any(issue.severity == 'WARNING' for issue in self.issues)

    @property
    def can_close(self) -> bool:
        """Determine if work order can be closed"""
        return not self.has_errors and self.work_order.is_ready_to_close()

    def add_issue(self, severity: str, category: str, description: str,
                  recommendation: str = None, line_reference: str = None):
        """Add an issue to the report"""
        issue = ReconciliationIssue(
            severity=severity,
            category=category,
            description=description,
            recommendation=recommendation,
            line_reference=line_reference
        )
        self.issues.append(issue)

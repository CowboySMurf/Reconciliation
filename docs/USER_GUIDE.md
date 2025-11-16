# User Guide - Work Order Reconciliation System

A comprehensive guide for work order clerks using the Work Order Reconciliation System.

## Table of Contents
1. [Getting Started](#getting-started)
2. [Viewing Work Orders](#viewing-work-orders)
3. [Work Order Details](#work-order-details)
4. [Performing Reconciliation](#performing-reconciliation)
5. [Understanding Reconciliation Reports](#understanding-reconciliation-reports)
6. [Closeout Checklist](#closeout-checklist)
7. [Exporting Reports](#exporting-reports)
8. [RUS Compliance](#rus-compliance)
9. [Common Issues and Solutions](#common-issues-and-solutions)

## Getting Started

### Accessing the System

1. Open your web browser
2. Navigate to the system URL (provided by your IT department)
   - Example: `http://workorder.precorp.local`
3. The home page displays all open work orders pending reconciliation

### System Overview

The Work Order Reconciliation System helps you:
- Review construction work orders from NISC ABS
- Compare estimated costs vs. actual costs
- Identify variances that need attention
- Ensure RUS compliance before closing work orders
- Generate documentation for records

## Viewing Work Orders

### Home Page

The home page shows a table of all open work orders:

| Column | Description |
|--------|-------------|
| **Work Order #** | Unique work order identifier |
| **Description** | Brief description of the work |
| **Status** | Current status (Open, In Progress, Pending Closeout) |
| **Open Date** | Date the work order was created |
| **Estimated Cost** | Original estimated total cost |
| **Actual Cost** | Current actual total cost |
| **Variance** | Difference between actual and estimated (+ means over budget, - means under budget) |
| **Actions** | View or Reconcile buttons |

### Work Order Status Indicators

- **OPEN** (Blue): Work order is active and being worked on
- **IN_PROGRESS** (Orange): Work is currently being performed
- **PENDING_CLOSEOUT** (Purple): Work is complete, ready for reconciliation and closure

### Filtering and Navigation

- Work orders are sorted by work order number
- Pending closeout work orders are highlighted in yellow
- Click on any work order number to view details

## Work Order Details

Click the **"View"** button to see complete work order information.

### Header Information

- Work order number and description
- Status, dates, and location
- Work type and project type
- Assigned plant account
- Approval status and approver

### Cost Summary Section

Shows breakdown by category:
- **Materials**: Estimated vs. actual material costs
- **Labor**: Total labor charges
- **Overhead**: Estimated vs. actual overhead
- **Equipment**: Equipment rental/usage charges
- **Total**: Overall estimated vs. actual with variance percentage

**Color Coding:**
- 🟢 Green (negative variance): Under budget
- 🔴 Red (positive variance): Over budget

### Detail Sections

#### Materials Tab
Lists all materials used with:
- Material code and description
- Estimated vs. actual quantities
- Estimated vs. actual unit costs
- Total costs and variances

#### Labor Tab
Shows labor charges including:
- Employee name and date
- Hours worked
- Hourly rate
- Total labor cost
- Labor type

#### Overhead Tab
Displays overhead allocations:
- Overhead type and description
- Estimated vs. actual amounts
- Allocation method
- Cost center

## Performing Reconciliation

### Starting Reconciliation

1. From work order detail page, click **"Perform Reconciliation"**
2. Or from home page, click **"Reconcile"** button
3. The system automatically performs comprehensive checks
4. A reconciliation report is generated

### What Gets Checked

The system validates:

#### Material Checks
- ✓ Quantity variances between estimated and actual
- ✓ Cost variances exceeding tolerance (default 5%)
- ✓ Invalid or zero unit costs
- ✓ Missing inventory account assignments

#### Labor Checks
- ✓ Labor charges are recorded
- ✓ Hourly rates are valid
- ✓ Cost calculations are correct (hours × rate)
- ✓ Total hours are reasonable

#### Overhead Checks
- ✓ Overhead variance within tolerance
- ✓ Allocation methods are documented
- ✓ Calculations are accurate

#### Cost Variance Checks
- ✓ Total variance is within acceptable range
- ✓ Line items match work order total
- ✓ All costs are properly allocated

#### RUS Compliance Checks
- ✓ Plant account is assigned and valid
- ✓ Required approvals are obtained
- ✓ Major additions properly identified
- ✓ Documentation is complete
- ✓ Construction work plan requirements (if applicable)

## Understanding Reconciliation Reports

### Status Banner

At the top of the report, you'll see one of three statuses:

🟢 **Ready to Close** (Green)
- No errors found
- All checks passed
- Work order can be closed

🔴 **Errors Found** (Red)
- Critical issues must be resolved
- Cannot close until errors are fixed
- Number of errors displayed

🟡 **Review Required** (Yellow)
- Warnings need review
- May proceed with caution
- Management approval may be needed

### Cost Summary Cards

Three cards showing:
1. **Estimated Cost**: Original estimate
2. **Actual Cost**: Final actual cost
3. **Variance**: Difference and percentage

### Issues Section

Issues are categorized by severity:

#### 🔴 Errors (Must Fix)
Critical problems that prevent closing:
- Invalid costs or calculations
- Missing required approvals
- Missing plant account
- Cost variance > 10%
- Calculation mismatches

#### 🟡 Warnings (Review)
Items needing attention but not blocking:
- Variances between 5-10%
- Missing optional documentation
- Quantity differences
- Unusual patterns

#### 🔵 Information (Awareness)
Informational notices:
- Major addition notification
- Construction work plan requirements
- Special RUS reporting needs

### Issue Details

Each issue shows:
- **Category**: Type of issue (Material, Labor, Overhead, etc.)
- **Description**: What the problem is
- **Recommendation**: How to resolve it
- **Line Reference**: Specific line item if applicable

## Closeout Checklist

The report includes a comprehensive checklist to complete before closing:

### Standard Checklist Items
- ☐ Verify all materials are accounted for and properly charged
- ☐ Confirm all labor hours are recorded and approved
- ☐ Review overhead allocation and rates
- ☐ Reconcile estimated vs actual costs
- ☐ Obtain management approval for variances >10%
- ☐ Verify RUS plant account assignment is correct
- ☐ Ensure all required documentation is attached
- ☐ Review work order description and location
- ☐ Confirm project completion and asset placement
- ☐ Update asset records if required

### Conditional Items
Based on the specific work order, you may also see:
- ☐ Complete RUS Form 595 documentation (for work orders ≥ $100,000)
- ☐ Verify Construction Work Plan compliance
- ☐ Document variance explanation for management review

### Using the Checklist

1. Review each item carefully
2. Check the box as you complete each task
3. Ensure all items are checked before closing
4. Print or export the report for your records

## Exporting Reports

### Excel Export

Click **"Export to Excel"** to download a reconciliation report containing:

**Summary Sheet:**
- Work order number and description
- Estimated vs. actual costs
- Variance amount and percentage
- Current status

**Issues Sheet:**
- All errors, warnings, and informational items
- Severity, category, description
- Recommendations for each issue

### Using Exported Reports

- Attach to work order documentation
- Share with management for approval
- Keep for RUS compliance records
- Include in audit files

## RUS Compliance

### RUS Standards

This system ensures compliance with:
- **RUS Bulletin 1767B-1**: Uniform System of Accounts
- **7 CFR Part 1767**: Accounting Requirements
- **RUS Bulletin 1724D-101B**: Construction Work Plans

### Plant Account Assignment

RUS requires proper plant account classification:
- Accounts are 3-digit numbers
- Must match RUS Chart of Accounts
- Examples: 364 (Poles), 365 (Overhead Conductors), etc.

### Major Plant Additions

Work orders ≥ $100,000 are considered major additions and may require:
- RUS Form 595 documentation
- Additional RUS reporting
- Special approval processes

### Variance Approval

Per RUS guidelines:
- Variances ≤ 5%: Acceptable
- Variances 5-10%: Review recommended
- Variances > 10%: Management approval required

## Common Issues and Solutions

### Issue: Material Variance Too High

**Problem**: Material costs exceed estimate by more than 5%

**Solutions**:
1. Verify quantities are correct
2. Check if material prices increased
3. Ensure correct material codes used
4. Update estimate if changes were authorized
5. Document reason for variance

### Issue: Missing Plant Account

**Problem**: Work order doesn't have a plant account assigned

**Solutions**:
1. Review the type of work performed
2. Consult RUS Chart of Accounts (Bulletin 1767B-1)
3. Assign appropriate account in NISC ABS
4. Common accounts:
   - 364: Poles, Towers, Fixtures
   - 365: Overhead Conductors
   - 367: Underground Conductors
   - 368: Line Transformers

### Issue: No Approval Recorded

**Problem**: Missing required approval

**Solutions**:
1. Obtain supervisor/manager approval
2. Update approval information in NISC ABS
3. Ensure approval is documented
4. Re-run reconciliation

### Issue: Labor Cost Calculation Error

**Problem**: Hours × Rate doesn't match total

**Solutions**:
1. Verify hours worked are correct
2. Check hourly rate is current
3. Look for rounding differences
4. Correct in NISC ABS
5. Re-run reconciliation

### Issue: Overhead Variance

**Problem**: Overhead costs differ from estimate

**Solutions**:
1. Review overhead allocation method
2. Verify overhead rates are current
3. Check if allocation method changed
4. Document reason for variance
5. Ensure allocation method is specified

## Best Practices

### Before Closing a Work Order

1. ✓ Review all line items for accuracy
2. ✓ Verify all materials, labor, overhead are recorded
3. ✓ Run reconciliation and address all errors
4. ✓ Get management approval for significant variances
5. ✓ Complete the closeout checklist
6. ✓ Export and save the reconciliation report
7. ✓ Update asset records if needed
8. ✓ Ensure RUS compliance requirements are met

### Documentation

- Keep reconciliation reports with work order files
- Document reasons for variances
- Maintain approval records
- File reports for RUS audits

### When to Escalate

Contact your supervisor if:
- Errors cannot be resolved
- Variances exceed 10%
- Missing critical information
- RUS compliance questions
- System errors or data issues

## Getting Help

### Technical Issues
- Contact IT department for system problems
- Report bugs or errors
- Request access or permission changes

### Work Order Questions
- Consult supervisor for approval requirements
- Contact accounting for cost questions
- Reach out to engineering for technical details

### RUS Compliance
- Review RUS Bulletin 1767B-1
- Consult with accounting department
- Contact RUS if needed for guidance

## Quick Reference

### Variance Thresholds
- 0-5%: Acceptable
- 5-10%: Review/Warning
- >10%: Error - Requires approval

### Major Addition Threshold
- $100,000+: Special RUS reporting required

### Required Before Closing
- ✓ All errors resolved
- ✓ Approvals obtained
- ✓ Plant account assigned
- ✓ Documentation complete
- ✓ Checklist items completed

---

**Remember**: The goal is to ensure accurate work order records that comply with RUS requirements before closing. Take your time, be thorough, and ask questions when unsure!

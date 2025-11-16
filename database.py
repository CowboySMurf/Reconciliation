"""
Database connection and query module for NISC ABS Oracle database
"""
import cx_Oracle
from config import Config
from typing import List, Dict, Any, Optional
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class NISCABSConnection:
    """Manages connections to NISC ABS Oracle database"""

    def __init__(self):
        self.connection = None
        self.cursor = None

    def connect(self):
        """Establish connection to Oracle database"""
        try:
            self.connection = cx_Oracle.connect(
                user=Config.ORACLE_USER,
                password=Config.ORACLE_PASSWORD,
                dsn=Config.ORACLE_DSN,
                encoding="UTF-8"
            )
            self.cursor = self.connection.cursor()
            logger.info("Successfully connected to NISC ABS Oracle database")
            return True
        except cx_Oracle.Error as error:
            logger.error(f"Error connecting to Oracle database: {error}")
            return False

    def disconnect(self):
        """Close database connection"""
        if self.cursor:
            self.cursor.close()
        if self.connection:
            self.connection.close()
        logger.info("Disconnected from NISC ABS Oracle database")

    def execute_query(self, query: str, params: Dict = None) -> List[Dict[str, Any]]:
        """
        Execute a SELECT query and return results as list of dictionaries

        Args:
            query: SQL query string
            params: Dictionary of query parameters

        Returns:
            List of dictionaries containing query results
        """
        try:
            if params:
                self.cursor.execute(query, params)
            else:
                self.cursor.execute(query)

            columns = [col[0] for col in self.cursor.description]
            results = []

            for row in self.cursor:
                results.append(dict(zip(columns, row)))

            return results
        except cx_Oracle.Error as error:
            logger.error(f"Error executing query: {error}")
            raise

    def __enter__(self):
        """Context manager entry"""
        self.connect()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        self.disconnect()


class WorkOrderRepository:
    """Repository for work order data access"""

    def __init__(self, db_connection: NISCABSConnection):
        self.db = db_connection

    def get_open_work_orders(self) -> List[Dict[str, Any]]:
        """
        Retrieve all open work orders from NISC ABS

        Returns:
            List of open work orders with basic information
        """
        # Note: Adjust table and column names based on actual NISC ABS schema
        query = """
            SELECT
                wo.WORK_ORDER_NO,
                wo.WORK_ORDER_DESC,
                wo.STATUS,
                wo.OPEN_DATE,
                wo.ESTIMATED_COST,
                wo.ACTUAL_COST,
                wo.PROJECT_TYPE,
                wo.LOCATION,
                wo.WORK_TYPE
            FROM WORK_ORDERS wo
            WHERE wo.STATUS IN ('OPEN', 'IN_PROGRESS', 'PENDING_CLOSEOUT')
            ORDER BY wo.WORK_ORDER_NO
        """
        return self.db.execute_query(query)

    def get_work_order_details(self, work_order_no: str) -> Optional[Dict[str, Any]]:
        """
        Get detailed information for a specific work order

        Args:
            work_order_no: Work order number

        Returns:
            Dictionary containing work order details or None
        """
        query = """
            SELECT
                wo.WORK_ORDER_NO,
                wo.WORK_ORDER_DESC,
                wo.STATUS,
                wo.OPEN_DATE,
                wo.ESTIMATED_COST,
                wo.ACTUAL_COST,
                wo.PROJECT_TYPE,
                wo.LOCATION,
                wo.WORK_TYPE,
                wo.PLANT_ACCOUNT,
                wo.CREATED_BY,
                wo.APPROVED_BY,
                wo.APPROVAL_DATE
            FROM WORK_ORDERS wo
            WHERE wo.WORK_ORDER_NO = :work_order_no
        """
        results = self.db.execute_query(query, {'work_order_no': work_order_no})
        return results[0] if results else None

    def get_work_order_materials(self, work_order_no: str) -> List[Dict[str, Any]]:
        """
        Get material charges for a work order

        Args:
            work_order_no: Work order number

        Returns:
            List of material line items
        """
        query = """
            SELECT
                wom.LINE_NO,
                wom.MATERIAL_CODE,
                wom.MATERIAL_DESC,
                wom.QUANTITY_ESTIMATED,
                wom.QUANTITY_ACTUAL,
                wom.UNIT_COST_ESTIMATED,
                wom.UNIT_COST_ACTUAL,
                wom.TOTAL_ESTIMATED,
                wom.TOTAL_ACTUAL,
                wom.INVENTORY_ACCOUNT,
                wom.TRANSACTION_DATE
            FROM WORK_ORDER_MATERIALS wom
            WHERE wom.WORK_ORDER_NO = :work_order_no
            ORDER BY wom.LINE_NO
        """
        return self.db.execute_query(query, {'work_order_no': work_order_no})

    def get_work_order_labor(self, work_order_no: str) -> List[Dict[str, Any]]:
        """
        Get labor charges for a work order

        Args:
            work_order_no: Work order number

        Returns:
            List of labor charges
        """
        query = """
            SELECT
                wol.LINE_NO,
                wol.EMPLOYEE_ID,
                wol.EMPLOYEE_NAME,
                wol.LABOR_DATE,
                wol.HOURS_WORKED,
                wol.HOURLY_RATE,
                wol.TOTAL_LABOR_COST,
                wol.LABOR_TYPE,
                wol.COST_CENTER
            FROM WORK_ORDER_LABOR wol
            WHERE wol.WORK_ORDER_NO = :work_order_no
            ORDER BY wol.LABOR_DATE, wol.LINE_NO
        """
        return self.db.execute_query(query, {'work_order_no': work_order_no})

    def get_work_order_overhead(self, work_order_no: str) -> List[Dict[str, Any]]:
        """
        Get overhead charges for a work order

        Args:
            work_order_no: Work order number

        Returns:
            List of overhead charges
        """
        query = """
            SELECT
                woo.LINE_NO,
                woo.OVERHEAD_TYPE,
                woo.OVERHEAD_DESC,
                woo.ESTIMATED_AMOUNT,
                woo.ACTUAL_AMOUNT,
                woo.ALLOCATION_METHOD,
                woo.COST_CENTER
            FROM WORK_ORDER_OVERHEAD woo
            WHERE woo.WORK_ORDER_NO = :work_order_no
            ORDER BY woo.LINE_NO
        """
        return self.db.execute_query(query, {'work_order_no': work_order_no})

    def get_work_order_equipment(self, work_order_no: str) -> List[Dict[str, Any]]:
        """
        Get equipment charges for a work order

        Args:
            work_order_no: Work order number

        Returns:
            List of equipment charges
        """
        query = """
            SELECT
                woe.LINE_NO,
                woe.EQUIPMENT_ID,
                woe.EQUIPMENT_DESC,
                woe.HOURS_USED,
                woe.RATE_PER_HOUR,
                woe.TOTAL_COST,
                woe.EQUIPMENT_TYPE
            FROM WORK_ORDER_EQUIPMENT woe
            WHERE woe.WORK_ORDER_NO = :work_order_no
            ORDER BY woe.LINE_NO
        """
        return self.db.execute_query(query, {'work_order_no': work_order_no})

    def get_plant_accounts(self) -> List[Dict[str, Any]]:
        """
        Get list of valid RUS plant accounts

        Returns:
            List of plant accounts
        """
        query = """
            SELECT
                ACCOUNT_NUMBER,
                ACCOUNT_NAME,
                ACCOUNT_TYPE,
                ACCOUNT_CATEGORY
            FROM PLANT_ACCOUNTS
            WHERE ACTIVE = 'Y'
            ORDER BY ACCOUNT_NUMBER
        """
        return self.db.execute_query(query)

from mcp.server.fastmcp import FastMCP
from db_connection import get_connection

mcp = FastMCP("MySQL Database Server")


@mcp.tool()
def list_tables() -> list:
    """List all tables in the MySQL database."""
    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("SHOW TABLES")
        return [table[0] for table in cursor.fetchall()]
    finally:
        cursor.close()
        connection.close()


@mcp.tool()
def describe_table(table_name: str) -> list:
    """Show column names, data types and primary keys."""
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute("""
            SELECT COLUMN_NAME, DATA_TYPE, IS_NULLABLE,
                   COLUMN_KEY, COLUMN_DEFAULT
            FROM INFORMATION_SCHEMA.COLUMNS
            WHERE TABLE_SCHEMA = DATABASE()
            AND TABLE_NAME = %s
            ORDER BY ORDINAL_POSITION
        """, (table_name,))

        columns = cursor.fetchall()

        if not columns:
            return [{"error": "Table not found: " + table_name}]

        return columns
    finally:
        cursor.close()
        connection.close()


@mcp.tool()
def read_data(
    table_name: str,
    limit: int = 50,
    department: str = ""
) -> list:
    """Read records from a database table."""
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute("""
            SELECT TABLE_NAME
            FROM INFORMATION_SCHEMA.TABLES
            WHERE TABLE_SCHEMA = DATABASE()
            AND TABLE_NAME = %s
        """, (table_name,))

        if not cursor.fetchone():
            return [{"error": "Table not found: " + table_name}]

        cursor.execute("""
            SELECT COLUMN_NAME
            FROM INFORMATION_SCHEMA.COLUMNS
            WHERE TABLE_SCHEMA = DATABASE()
            AND TABLE_NAME = %s
        """, (table_name,))

        columns = [row["COLUMN_NAME"] for row in cursor.fetchall()]

        if department and "department" not in columns:
            return [{"error": "This table has no department column."}]

        safe_table = "`" + table_name.replace("`", "``") + "`"
        limit = max(1, min(limit, 100))

        if department:
            cursor.execute(
                f"SELECT * FROM {safe_table} WHERE `department` = %s LIMIT %s",
                (department, limit)
            )
        else:
            cursor.execute(
                f"SELECT * FROM {safe_table} LIMIT %s",
                (limit,)
            )

        return cursor.fetchall()

    finally:
        cursor.close()
        connection.close()


@mcp.tool()
def get_student_analytics() -> dict:
    """Get total, department-wise and year-wise student statistics."""

    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute("SELECT COUNT(*) AS total_students FROM students")
        total = cursor.fetchone()

        cursor.execute("""
            SELECT department, COUNT(*) AS student_count
            FROM students
            GROUP BY department
            ORDER BY department
        """)
        department_stats = cursor.fetchall()

        cursor.execute("""
            SELECT year, COUNT(*) AS student_count
            FROM students
            GROUP BY year
            ORDER BY year
        """)
        year_stats = cursor.fetchall()

        return {
            "total_students": total["total_students"],
            "department_statistics": department_stats,
            "year_statistics": year_stats
        }

    finally:
        cursor.close()
        connection.close()


if __name__ == "__main__":
    mcp.run()

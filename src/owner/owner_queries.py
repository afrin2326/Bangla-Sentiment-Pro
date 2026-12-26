
from src.owner.database import get_db_connection


def get_all_products():
    conn = get_db_connection()
    if not conn:
        return []

    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT
            p.product_name,
            p.category,
            p.price,
            i.stock_quantity,
            i.min_stock_level
        FROM products p
        LEFT JOIN inventory i
        ON p.product_id = i.product_id
        ORDER BY p.product_name
    """)

    results = cursor.fetchall()
    cursor.close()
    conn.close()

    return results


def get_low_stock_products():
    conn = get_db_connection()
    if not conn:
        return []

    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT
            p.product_name,
            i.stock_quantity,
            i.min_stock_level
        FROM products p
        JOIN inventory i
        ON p.product_id = i.product_id
        WHERE i.stock_quantity <= i.min_stock_level
    """)

    results = cursor.fetchall()
    cursor.close()
    conn.close()

    return results


def get_total_sales():
    conn = get_db_connection()
    if not conn:
        return 0

    cursor = conn.cursor()

    cursor.execute("""
        SELECT COALESCE(SUM(total_amount), 0)
        FROM sales
    """)

    result = cursor.fetchone()[0]
    cursor.close()
    conn.close()

    return float(result)


def get_total_products():
    conn = get_db_connection()
    if not conn:
        return 0

    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM products")

    result = cursor.fetchone()[0]
    cursor.close()
    conn.close()

    return result


# Customer Review Analytics
def get_review_analytics():
    conn = get_db_connection()

    if not conn:
        return {
            "total": 0,
            "positive": 0,
            "negative": 0,
            "neutral": 0
        }

    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT
            COUNT(*) AS total,

            SUM(CASE
                WHEN TRIM(sentiment) IN ('Positive', 'Very Positive')
                THEN 1 ELSE 0
            END) AS positive,

            SUM(CASE
                WHEN TRIM(sentiment) IN ('Negative', 'Very Negative')
                THEN 1 ELSE 0
            END) AS negative,

            SUM(CASE
                WHEN TRIM(sentiment) = 'Neutral'
                THEN 1 ELSE 0
            END) AS neutral

        FROM predictions
    """)

    result = cursor.fetchone()

    cursor.close()
    conn.close()

    return {
        "total": result["total"] or 0,
        "positive": result["positive"] or 0,
        "negative": result["negative"] or 0,
        "neutral": result["neutral"] or 0
    }

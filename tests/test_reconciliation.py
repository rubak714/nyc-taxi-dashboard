import duckdb

from taxi.queries import reconcile_months


def test_reconciliation_keeps_missing_months_and_excludes_rejections():
    with duckdb.connect() as con:
        con.execute("""
            CREATE TABLE cleaning AS SELECT * FROM (VALUES
                ('Jan', 'Kept', 7), ('Jan', 'Invalid', 2), ('Feb', 'Kept', 4)
            ) t(month, outcome, trips)
        """)
        con.execute("""
            CREATE TABLE trips AS SELECT * FROM (VALUES
                ('Jan', 2), ('Jan', 5), ('Mar', 3), ('Apr', 99)
            ) t(month, trips)
        """)
        rows = reconcile_months(con, ("Jan", "Feb", "Mar"))
        assert dict(zip(rows.month, rows.difference, strict=True)) == {
            "Jan": 0,
            "Feb": 4,
            "Mar": -3,
        }

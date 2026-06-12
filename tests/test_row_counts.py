import pytest
from datetime import datetime, timedelta
from tests.utils.db_connections import MySQLConnection, BigQueryConnection
from tests.utils.validators import DataValidator
from tests.utils.tables_config import table_names, table_id_columns, table_date_columns


@pytest.mark.row_count
class TestRowCounts:

    @pytest.mark.parametrize("table_name", table_names)
    def test_row_count_matches(self, table_name, table_date_columns):
        # Only check data up to yesterday (exclude today)
        yesterday = (datetime.now() - timedelta(days=1)).date().isoformat()
        date_column = table_date_columns.get(table_name)

        with MySQLConnection() as mysql:
            mysql_count = mysql.get_row_count(table_name, date_column, yesterday)
            mysql_query = mysql.last_query
            print(mysql.cursor._executed)

        with BigQueryConnection() as bq:
            bq_count = bq.get_row_count(table_name, date_column, yesterday)
            bq_query = bq.last_query

        result = DataValidator.compare_row_counts(mysql_count, bq_count)

        if not result['is_valid']:
            error_msg = (
                f"\nRow count mismatch for {table_name} (data up to {yesterday}):\n"
                f"  MySQL: {result['mysql_count']}\n"
                f"  BigQuery: {result['bq_count']}\n"
                f"  Difference: {result['difference']} ({result['difference_percent']:.2f}%)\n\n"
                f"MySQL query:\n  {mysql_query}\n\n"
                f"BigQuery query:\n  {bq_query}\n"
            )
            assert False, error_msg

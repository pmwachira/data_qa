import pytest
from datetime import datetime, timedelta
from tests.utils.db_connections import MySQLConnection, BigQueryConnection
from tests.utils.validators import DataValidator
from tests.utils.tables_config import table_names, table_id_columns, table_date_columns


@pytest.mark.aggregate
class TestAggregates:

    @pytest.mark.parametrize("table_name", table_names)
    def test_last_30_days_aggregates(self, table_name, table_date_columns):
        if table_name not in table_date_columns:
            pytest.skip(f"No date column defined for {table_name}")

        date_column = table_date_columns[table_name]
        # Use yesterday as end date to exclude today's data
        end_date = (datetime.now() - timedelta(days=1)).date()
        start_date = end_date - timedelta(days=30)

        with MySQLConnection() as mysql:
            mysql_agg = mysql.get_aggregates(
                table_name,
                date_column,
                start_date.isoformat(),
                end_date.isoformat()
            )
            mysql_query = mysql.last_query

        with BigQueryConnection() as bq:
            bq_agg = bq.get_aggregates(
                table_name,
                date_column,
                start_date.isoformat(),
                end_date.isoformat()
            )
            bq_query = bq.last_query

        if mysql_agg.get('row_count', 0) == 0:
            pytest.skip(f"No data in last 30 days for {table_name}")

        result = DataValidator.compare_aggregates(mysql_agg, bq_agg)

        if not result['is_valid']:
            error_msg = (
                f"\nAggregate mismatch for {table_name} (last 30 days):\n"
                f"  MySQL count: {result['mysql_aggregates']['row_count']}\n"
                f"  BigQuery count: {result['bq_aggregates']['row_count']}\n"
                f"  Difference: {result['difference']} ({result['difference_percent']:.2f}%)\n\n"
                f"MySQL query:\n  {mysql_query}\n\n"
                f"BigQuery query:\n  {bq_query}\n"
            )
            assert False, error_msg

    @pytest.mark.parametrize("table_name",table_names)
    def test_last_7_days_aggregates(self, table_name, table_date_columns):
        if table_name not in table_date_columns:
            pytest.skip(f"No date column defined for {table_name}")

        date_column = table_date_columns[table_name]
        # Use yesterday as end date to exclude today's data
        end_date = (datetime.now() - timedelta(days=1)).date()
        start_date = end_date - timedelta(days=7)

        with MySQLConnection() as mysql:
            mysql_agg = mysql.get_aggregates(
                table_name,
                date_column,
                start_date.isoformat(),
                end_date.isoformat()
            )
            mysql_query = mysql.last_query

        with BigQueryConnection() as bq:
            bq_agg = bq.get_aggregates(
                table_name,
                date_column,
                start_date.isoformat(),
                end_date.isoformat()
            )
            bq_query = bq.last_query

        if mysql_agg.get('row_count', 0) == 0:
            pytest.skip(f"No data in last 7 days for {table_name}")

        result = DataValidator.compare_aggregates(mysql_agg, bq_agg)

        if not result['is_valid']:
            error_msg = (
                f"\nAggregate mismatch for {table_name} (last 7 days):\n"
                f"  MySQL count: {result['mysql_aggregates']['row_count']}\n"
                f"  BigQuery count: {result['bq_aggregates']['row_count']}\n"
                f"  Difference: {result['difference']} ({result['difference_percent']:.2f}%)\n\n"
                f"MySQL query:\n  {mysql_query}\n\n"
                f"BigQuery query:\n  {bq_query}\n"
            )
            assert False, error_msg

    @pytest.mark.parametrize("table_name",table_date_columns)
    def test_yesterday_aggregates(self, table_name, table_date_columns):
        if table_name not in table_date_columns:
            pytest.skip(f"No date column defined for {table_name}")

        date_column = table_date_columns[table_name]
        # Test data from 2 days ago (to exclude today's data)
        yesterday = (datetime.now() - timedelta(days=2)).date()

        with MySQLConnection() as mysql:
            mysql_agg = mysql.get_aggregates(
                table_name,
                date_column,
                yesterday.isoformat(),
                yesterday.isoformat()
            )
            mysql_query = mysql.last_query

        with BigQueryConnection() as bq:
            bq_agg = bq.get_aggregates(
                table_name,
                date_column,
                yesterday.isoformat(),
                yesterday.isoformat()
            )
            bq_query = bq.last_query

        if mysql_agg.get('row_count', 0) == 0:
            pytest.skip(f"No data for yesterday in {table_name}")

        result = DataValidator.compare_aggregates(mysql_agg, bq_agg)

        if not result['is_valid']:
            error_msg = (
                f"\nAggregate mismatch for {table_name} (yesterday):\n"
                f"  MySQL count: {result['mysql_aggregates']['row_count']}\n"
                f"  BigQuery count: {result['bq_aggregates']['row_count']}\n"
                f"  Difference: {result['difference']} ({result['difference_percent']:.2f}%)\n\n"
                f"MySQL query:\n  {mysql_query}\n\n"
                f"BigQuery query:\n  {bq_query}\n"
            )
            assert False, error_msg

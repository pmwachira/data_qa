import pytest
from datetime import datetime, timedelta
from tests.utils.db_connections import MySQLConnection, BigQueryConnection, camel_to_snake
from tests.utils.validators import DataValidator
from tests.utils.tables_config import table_names, table_id_columns, table_date_columns


@pytest.mark.sample
class TestSampleData:

    @pytest.mark.parametrize("table_name,primary_key", table_id_columns)

    def test_sample_data_matches(self, table_name, primary_key, config, table_date_columns):
        sample_size = config['sample_size']
        # Only check data up to yesterday (exclude today)
        yesterday = (datetime.now() - timedelta(days=1)).date().isoformat()
        min_date = ((datetime.now() - timedelta(days=1)) - timedelta(days=365)).date().isoformat()
        date_column = table_date_columns.get(table_name)

        with MySQLConnection() as mysql:
            mysql_data = mysql.get_sample_data(table_name, sample_size, date_column, yesterday, min_date)
            mysql_query = mysql.last_query

        if not mysql_data:
            pytest.skip(f"No data in {table_name}")

        primary_keys = [str(row[primary_key]) for row in mysql_data if primary_key in row]
        if not primary_keys:
            pytest.skip(f"No primary key data in {table_name}")

        with BigQueryConnection() as bq:
            # Convert MySQL column name to BigQuery snake_case
            bq_date_column = camel_to_snake(date_column) if date_column else None
            primary_key = camel_to_snake(primary_key)
            # todo convert dates to utc?
            # DATE({bq_date_column}, 'UTC')
            date_filter = f"WHERE {bq_date_column} > '{min_date}' AND {bq_date_column} <= '{yesterday}'" if bq_date_column else ""
            keys_cte = "WITH keys AS (\n" + \
                       "  SELECT '" + "' AS pk UNION ALL\n  SELECT '".join(primary_keys) + "' AS pk\n)"

            query = f"""
                {keys_cte}
                SELECT *
                FROM `{bq.project_id}.{bq.dataset_id}.{table_name}` t
                JOIN keys k
                ON CAST(t.{primary_key} AS STRING) = k.pk
                {date_filter}
            """
            bq_data = bq.execute_query(query)
            bq_query = bq.last_query

        result = DataValidator.compare_sample_data(mysql_data, bq_data, primary_key)

        if not result['is_valid']:
            error_msg = (
                f"\nSample data mismatch for {table_name} (data up to {yesterday}):\n"
                f"  Compared: {result['total_compared']}\n"
                f"  Mismatches: {result['total_mismatches']}\n"
                f"  Match rate: {result['match_rate']:.2f}%\n"
                f"  First mismatches: {result['mismatches']}\n\n"
                f"MySQL query:\n  {mysql_query}\n\n"
                f"BigQuery query:\n  {bq_query}\n"
            )
            assert False, error_msg

# todo delete
    @pytest.mark.parametrize("table_name,primary_key", table_id_columns)
    def test_null_values_consistency(self, table_name, primary_key, config, table_date_columns):
        sample_size = min(config['sample_size'], 50)
        # Only check data up to yesterday (exclude today)
        yesterday = (datetime.now() - timedelta(days=1)).date().isoformat()
        date_column = table_date_columns.get(table_name)

        with MySQLConnection() as mysql:
            mysql_data = mysql.get_sample_data(table_name, sample_size, date_column, yesterday)
            mysql_query = mysql.last_query

        if not mysql_data:
            pytest.skip(f"No data in {table_name}")

        primary_keys = [str(row[primary_key]) for row in mysql_data if primary_key in row]
        if not primary_keys:
            pytest.skip(f"No primary key data in {table_name}")

        with BigQueryConnection() as bq:
            # Convert MySQL column name to BigQuery snake_case
            bq_date_column = camel_to_snake(date_column) if date_column else None
            primary_key_ = camel_to_snake(primary_key)
            date_filter = f"AND {bq_date_column} <= '{yesterday}'" if bq_date_column else ""
            query = f"""
                SELECT *
                FROM `{bq.project_id}.{bq.dataset_id}.{table_name}`
                WHERE CAST({primary_key_} AS STRING) IN ({','.join(f"'{pk}'" for pk in primary_keys)})
                {date_filter}
            """
            bq_data = bq.execute_query(query)
            bq_query = bq.last_query

        mysql_by_key = {str(row[primary_key]): row for row in mysql_data}
        bq_by_key = {str(row[primary_key_]): row for row in bq_data}

        null_mismatches = []
        for key in set(mysql_by_key.keys()) & set(bq_by_key.keys()):
            mysql_row = mysql_by_key[key]
            bq_row = bq_by_key[key]

            for col_name in mysql_row.keys():
                if col_name not in bq_row:
                    continue

                mysql_is_null = mysql_row[col_name] is None
                bq_is_null = bq_row[col_name] is None

                if mysql_is_null != bq_is_null:
                    null_mismatches.append({
                        'key': key,
                        'column': col_name,
                        'mysql_is_null': mysql_is_null,
                        'bq_is_null': bq_is_null
                    })

        if len(null_mismatches) > 0:
            error_msg = (
                f"\nNULL value inconsistencies in {table_name} (data up to {yesterday}):\n"
                f"  Mismatches: {null_mismatches[:5]}\n\n"
                f"MySQL query:\n  {mysql_query}\n\n"
                f"BigQuery query:\n  {bq_query}\n"
            )
            assert False, error_msg

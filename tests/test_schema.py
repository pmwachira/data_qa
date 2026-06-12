import pytest
from tests.utils.db_connections import MySQLConnection, BigQueryConnection
from tests.utils.validators import DataValidator
from tests.utils.tables_config import table_names, table_id_columns, table_date_columns

@pytest.mark.schema
class TestSchema:

    @pytest.mark.parametrize("table_name", table_names)
    def test_schema_matches(self, table_name):
        with MySQLConnection() as mysql:
            mysql_schema = mysql.get_schema(table_name)

        with BigQueryConnection() as bq:
            bq_schema = bq.get_schema(table_name)

        result = DataValidator.compare_schemas(mysql_schema, bq_schema)

        # Always show full details when validation fails
        if not result['is_valid']:
            error_details = [
                f"Missing columns in BigQuery: {result.get('missing_in_bq', [])}",
                f"Unexpected extra columns in BigQuery: {result.get('extra_in_bq', [])}",
                f"Pipeline columns (expected): {result.get('pipeline_columns', [])}",
                f"Type mismatches: {result.get('type_mismatches', [])}",
            ]
            error_message = f"Schema mismatch for {table_name}:\n" + "\n".join(error_details)
        else:
            error_message = ""

        assert result['is_valid'], error_message

    @pytest.mark.parametrize("table_name", table_names)
    def test_column_count_matches(self, table_name):
        with MySQLConnection() as mysql:
            mysql_schema = mysql.get_schema(table_name)

        with BigQueryConnection() as bq:
            bq_schema = bq.get_schema(table_name)

        # BigQuery should have exactly 2 more columns (_dlt_load_id and _dlt_id)
        expected_bq_count = len(mysql_schema) + 2

        assert len(bq_schema) == expected_bq_count, (
            f"Column count mismatch for {table_name}: "
            f"MySQL={len(mysql_schema)}, BigQuery={len(bq_schema)}, "
            f"Expected BigQuery={expected_bq_count} (MySQL + 2 pipeline columns)"
        )

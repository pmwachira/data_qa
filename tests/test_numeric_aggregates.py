import pytest
from datetime import datetime, timedelta, timezone
from tests.utils.db_connections import MySQLConnection, BigQueryConnection, camel_to_snake
from tests.utils.tables_config import table_names, table_id_columns, table_date_columns

@pytest.mark.aggregate
class TestNumericAggregates:

    def test_daily_purchase_report_aggregates(self, table_date_columns):
        """Test numeric aggregations for daily_purchase_report grouped by date."""
        table_name = 'daily_purchase_report'
        date_column = table_date_columns[table_name]

        # Test last 7 days
        end_date = (datetime.now() - timedelta(days=1)).date()
        start_date = end_date - timedelta(days=7)

        # MySQL query
        with MySQLConnection() as mysql:
            mysql_query = f"""
                SELECT
                    `{date_column}` as date_col,
                    COUNT(*) as record_count,
                    SUM(`totalTransactionCount`) as sum_transaction_count,
                    SUM(`totalAmount`) as sum_total_amount,
                    SUM(`totalBaseAmount`) as sum_base_amount,
                    AVG(`totalAmount`) as avg_total_amount
                FROM `{table_name}`
                WHERE `{date_column}` BETWEEN %s AND %s
                GROUP BY `{date_column}`
                ORDER BY `{date_column}`
            """
            mysql_results = mysql.execute_query(mysql_query, (start_date.isoformat(), end_date.isoformat()))
            mysql_query_str = mysql.last_query
            mysql_query_str = mysql.cursor._executed

        # BigQuery query
        with BigQueryConnection() as bq:
            bq_date_column = camel_to_snake(date_column)
            bq_query = f"""
                SELECT
                    DATETIME({bq_date_column},'UTC') as date_col,
                    COUNT(*) as record_count,
                    SUM(total_transaction_count) as sum_transaction_count,
                    SUM(total_amount) as sum_total_amount,
                    SUM(total_base_amount) as sum_base_amount,
                    AVG(total_amount) as avg_total_amount
                FROM `{bq.project_id}.{bq.dataset_id}.{table_name}`
                WHERE DATETIME({bq_date_column},'UTC') BETWEEN '{start_date.isoformat()}' AND '{end_date.isoformat()}'
                GROUP BY {bq_date_column}
                ORDER BY {bq_date_column}
            """
            bq_results = bq.execute_query(bq_query)
            bq_query_str = bq.last_query

        # Compare results
        self._compare_aggregates(
            table_name, mysql_results, bq_results,
            mysql_query_str, bq_query_str, date_column
        )

    def test_acquirer_account_fee_rules_aggregates(self, table_date_columns):
        """Test numeric aggregations for acquirer_account_fee_rules grouped by date."""
        table_name = 'acquirer_account_fee_rules'
        date_column = table_date_columns[table_name]

        # Test last 30 days
        end_date = (datetime.now() - timedelta(days=1)).date()
        start_date = end_date - timedelta(days=30)

        # MySQL query
        with MySQLConnection() as mysql:
            mysql_query = f"""
                SELECT
                    `{date_column}` as date_col,
                    COUNT(*) as record_count,
                    SUM(`rollingReservePercent`) as sum_rolling_reserve_pct,
                    AVG(`processingFeePercentEU`) as avg_processing_fee_eu,
                    AVG(`processingFeePercentNonEU`) as avg_processing_fee_non_eu,
                    SUM(`chargebackFeeFixed`) as sum_chargeback_fee
                FROM `{table_name}`
                WHERE `{date_column}` BETWEEN %s AND %s
                GROUP BY `{date_column}`
                ORDER BY `{date_column}`
            """
            mysql_results = mysql.execute_query(mysql_query, (start_date.isoformat(), end_date.isoformat()))
            mysql_query_str = mysql.last_query
            mysql_query_str = mysql.cursor._executed

        # BigQuery query
        with BigQueryConnection() as bq:
            bq_date_column = camel_to_snake(date_column)
            bq_query = f"""
                SELECT
                    DATETIME({bq_date_column},'UTC') as date_col,
                    COUNT(*) as record_count,
                    SUM(rolling_reserve_percent) as sum_rolling_reserve_pct,
                    AVG(processing_fee_percent_eu) as avg_processing_fee_eu,
                    AVG(processing_fee_percent_non_eu) as avg_processing_fee_non_eu,
                    SUM(chargeback_fee_fixed) as sum_chargeback_fee
                FROM `{bq.project_id}.{bq.dataset_id}.{table_name}`
                WHERE DATETIME({bq_date_column},'UTC') BETWEEN '{start_date.isoformat()}' AND '{end_date.isoformat()}'
                GROUP BY {bq_date_column}
                ORDER BY {bq_date_column}
            """
            bq_results = bq.execute_query(bq_query)
            bq_query_str = bq.last_query

        # Compare results
        self._compare_aggregates(
            table_name, mysql_results, bq_results,
            mysql_query_str, bq_query_str, date_column
        )

    def test_spell_purchase_success_rate_aggregates(self, table_date_columns):
        """Test numeric aggregations for spell_purchase_success_rate grouped by date."""
        table_name = 'spell_purchase_success_rate'
        date_column = table_date_columns[table_name]

        # Test last 7 days
        end_date = (datetime.now() - timedelta(days=1)).date()
        start_date = end_date - timedelta(days=7)

        # MySQL query
        with MySQLConnection() as mysql:
            mysql_query = f"""
                SELECT
                    `{date_column}` as date_col,
                    COUNT(*) as record_count,
                    SUM(`totalTransactionCount`) as sum_total_transactions,
                    SUM(`successfullTransactionCount`) as sum_successful_transactions,
                    SUM(`unsuccessfulTransactionCount`) as sum_unsuccessful_transactions,
                    AVG(`Rate`) as avg_rate
                FROM `{table_name}`
                WHERE `{date_column}` BETWEEN %s AND %s
                GROUP BY `{date_column}`
                ORDER BY `{date_column}`
            """
            mysql_results = mysql.execute_query(mysql_query, (start_date.isoformat(), end_date.isoformat()))
            mysql_query_str = mysql.last_query
            mysql_query_str = mysql.cursor._executed

        # BigQuery query
        with BigQueryConnection() as bq:
            bq_date_column = camel_to_snake(date_column)
            bq_query = f"""
                SELECT
                    {bq_date_column} as date_col,
                    COUNT(*) as record_count,
                    SUM(total_transaction_count) as sum_total_transactions,
                    SUM(successfull_transaction_count) as sum_successful_transactions,
                    SUM(unsuccessful_transaction_count) as sum_unsuccessful_transactions,
                    AVG(rate) as avg_rate
                FROM `{bq.project_id}.{bq.dataset_id}.{table_name}`
                WHERE {bq_date_column} BETWEEN '{start_date.isoformat()}' AND '{end_date.isoformat()}'
                GROUP BY {bq_date_column}
                ORDER BY {bq_date_column}
            """
            bq_results = bq.execute_query(bq_query)
            bq_query_str = bq.last_query

        # Compare results
        self._compare_aggregates(
            table_name, mysql_results, bq_results,
            mysql_query_str, bq_query_str, date_column
        )

    def test_spell_purchases_enriched(self, table_date_columns):
        """Test numeric aggregations for spell_purchases_enriched grouped by date."""
        table_name = 'spell_purchases_enriched'
        date_column = table_date_columns[table_name]

        # Test last 7 days
        end_date = (datetime.now(timezone.utc) - timedelta(days=1)).date()
        start_date = end_date - timedelta(days=7)

        # MySQL query
        with MySQLConnection() as mysql:
            mysql_query = f"""
                SELECT
                    `{date_column}` as date_col,
                    COUNT(*) as record_count,
                    SUM(`amount`) as sum_amount,
                    SUM(`baseAmount`) as sum_base_amount,
                    SUM(`grossProfit`) as sum_gross_profit
                FROM `{table_name}`
                WHERE `{date_column}` BETWEEN %s AND %s
                GROUP BY `{date_column}`
                ORDER BY `{date_column}`
            """
            mysql_results = mysql.execute_query(mysql_query, (start_date.isoformat(), end_date.isoformat()))
            mysql_query_str = mysql.last_query
            mysql_query_str = mysql.cursor._executed


        # BigQuery query
        with BigQueryConnection() as bq:
            bq_date_column = camel_to_snake(date_column)
            bq_query = f"""
                SELECT
                    DATETIME({bq_date_column},'UTC') as date_col,
                    COUNT(*) as record_count,
                    SUM(amount) as sum_amount,
                    SUM(base_amount) as sum_base_amount,
                    SUM(gross_profit) as sum_gross_profit
                FROM `{bq.project_id}.{bq.dataset_id}.{table_name}`
                WHERE DATETIME({bq_date_column},'UTC') BETWEEN '{start_date.isoformat()}' AND '{end_date.isoformat()}'
                GROUP BY date_col
                ORDER BY date_col
            """
            bq_results = bq.execute_query(bq_query)
            bq_query_str = bq.last_query

        # Compare results
        self._compare_aggregates(
            table_name, mysql_results, bq_results,
            mysql_query_str, bq_query_str, date_column
        )

    def _compare_aggregates(self, table_name, mysql_results, bq_results,
                           mysql_query, bq_query, date_column):
        """Compare aggregated results between MySQL and BigQuery."""

        # Convert results to dictionaries keyed by date
        mysql_by_date = {str(row['date_col']): row for row in mysql_results}
        bq_by_date = {str(row['date_col']): row for row in bq_results}

        # Check if date sets match
        mysql_dates = set(mysql_by_date.keys())
        bq_dates = set(bq_by_date.keys())

        if mysql_dates != bq_dates:
            missing_in_bq = mysql_dates - bq_dates
            extra_in_bq = bq_dates - mysql_dates
            error_msg = (
                f"\nDate mismatch for {table_name}:\n"
                f"  Missing in BigQuery: {missing_in_bq}\n"
                f"  Extra in BigQuery: {extra_in_bq}\n\n"
                f"MySQL query:\n  {mysql_query}\n\n"
                f"BigQuery query:\n  {bq_query}\n"
            )
            assert False, error_msg

        # Compare aggregates for each date
        mismatches = []
        for date_key in mysql_dates:
            mysql_row = mysql_by_date[date_key]
            bq_row = bq_by_date[date_key]

            for col in mysql_row.keys():
                if col == 'date_col':
                    continue

                mysql_val = mysql_row[col]
                bq_val = bq_row.get(col)

                # Normalize values for comparison
                mysql_val = float(mysql_val) if mysql_val is not None else None
                bq_val = float(bq_val) if bq_val is not None else None

                # Allow small floating point differences (0.01)
                if mysql_val is not None and bq_val is not None:
                    if abs(mysql_val - bq_val) > 0.01:
                        mismatches.append({
                            'date': date_key,
                            'column': col,
                            'mysql_value': mysql_val,
                            'bq_value': bq_val,
                            'difference': abs(mysql_val - bq_val)
                        })
                elif mysql_val != bq_val:  # One is None, other isn't
                    mismatches.append({
                        'date': date_key,
                        'column': col,
                        'mysql_value': mysql_val,
                        'bq_value': bq_val,
                        'difference': 'NULL mismatch'
                    })

        if mismatches:
            error_msg = (
                f"\nNumeric aggregate mismatches for {table_name}:\n"
                f"  Total mismatches: {len(mismatches)}\n"
                f"  First 10 mismatches:\n"
            )
            for mismatch in mismatches[:10]:
                error_msg += (
                    f"    Date: {mismatch['date']}, Column: {mismatch['column']}, "
                    f"MySQL: {mismatch['mysql_value']}, BQ: {mismatch['bq_value']}, "
                    f"Diff: {mismatch['difference']}\n"
                )
            error_msg += (
                f"\nMySQL query:\n  {mysql_query}\n\n"
                f"BigQuery query:\n  {bq_query}\n"
            )
            assert False, error_msg
        else:
            error_msg = (
                f"Watch this \n"
                f"\nMySQL query:\n  {mysql_query}\n\n"
                f"BigQuery query:\n  {bq_query}\n"
            )
            assert False, error_msg
        # Success message
        print(f"\n✓ Numeric aggregates match for {table_name} across {len(mysql_dates)} dates")

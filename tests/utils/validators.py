import re
from typing import Dict, List, Any
from decimal import Decimal
from datetime import date, datetime
import json


class DataValidator:

    @staticmethod
    def camel_to_snake(name: str) -> str:
        """Convert camelCase to snake_case."""
        # Insert underscore before uppercase letters and convert to lowercase
        s1 = re.sub('(.)([A-Z][a-z]+)', r'\1_\2', name)
        return re.sub('([a-z0-9])([A-Z])', r'\1_\2', s1).lower()

    @staticmethod
    def compare_row_counts(mysql_count: int, bq_count: int) -> Dict[str, Any]:
        difference = abs(mysql_count - bq_count)
        difference_percent = (difference / mysql_count * 100) if mysql_count > 0 else 0

        is_valid = mysql_count == bq_count

        return {
            'is_valid': is_valid,
            'mysql_count': mysql_count,
            'bq_count': bq_count,
            'difference': difference,
            'difference_percent': difference_percent
        }

    @staticmethod
    def map_mysql_type_to_bq(mysql_type: str) -> str:
        mysql_type_lower = mysql_type.lower()

        # Handle DECIMAL with precision and scale
        if mysql_type_lower.startswith("decimal"):
            match = re.search(r"decimal\((\d+),\s*(\d+)\)", mysql_type_lower)
            if match:
                precision = int(match.group(1))
                scale = int(match.group(2))

                if precision < 20 and scale <= 9:
                    return "NUMERIC"
                else:
                    return "BIGNUMERIC"

            # fallback if no precision info
            return "NUMERIC"

        mysql_base_type = mysql_type_lower.split('(')[0]

        type_mapping = {
            'bigint': 'INTEGER',
            'int': 'INTEGER',
            'tinyint': 'INTEGER',
            'smallint': 'INTEGER',
            'mediumint': 'INTEGER',
            'varchar': 'STRING',
            'char': 'STRING',
            'text': 'STRING',
            'mediumtext': 'STRING',
            'longtext': 'STRING',
            'date': 'DATE',
            'datetime': 'TIMESTAMP',  # MySQL DATETIME maps to BigQuery TIMESTAMP
            'timestamp': 'TIMESTAMP',
            'float': 'FLOAT',
            'double': 'FLOAT',
            'enum': 'STRING',
            'json': 'JSON'

        }

        return type_mapping.get(mysql_base_type, 'STRING')

    @staticmethod
    def compare_schemas(mysql_schema: List[Dict[str, Any]], bq_schema: List[Dict[str, Any]]) -> Dict[str, Any]:
        # MySQL columns with original names
        mysql_columns = {col['column_name']: col for col in mysql_schema}

        # Convert MySQL column names to snake_case to match BigQuery naming
        mysql_columns_snake = {
            DataValidator.camel_to_snake(name): {'original_name': name, **col}
            for name, col in mysql_columns.items()
        }

        # BigQuery columns are already in snake_case
        bq_columns = {col['column_name']: col for col in bq_schema}

        missing_in_bq = set(mysql_columns_snake.keys()) - set(bq_columns.keys())
        extra_in_bq = set(bq_columns.keys()) - set(mysql_columns_snake.keys())

        # Filter out expected pipeline columns (_dlt_load_id and _dlt_id)
        expected_pipeline_columns = {'_dlt_load_id', '_dlt_id'}
        unexpected_extra_in_bq = extra_in_bq - expected_pipeline_columns

        type_mismatches = []
        for col_name in set(mysql_columns_snake.keys()) & set(bq_columns.keys()):
            mysql_col = mysql_columns_snake[col_name]
            bq_col = bq_columns[col_name]

            # if decimal, pass in the column type for precision and scale (numeric/bignumeric)
            if mysql_col['data_type'] == 'decimal':
                expected_bq_type = DataValidator.map_mysql_type_to_bq(mysql_col['column_type'])
            else:
                expected_bq_type = DataValidator.map_mysql_type_to_bq(mysql_col['data_type'])

            if expected_bq_type != bq_col['data_type']:
                type_mismatches.append({
                    'column': col_name,
                    'mysql_original_name': mysql_col.get('original_name', col_name),
                    'mysql_type': mysql_col['data_type'],
                    'expected_bq_type': expected_bq_type,
                    'actual_bq_type': bq_col['data_type']
                })

        is_valid = len(missing_in_bq) == 0 and len(unexpected_extra_in_bq) == 0 and len(type_mismatches) == 0

        return {
            'is_valid': is_valid,
            'missing_in_bq': list(missing_in_bq),
            'extra_in_bq': list(unexpected_extra_in_bq),
            'pipeline_columns': list(extra_in_bq & expected_pipeline_columns),
            'type_mismatches': type_mismatches
        }

    @staticmethod
    def normalize_value(value: Any) -> Any:
        if isinstance(value, Decimal):
            return float(value)
        elif isinstance(value, datetime):
            # Remove timezone info for comparison (BigQuery adds timezone)
            if value.tzinfo is not None:
                value = value.replace(tzinfo=None)
            return value.isoformat()
        elif isinstance(value, date):
            return value.isoformat()
        elif isinstance(value, str):
            # Try parsing JSON (for MySQL JSON fields)
            try:
                parsed = json.loads(value)
                return DataValidator.normalize_value(parsed)
            except (ValueError, TypeError):
                # Not JSON, normalize timestamp-like strings
                # Remove timezone info from string timestamps for comparison
                # Handle various timezone formats: +00:00, +0000, Z
                value = re.sub(r'[+\-]\d{2}:\d{2}$', '', value)  # +00:00 or -05:00
                value = re.sub(r'[+\-]\d{4}$', '', value)        # +0000 or -0500
                value = value.rstrip('Z')                         # Z (UTC)
                return value
        elif isinstance(value, dict):
            # Normalize nested JSON and sort keys
            return {
                k: DataValidator.normalize_value(v)
                for k, v in sorted(value.items())
            }

        elif isinstance(value, list):
            return [DataValidator.normalize_value(v) for v in value]
        elif value is None:
            return None
        return value

    @staticmethod
    def compare_sample_data(mysql_data: List[Dict[str, Any]], bq_data: List[Dict[str, Any]],
                          primary_key: str = 'id') -> Dict[str, Any]:
        mysql_by_key = {
            str(DataValidator.normalize_value(row[primary_key])): row
            for row in mysql_data if primary_key in row
        }
        bq_by_key = {
            str(DataValidator.normalize_value(row[primary_key])): row
            for row in bq_data if primary_key in row
        }

        common_keys = set(mysql_by_key.keys()) & set(bq_by_key.keys())
        mismatches = []

        # Pipeline columns to exclude from comparison
        pipeline_columns = {'_dlt_load_id', '_dlt_id'}

        for key in common_keys:
            mysql_row = mysql_by_key[key]
            bq_row = bq_by_key[key]

            for mysql_col_name in mysql_row.keys():
                # Convert MySQL column name to snake_case to match BigQuery
                bq_col_name = DataValidator.camel_to_snake(mysql_col_name)

                if bq_col_name not in bq_row or bq_col_name in pipeline_columns:
                    continue

                mysql_val = DataValidator.normalize_value(mysql_row[mysql_col_name])
                bq_val = DataValidator.normalize_value(bq_row[bq_col_name])

                if isinstance(mysql_val, float) and isinstance(bq_val, float):
                    if mysql_val != bq_val:
                        mismatches.append({
                            'key': key,
                            'column': f"{mysql_col_name} ({bq_col_name})",
                            'mysql_value': mysql_val,
                            'bq_value': bq_val
                        })
                elif mysql_val != bq_val:
                    mismatches.append({
                        'key': key,
                        'column': f"{mysql_col_name} ({bq_col_name})",
                        'mysql_value': mysql_val,
                        'bq_value': bq_val
                    })

        total_compared = len(common_keys)
        match_rate = ((total_compared - len(mismatches)) / total_compared * 100) if total_compared > 0 else 0

        return {
            'is_valid': len(mismatches) == 0,
            'total_compared': total_compared,
            'mismatches': mismatches[:10],
            'total_mismatches': len(mismatches),
            'match_rate': match_rate
        }

    @staticmethod
    def compare_aggregates(mysql_agg: Dict[str, Any], bq_agg: Dict[str, Any]) -> Dict[str, Any]:
        mysql_count = mysql_agg.get('row_count', 0)
        bq_count = bq_agg.get('row_count', 0)

        difference = abs(mysql_count - bq_count)
        difference_percent = (difference / mysql_count * 100) if mysql_count > 0 else 0

        is_valid = mysql_count == bq_count

        return {
            'is_valid': is_valid,
            'mysql_aggregates': mysql_agg,
            'bq_aggregates': bq_agg,
            'difference': difference,
            'difference_percent': difference_percent
        }

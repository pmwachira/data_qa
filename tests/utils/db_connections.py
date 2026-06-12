import os
import re
from typing import Any, Dict, List
import mysql.connector
from google.cloud import bigquery
from dotenv import load_dotenv

load_dotenv()


def camel_to_snake(name: str) -> str:
    """Convert camelCase to snake_case."""
    s1 = re.sub('(.)([A-Z][a-z]+)', r'\1_\2', name)
    return re.sub('([a-z0-9])([A-Z])', r'\1_\2', s1).lower()


class MySQLConnection:
    def __init__(self):
        self.config = {
            'host': os.getenv('MYSQL_HOST'),
            'port': int(os.getenv('MYSQL_PORT', 3306)),
            'user': os.getenv('MYSQL_USER'),
            'password': os.getenv('MYSQL_PASSWORD'),
            'database': os.getenv('MYSQL_DATABASE')
        }
        self.connection = None
        self.cursor = None
        self.last_query = None

    def __enter__(self):
        self.connection = mysql.connector.connect(**self.config)
        self.cursor = self.connection.cursor(dictionary=True)
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        if self.cursor:
            self.cursor.close()
        if self.connection:
            self.connection.close()

    def execute_query(self, query: str, params: tuple = None) -> List[Dict[str, Any]]:
        self.last_query = query if not params else query % params
        self.cursor.execute(query, params)
        return self.cursor.fetchall()

    def get_row_count(self, table_name: str, date_column: str = None, max_date: str = None) -> int:
        if date_column and max_date:
            query = f"SELECT COUNT(*) as count FROM `{table_name}` WHERE `{date_column}` <= %s"
            result = self.execute_query(query, (max_date,))
        else:
            query = f"SELECT COUNT(*) as count FROM `{table_name}`"
            result = self.execute_query(query)
        return result[0]['count']

    def get_schema(self, table_name: str) -> List[Dict[str, Any]]:
        query = """
            SELECT
                COLUMN_NAME as column_name,
                DATA_TYPE as data_type,
                IS_NULLABLE as is_nullable,
                COLUMN_TYPE as column_type
            FROM INFORMATION_SCHEMA.COLUMNS
            WHERE TABLE_SCHEMA = %s AND TABLE_NAME = %s
            ORDER BY ORDINAL_POSITION
        """
        return self.execute_query(query, (self.config['database'], table_name))

    def get_sample_data(self, table_name: str, limit: int = 100, date_column: str = None, max_date: str = None, min_date: str = None) -> List[Dict[str, Any]]:
        if date_column and max_date:
            query = f"SELECT * FROM `{table_name}` WHERE `{date_column}` > %s AND `{date_column}`<= %s ORDER BY RAND() LIMIT {limit}"
            return self.execute_query(query, (min_date, max_date))
        else:
            query = f"SELECT * FROM `{table_name}` ORDER BY RAND() LIMIT {limit}"
            return self.execute_query(query)

    def get_aggregates(self, table_name: str, date_column: str, start_date: str, end_date: str) -> Dict[str, Any]:
        query = f"""
            SELECT
                COUNT(*) as row_count,
                MIN(`{date_column}`) as min_date,
                MAX(`{date_column}`) as max_date
            FROM `{table_name}`
            WHERE `{date_column}` BETWEEN %s AND %s
        """
        result = self.execute_query(query, (start_date, end_date))
        return result[0] if result else {}


class BigQueryConnection:
    def __init__(self):
        self.project_id = os.getenv('GCP_PROJECT_ID')
        self.dataset_id = os.getenv('GCP_DATASET_ID')
        credentials_path = os.getenv('GOOGLE_APPLICATION_CREDENTIALS')
        if credentials_path:
            os.environ['GOOGLE_APPLICATION_CREDENTIALS'] = credentials_path
        self.client = None
        self.last_query = None

    def __enter__(self):
        self.client = bigquery.Client(project=self.project_id)
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        if self.client:
            self.client.close()

    def execute_query(self, query: str) -> List[Dict[str, Any]]:
        self.last_query = query
        query_job = self.client.query(query)
        results = query_job.result()
        return [dict(row) for row in results]

    def get_row_count(self, table_name: str, date_column: str = None, max_date: str = None) -> int:
        if date_column and max_date:
            # Convert MySQL column name to BigQuery snake_case
            bq_date_column = camel_to_snake(date_column)
            query = f"""
                SELECT COUNT(*) as count
                FROM `{self.project_id}.{self.dataset_id}.{table_name}`
                WHERE {bq_date_column} <= '{max_date}'
            """
        else:
            query = f"""
                SELECT COUNT(*) as count
                FROM `{self.project_id}.{self.dataset_id}.{table_name}`
            """
        result = self.execute_query(query)
        return result[0]['count']

    def get_schema(self, table_name: str) -> List[Dict[str, Any]]:
        table_ref = f"{self.project_id}.{self.dataset_id}.{table_name}"
        table = self.client.get_table(table_ref)

        schema_list = []
        for field in table.schema:
            schema_list.append({
                'column_name': field.name,
                'data_type': field.field_type,
                'is_nullable': 'YES' if field.mode == 'NULLABLE' else 'NO'
            })
        return schema_list

    def get_sample_data(self, table_name: str, limit: int = 100, date_column: str = None, max_date: str = None) -> List[Dict[str, Any]]:
        if date_column and max_date:
            # Convert MySQL column name to BigQuery snake_case
            bq_date_column = camel_to_snake(date_column)
            query = f"""
                SELECT *
                FROM `{self.project_id}.{self.dataset_id}.{table_name}`
                WHERE {bq_date_column} <= '{max_date}'
                ORDER BY RAND()
                LIMIT {limit}
            """
        else:
            query = f"""
                SELECT *
                FROM `{self.project_id}.{self.dataset_id}.{table_name}`
                ORDER BY RAND()
                LIMIT {limit}
            """
        return self.execute_query(query)

    def get_aggregates(self, table_name: str, date_column: str, start_date: str, end_date: str) -> Dict[str, Any]:
        # Convert MySQL column name to BigQuery snake_case
        bq_date_column = camel_to_snake(date_column)
        query = f"""
            SELECT
                COUNT(*) as row_count,
                MIN({bq_date_column}) as min_date,
                MAX({bq_date_column}) as max_date
            FROM `{self.project_id}.{self.dataset_id}.{table_name}`
            WHERE datetime({bq_date_column},'UTC') BETWEEN '{start_date}' AND '{end_date}'
        """
        result = self.execute_query(query)
        return result[0] if result else {}

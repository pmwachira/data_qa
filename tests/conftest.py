import os
import pytest
from dotenv import load_dotenv
from tests.utils.tables_config import table_list

load_dotenv()


@pytest.fixture(scope="session")
def config():
    return {
        'sample_size': int(os.getenv('SAMPLE_SIZE', 100)),
        'tables': [t["name"] for t in table_list]
    }


@pytest.fixture(scope="session")
def table_date_columns():
    return {t["name"]: t["date"] for t in table_list if t["date"] is not None}

@pytest.fixture(scope="session")
def table_id_columns():
    return [(t["name"], t["id"]) for t in table_list if t["id"] is not None]

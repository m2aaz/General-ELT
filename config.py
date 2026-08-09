import yaml
from dataclasses import dataclass

def load_config(config_path='config.yaml'):
    with open(config_path, 'r') as file:
        return yaml.safe_load(file)

@dataclass
class Config:
    server: str
    database: str
    driver: str
    raw_data_path: str
    raw_table_name: str
    metadata_table_name: str
    trusted_connection: bool
    log_level: str
    dim_tables: dict
    fact_table: str
    supported_file_types : list
    expected_columns : list

config_data = load_config('config.yaml')

config = Config(
    server=config_data['database']['server'],
    database=config_data['database']['name'],
    driver=config_data['database']['driver'],
    raw_data_path=config_data['paths']['raw_data'],
    raw_table_name=config_data['tables']['raw_table'],
    metadata_table_name=config_data['tables']['metadata_table'],
    trusted_connection=config_data['database']['trusted_connection'],
    log_level=config_data['pipeline']['log_level'],
    dim_tables={
        'customer': config_data['tables']['dim_customer'],
        'product': config_data['tables']['dim_product'],
        'date': config_data['tables']['dim_date']
    },
    fact_table=config_data['tables']['fact_orders'],
    supported_file_types=config_data['supported_file_types'],
    expected_columns=config_data['expected_columns']
)
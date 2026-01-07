"""
Configurações globais do projeto.
"""
from pathlib import Path
from typing import Dict, Any

class Settings:
    """Configurações centralizadas do projeto."""

    # Diretórios
    PROJECT_ROOT = Path(__file__).parent.parent.parent
    DATA_DIR = PROJECT_ROOT / 'data'
    RAW_DATA_DIR = DATA_DIR / 'raw'
    PROCESSED_DATA_DIR = DATA_DIR / 'processed'
    OUTPUT_DIR = PROJECT_ROOT / 'outputs'  # Tudo salvo em outputs/

    # Arquivos de dados
    FLIGHTS_FILE = 'flights.csv'
    AIRPORTS_FILE = 'airports.csv'
    AIRLINES_FILE = 'airlines.csv'

    # Configurações de análise
    RANDOM_STATE = 42
    N_CLUSTERS_AIRLINES = 4
    N_CLUSTERS_AIRPORTS = 3
    N_CLUSTERS_ROUTES = 3

    # Amostragem
    ANOMALY_SAMPLE_SIZE = 100_000
    TEMPORAL_FEATURES_SAMPLE_SIZE = 10_000

    # Limites de filtragem
    MIN_FLIGHTS_PER_ROUTE = 50
    MIN_FLIGHTS_PER_COMBINATION = 100

    # Winsorização
    WINSORIZE_PERCENTILE = 99

    # Detecção de anomalias
    ISOLATION_FOREST_CONTAMINATION = 0.05
    LOF_CONTAMINATION = 0.05
    LOF_N_NEIGHBORS = 20

    # Visualizações
    FIGURE_DPI = 300
    FIGURE_SIZE = (12, 8)
    MAP_ZOOM = 4

    # Feriados dos EUA 2015
    HOLIDAYS = [
        '2015-01-01',  # Ano Novo
        '2015-01-19',  # Martin Luther King Jr. Day
        '2015-02-16',  # Presidents Day
        '2015-05-25',  # Memorial Day
        '2015-07-04',  # Independence Day
        '2015-09-07',  # Labor Day
        '2015-10-12',  # Columbus Day
        '2015-11-11',  # Veterans Day
        '2015-11-26',  # Thanksgiving
        '2015-12-25',  # Natal
    ]

    @classmethod
    def create_directories(cls):
        """Criar diretórios necessários."""
        cls.OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
        cls.RAW_DATA_DIR.mkdir(parents=True, exist_ok=True)
        cls.PROCESSED_DATA_DIR.mkdir(parents=True, exist_ok=True)

    @classmethod
    def get_data_path(cls, filename: str, raw: bool = True) -> Path:
        """Obter caminho completo de arquivo de dados."""
        base_dir = cls.RAW_DATA_DIR if raw else cls.PROCESSED_DATA_DIR
        return base_dir / filename

    @classmethod
    def get_output_path(cls, filename: str) -> Path:
        """Obter caminho completo de arquivo de saída."""
        return cls.OUTPUT_DIR / filename

    @classmethod
    def to_dict(cls) -> Dict[str, Any]:
        """Converter configurações para dicionário."""
        return {
            'n_clusters_airlines': cls.N_CLUSTERS_AIRLINES,
            'n_clusters_airports': cls.N_CLUSTERS_AIRPORTS,
            'n_clusters_routes': cls.N_CLUSTERS_ROUTES,
            'random_state': cls.RANDOM_STATE,
            'anomaly_sample_size': cls.ANOMALY_SAMPLE_SIZE,
            'min_flights_per_route': cls.MIN_FLIGHTS_PER_ROUTE,
        }

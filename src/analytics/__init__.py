"""Módulo de análises."""
from .airline_clustering import AirlineClustering
from .airport_clustering import AirportClustering
from .route_clustering import RouteClustering
from .anomaly_detection import AnomalyDetection
from .temporal_analysis import TemporalAnalysis

__all__ = [
    'AirlineClustering',
    'AirportClustering',
    'RouteClustering',
    'AnomalyDetection',
    'TemporalAnalysis'
]

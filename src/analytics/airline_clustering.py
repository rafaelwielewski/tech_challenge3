"""
Clustering de companhias aéreas.
"""
import pandas as pd
import numpy as np
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import silhouette_score
from typing import Tuple
from ..config.settings import Settings


class AirlineClustering:
    """Análise de clustering para companhias aéreas."""

    def __init__(self):
        self.settings = Settings()
        self.scaler = StandardScaler()
        self.kmeans = None
        self.feature_matrix = None
        self.airline_features = None

    def build_features(self, flights_df: pd.DataFrame, airlines_df: pd.DataFrame) -> pd.DataFrame:
        """
        Construir matriz de features para companhias aéreas.

        Args:
            flights_df: DataFrame de voos
            airlines_df: DataFrame de companhias

        Returns:
            DataFrame com features agregadas por companhia
        """
        print("\n" + "="*70)
        print("AIRLINE CLUSTERING - FEATURE ENGINEERING")
        print("="*70)

        # Agregar estatísticas por companhia
        airline_stats = flights_df.groupby('AIRLINE').agg({
            # Atrasos
            'DEPARTURE_DELAY': ['mean', 'std', 'median'],
            'ARRIVAL_DELAY': ['mean', 'std', 'median'],

            # Delays específicos
            'WEATHER_DELAY': lambda x: x[x > 0].count() if (x > 0).any() else 0,
            'AIRLINE_DELAY': lambda x: x[x > 0].count() if (x > 0).any() else 0,
            'AIR_SYSTEM_DELAY': lambda x: x[x > 0].count() if (x > 0).any() else 0,
            'LATE_AIRCRAFT_DELAY': lambda x: x[x > 0].count() if (x > 0).any() else 0,

            # Operacionais
            'CANCELLED': ['sum', 'mean'],
            'DIVERTED': 'sum',
            'DISTANCE': ['mean', 'sum'],
            'FLIGHT_NUMBER': 'count',

            # Aeroportos
            'ORIGIN_AIRPORT': 'nunique',
            'DESTINATION_AIRPORT': 'nunique'
        })

        # Flatten column names
        airline_stats.columns = ['_'.join(col).strip() if isinstance(col, tuple) else col
                                for col in airline_stats.columns]

        # Renomear para nomes descritivos
        airline_stats = airline_stats.rename(columns={
            'DEPARTURE_DELAY_mean': 'avg_departure_delay',
            'DEPARTURE_DELAY_std': 'std_departure_delay',
            'DEPARTURE_DELAY_median': 'median_departure_delay',
            'ARRIVAL_DELAY_mean': 'avg_arrival_delay',
            'ARRIVAL_DELAY_std': 'std_arrival_delay',
            'ARRIVAL_DELAY_median': 'median_arrival_delay',
            'CANCELLED_sum': 'total_cancelled',
            'CANCELLED_mean': 'cancellation_rate',
            'DIVERTED_sum': 'total_diverted',
            'DISTANCE_mean': 'avg_distance',
            'DISTANCE_sum': 'total_distance',
            'FLIGHT_NUMBER_count': 'total_flights',
            'ORIGIN_AIRPORT_nunique': 'num_origin_airports',
            'DESTINATION_AIRPORT_nunique': 'num_dest_airports'
        })

        # Features derivadas
        airline_stats['on_time_rate'] = (
            (1 - airline_stats['cancellation_rate']) * 100
        )

        airline_stats['delay_variability'] = (
            airline_stats['std_departure_delay'] /
            (airline_stats['avg_departure_delay'].abs() + 1)
        )

        airline_stats['network_size'] = (
            airline_stats['num_origin_airports'] +
            airline_stats['num_dest_airports']
        ) / 2

        airline_stats['avg_flight_distance'] = airline_stats['avg_distance']

        # Merge com dados de companhias
        airline_stats = airline_stats.join(airlines_df.set_index('IATA_CODE'), how='left')

        print(f"Features construídas para {len(airline_stats)} companhias")
        print(f"Total de features: {len(airline_stats.columns)}")

        self.airline_features = airline_stats

        return airline_stats

    def perform_clustering(self, n_clusters: int = None) -> Tuple[np.ndarray, float]:
        """
        Executar K-Means clustering.

        Args:
            n_clusters: Número de clusters (usa configuração se None)

        Returns:
            Tuple com (labels, silhouette_score)
        """
        if self.airline_features is None:
            raise ValueError("Execute build_features() primeiro")

        if n_clusters is None:
            n_clusters = self.settings.N_CLUSTERS_AIRLINES

        print("\n" + "="*70)
        print(f"EXECUTANDO K-MEANS CLUSTERING (k={n_clusters})")
        print("="*70)

        # Selecionar features numéricas
        numeric_features = self.airline_features.select_dtypes(include=[np.number])

        # Remover colunas com todos NaN
        numeric_features = numeric_features.dropna(axis=1, how='all')

        # Preencher NaN restantes com mediana
        numeric_features = numeric_features.fillna(numeric_features.median())

        # Normalizar
        features_scaled = self.scaler.fit_transform(numeric_features)
        self.feature_matrix = features_scaled

        # K-Means
        self.kmeans = KMeans(
            n_clusters=n_clusters,
            random_state=self.settings.RANDOM_STATE,
            n_init=10,
            max_iter=300
        )

        labels = self.kmeans.fit_predict(features_scaled)

        # Silhouette score
        silhouette = silhouette_score(features_scaled, labels)

        print(f"\nSilhouette Score: {silhouette:.3f}")
        print(f"Inércia: {self.kmeans.inertia_:.0f}")

        # Distribuição dos clusters
        unique, counts = np.unique(labels, return_counts=True)
        print("\nDistribuição dos clusters:")
        for cluster, count in zip(unique, counts):
            print(f"  Cluster {cluster}: {count} companhias")

        return labels, silhouette

    def analyze_clusters(self, labels: np.ndarray) -> pd.DataFrame:
        """
        Analisar perfis dos clusters.

        Args:
            labels: Array com labels dos clusters

        Returns:
            DataFrame com perfis dos clusters
        """
        print("\n" + "="*70)
        print("ANÁLISE DE PERFIS DOS CLUSTERS")
        print("="*70)

        self.airline_features['cluster'] = labels

        # Métricas principais para análise
        key_metrics = [
            'avg_departure_delay',
            'avg_arrival_delay',
            'on_time_rate',
            'cancellation_rate',
            'total_flights',
            'avg_distance',
            'network_size'
        ]

        # Perfis dos clusters
        cluster_profiles = self.airline_features.groupby('cluster')[key_metrics].mean()

        # Adicionar contagens
        cluster_profiles['num_airlines'] = self.airline_features.groupby('cluster').size()

        print("\nPerfis dos clusters:")
        print(cluster_profiles.round(2))

        return cluster_profiles

    def get_cluster_assignments(self) -> pd.DataFrame:
        """
        Obter atribuições de cluster para cada companhia.

        Returns:
            DataFrame com companhia e cluster
        """
        if self.airline_features is None or 'cluster' not in self.airline_features.columns:
            raise ValueError("Execute perform_clustering() primeiro")

        # Criar DataFrame com código da companhia (do índice) e cluster
        assignments = pd.DataFrame({
            'AIRLINE': self.airline_features.index,
            'cluster': self.airline_features['cluster'].values
        })

        return assignments

    def save_results(self):
        """Salvar resultados da análise."""
        # Salvar features
        self.airline_features.to_csv(self.settings.get_output_path('airline_features.csv'))
        print(f"\nSalvo: {self.settings.get_output_path('airline_features.csv')}")

        # Salvar assignments
        assignments = self.get_cluster_assignments()
        assignments.to_csv(self.settings.get_output_path('airline_cluster_assignments.csv'), index=False)
        print(f"Salvo: {self.settings.get_output_path('airline_cluster_assignments.csv')}")

        # Salvar perfis
        if 'cluster' in self.airline_features.columns:
            profiles = self.analyze_clusters(self.airline_features['cluster'].values)
            profiles.to_csv(self.settings.get_output_path('cluster_profiles_detailed.csv'))
            print(f"Salvo: {self.settings.get_output_path('cluster_profiles_detailed.csv')}")

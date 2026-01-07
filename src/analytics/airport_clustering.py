"""
Clustering de aeroportos.
"""
import pandas as pd
import numpy as np
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import silhouette_score
from typing import Tuple
from ..config.settings import Settings


class AirportClustering:
    """Análise de clustering para aeroportos."""

    def __init__(self):
        self.settings = Settings()
        self.scaler = StandardScaler()
        self.kmeans = None
        self.airport_features = None

    def perform_clustering(self, airport_features: pd.DataFrame,
                          n_clusters: int = None) -> Tuple[np.ndarray, float]:
        """
        Executar K-Means clustering em aeroportos.

        Args:
            airport_features: DataFrame com features de aeroportos
            n_clusters: Número de clusters

        Returns:
            Tuple com (labels, silhouette_score)
        """
        if n_clusters is None:
            n_clusters = self.settings.N_CLUSTERS_AIRPORTS

        print("\n" + "="*70)
        print(f"AIRPORT CLUSTERING (k={n_clusters})")
        print("="*70)

        self.airport_features = airport_features.copy()

        # Normalizar
        features_scaled = self.scaler.fit_transform(airport_features)

        # K-Means
        self.kmeans = KMeans(
            n_clusters=n_clusters,
            random_state=self.settings.RANDOM_STATE,
            n_init=10
        )

        labels = self.kmeans.fit_predict(features_scaled)
        silhouette = silhouette_score(features_scaled, labels)

        print(f"Silhouette Score: {silhouette:.3f}")

        self.airport_features['cluster'] = labels

        return labels, silhouette

    def save_results(self):
        """Salvar resultados."""
        output_path = self.settings.get_output_path('airport_clusters.csv')
        self.airport_features.to_csv(output_path)
        print(f"Salvo: {output_path}")

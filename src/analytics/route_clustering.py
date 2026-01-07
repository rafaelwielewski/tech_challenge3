"""
Clustering de rotas.
"""
import pandas as pd
import numpy as np
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import silhouette_score
from typing import Tuple
from ..config.settings import Settings


class RouteClustering:
    """Análise de clustering para rotas."""

    def __init__(self):
        self.settings = Settings()
        self.scaler = StandardScaler()
        self.kmeans = None
        self.route_features = None

    def perform_clustering(self, route_features: pd.DataFrame,
                          n_clusters: int = None) -> Tuple[np.ndarray, float]:
        """
        Executar K-Means clustering em rotas.

        Args:
            route_features: DataFrame com features de rotas
            n_clusters: Número de clusters

        Returns:
            Tuple com (labels, silhouette_score)
        """
        if n_clusters is None:
            n_clusters = self.settings.N_CLUSTERS_ROUTES

        print("\n" + "="*70)
        print(f"ROUTE CLUSTERING (k={n_clusters})")
        print("="*70)

        self.route_features = route_features.copy()

        # Normalizar
        features_scaled = self.scaler.fit_transform(route_features)

        # K-Means
        self.kmeans = KMeans(
            n_clusters=n_clusters,
            random_state=self.settings.RANDOM_STATE,
            n_init=10
        )

        labels = self.kmeans.fit_predict(features_scaled)
        silhouette = silhouette_score(features_scaled, labels)

        print(f"Silhouette Score: {silhouette:.3f}")

        self.route_features['cluster'] = labels

        return labels, silhouette

    def save_results(self):
        """Salvar resultados."""
        output_path = self.settings.get_output_path('route_clusters.csv')
        self.route_features.to_csv(output_path)
        print(f"Salvo: {output_path}")

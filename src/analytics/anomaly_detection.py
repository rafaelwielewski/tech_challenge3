"""
Detecção de anomalias em voos.
"""
import pandas as pd
import numpy as np
from sklearn.ensemble import IsolationForest
from sklearn.neighbors import LocalOutlierFactor
from sklearn.preprocessing import StandardScaler
from typing import Tuple
from ..config.settings import Settings


class AnomalyDetection:
    """Detecção de anomalias usando múltiplos algoritmos."""

    def __init__(self):
        self.settings = Settings()
        self.scaler = StandardScaler()

    def detect_anomalies(self, flights_df: pd.DataFrame,
                        sample_size: int = None) -> pd.DataFrame:
        """
        Detectar anomalias usando Isolation Forest e LOF.

        Args:
            flights_df: DataFrame de voos
            sample_size: Tamanho da amostra

        Returns:
            DataFrame com anomalias detectadas
        """
        if sample_size is None:
            sample_size = self.settings.ANOMALY_SAMPLE_SIZE

        print("\n" + "="*70)
        print(f"DETECÇÃO DE ANOMALIAS (amostra: {sample_size:,})")
        print("="*70)

        # Amostra
        sample_df = flights_df.sample(
            n=min(sample_size, len(flights_df)),
            random_state=self.settings.RANDOM_STATE
        )

        # Features para detecção
        feature_cols = [
            'DEPARTURE_DELAY', 'ARRIVAL_DELAY', 'DISTANCE',
            'SCHEDULED_TIME', 'ELAPSED_TIME'
        ]

        # Remover NaN
        sample_df = sample_df.dropna(subset=feature_cols)
        features = sample_df[feature_cols]

        # Normalizar
        features_scaled = self.scaler.fit_transform(features)

        # Isolation Forest
        iso_forest = IsolationForest(
            contamination=self.settings.ISOLATION_FOREST_CONTAMINATION,
            random_state=self.settings.RANDOM_STATE,
            n_jobs=-1
        )
        iso_predictions = iso_forest.fit_predict(features_scaled)

        # LOF
        lof = LocalOutlierFactor(
            contamination=self.settings.LOF_CONTAMINATION,
            n_neighbors=self.settings.LOF_N_NEIGHBORS,
            n_jobs=-1
        )
        lof_predictions = lof.fit_predict(features_scaled)

        # Adicionar ao DataFrame
        sample_df['anomaly_iso'] = (iso_predictions == -1).astype(int)
        sample_df['anomaly_lof'] = (lof_predictions == -1).astype(int)
        sample_df['anomaly_consensus'] = (
            (sample_df['anomaly_iso'] == 1) &
            (sample_df['anomaly_lof'] == 1)
        ).astype(int)

        # Estatísticas
        print(f"\nAnomalia Isolation Forest: {sample_df['anomaly_iso'].sum():,} "
              f"({sample_df['anomaly_iso'].mean()*100:.1f}%)")
        print(f"Anomalia LOF: {sample_df['anomaly_lof'].sum():,} "
              f"({sample_df['anomaly_lof'].mean()*100:.1f}%)")
        print(f"Anomalia Consenso: {sample_df['anomaly_consensus'].sum():,} "
              f"({sample_df['anomaly_consensus'].mean()*100:.1f}%)")

        return sample_df

    def save_results(self, anomaly_df: pd.DataFrame):
        """Salvar resultados."""
        output_path = self.settings.get_output_path('flight_anomalies.csv')
        anomaly_df.to_csv(output_path, index=False)
        print(f"\nSalvo: {output_path}")

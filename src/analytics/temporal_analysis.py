"""
Análise temporal de padrões de voos.
"""
import pandas as pd
import numpy as np
from typing import Tuple
from ..config.settings import Settings


class TemporalAnalysis:
    """Análise de padrões temporais."""

    def __init__(self):
        self.settings = Settings()

    def analyze_hourly_patterns(self, flights_df: pd.DataFrame) -> pd.DataFrame:
        """
        Analisar padrões por hora do dia.

        Args:
            flights_df: DataFrame de voos com SCHEDULED_HOUR

        Returns:
            DataFrame com análise horária
        """
        print("\n" + "="*70)
        print("ANÁLISE HORÁRIA")
        print("="*70)

        hourly = flights_df.groupby('SCHEDULED_HOUR').agg({
            'DEPARTURE_DELAY': ['mean', 'std', 'median'],
            'ARRIVAL_DELAY': 'mean',
            'CANCELLED': 'mean',
            'FLIGHT_NUMBER': 'count'
        })

        hourly.columns = [
            'avg_delay', 'std_delay', 'median_delay',
            'avg_arrival_delay', 'cancellation_rate', 'num_flights'
        ]

        hourly = hourly.reset_index()

        print(f"Análise completa para {len(hourly)} horas")

        return hourly

    def analyze_seasonal_patterns(self, flights_df: pd.DataFrame) -> pd.DataFrame:
        """
        Analisar padrões sazonais.

        Args:
            flights_df: DataFrame de voos com SEASON

        Returns:
            DataFrame com análise sazonal
        """
        print("\n" + "="*70)
        print("ANÁLISE SAZONAL")
        print("="*70)

        seasonal = flights_df.groupby('SEASON').agg({
            'DEPARTURE_DELAY': ['mean', 'std'],
            'ARRIVAL_DELAY': 'mean',
            'CANCELLED': 'mean',
            'WEATHER_DELAY': lambda x: (x > 0).sum() / len(x) if len(x) > 0 else 0,
            'AIRLINE': 'count'
        })

        seasonal.columns = [
            'DEPARTURE_DELAY_mean', 'DEPARTURE_DELAY_std',
            'ARRIVAL_DELAY_mean', 'CANCELLED_mean',
            'WEATHER_DELAY_<lambda>', 'AIRLINE_count'
        ]

        seasonal = seasonal.reset_index()

        print(f"Análise para {len(seasonal)} estações")

        return seasonal

    def analyze_monthly_patterns(self, flights_df: pd.DataFrame) -> pd.DataFrame:
        """
        Analisar padrões mensais.

        Args:
            flights_df: DataFrame de voos

        Returns:
            DataFrame com análise mensal
        """
        print("\n" + "="*70)
        print("ANÁLISE MENSAL")
        print("="*70)

        monthly = flights_df.groupby('MONTH').agg({
            'DEPARTURE_DELAY': ['mean', 'std'],
            'ARRIVAL_DELAY': 'mean',
            'CANCELLED': 'mean',
            'FLIGHT_NUMBER': 'count'
        })

        monthly.columns = [
            'avg_delay', 'std_delay', 'avg_arrival_delay',
            'cancellation_rate', 'num_flights'
        ]

        monthly = monthly.reset_index()

        print(f"Análise para {len(monthly)} meses")

        return monthly

    def save_results(self, hourly_df: pd.DataFrame,
                    seasonal_df: pd.DataFrame,
                    monthly_df: pd.DataFrame):
        """Salvar resultados das análises temporais."""

        hourly_path = self.settings.get_output_path('hourly_analysis.csv')
        seasonal_path = self.settings.get_output_path('seasonal_analysis.csv')
        monthly_path = self.settings.get_output_path('monthly_analysis.csv')

        hourly_df.to_csv(hourly_path, index=False)
        seasonal_df.to_csv(seasonal_path, index=False)
        monthly_df.to_csv(monthly_path, index=False)

        print(f"\nSalvo: {hourly_path}")
        print(f"Salvo: {seasonal_path}")
        print(f"Salvo: {monthly_path}")

"""
Carregamento e pré-processamento de dados.
"""
import pandas as pd
import numpy as np
from pathlib import Path
from typing import Tuple, Optional
from ..config.settings import Settings


class DataLoader:
    """Classe para carregar e pré-processar dados de voos."""

    def __init__(self):
        self.settings = Settings()

    def load_flights(self, sample_frac: Optional[float] = None) -> pd.DataFrame:
        """
        Carregar dados de voos.

        Args:
            sample_frac: Fração de amostragem (0-1). None = carregar todos os dados.

        Returns:
            DataFrame com dados de voos
        """
        print("\n" + "="*70)
        print("CARREGANDO DADOS DE VOOS")
        print("="*70)

        flights_path = self.settings.get_data_path(self.settings.FLIGHTS_FILE)

        print(f"Lendo arquivo: {flights_path}")
        df = pd.read_csv(flights_path)

        print(f"Total de voos carregados: {len(df):,}")

        if sample_frac and 0 < sample_frac < 1:
            df = df.sample(frac=sample_frac, random_state=self.settings.RANDOM_STATE)
            print(f"Amostra selecionada: {len(df):,} voos ({sample_frac*100:.1f}%)")

        # Converter data para datetime
        df['DATE'] = pd.to_datetime(df[['YEAR', 'MONTH', 'DAY']])

        print(f"Período: {df['DATE'].min()} a {df['DATE'].max()}")
        print(f"Colunas: {df.shape[1]}")

        return df

    def load_airports(self) -> pd.DataFrame:
        """
        Carregar dados de aeroportos.

        Returns:
            DataFrame com dados de aeroportos
        """
        print("\nCarregando dados de aeroportos...")

        airports_path = self.settings.get_data_path(self.settings.AIRPORTS_FILE)
        df = pd.read_csv(airports_path)

        print(f"Total de aeroportos: {len(df):,}")

        return df

    def load_airlines(self) -> pd.DataFrame:
        """
        Carregar dados de companhias aéreas.

        Returns:
            DataFrame com dados de companhias
        """
        print("\nCarregando dados de companhias aéreas...")

        airlines_path = self.settings.get_data_path(self.settings.AIRLINES_FILE)
        df = pd.read_csv(airlines_path)

        print(f"Total de companhias: {len(df):,}")

        return df

    def load_all(self, sample_frac: Optional[float] = None) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
        """
        Carregar todos os datasets.

        Args:
            sample_frac: Fração de amostragem para voos

        Returns:
            Tuple com (flights_df, airports_df, airlines_df)
        """
        flights_df = self.load_flights(sample_frac)
        airports_df = self.load_airports()
        airlines_df = self.load_airlines()

        return flights_df, airports_df, airlines_df

    @staticmethod
    def winsorize_delays(df: pd.DataFrame, percentile: int = 99) -> pd.DataFrame:
        """
        Aplicar winsorização em variáveis de atraso.

        Args:
            df: DataFrame com dados
            percentile: Percentil para winsorização

        Returns:
            DataFrame com atrasos winzorizados
        """
        df = df.copy()

        delay_columns = ['DEPARTURE_DELAY', 'ARRIVAL_DELAY']

        for col in delay_columns:
            if col in df.columns:
                upper_limit = df[col].quantile(percentile / 100)
                lower_limit = df[col].quantile((100 - percentile) / 100)

                df[col] = df[col].clip(lower=lower_limit, upper=upper_limit)

        return df

    @staticmethod
    def clean_data(df: pd.DataFrame) -> pd.DataFrame:
        """
        Limpeza básica de dados.

        Args:
            df: DataFrame para limpar

        Returns:
            DataFrame limpo
        """
        df = df.copy()

        # Remover valores nulos críticos
        critical_cols = ['ORIGIN_AIRPORT', 'DESTINATION_AIRPORT', 'AIRLINE']
        df = df.dropna(subset=critical_cols)

        # Preencher delays com 0 onde apropriado
        delay_cols = ['DEPARTURE_DELAY', 'ARRIVAL_DELAY', 'WEATHER_DELAY',
                     'AIR_SYSTEM_DELAY', 'SECURITY_DELAY', 'AIRLINE_DELAY',
                     'LATE_AIRCRAFT_DELAY']

        for col in delay_cols:
            if col in df.columns:
                df[col] = df[col].fillna(0)

        # Preencher cancelled/diverted com 0
        if 'CANCELLED' in df.columns:
            df['CANCELLED'] = df['CANCELLED'].fillna(0)
        if 'DIVERTED' in df.columns:
            df['DIVERTED'] = df['DIVERTED'].fillna(0)

        return df

    def prepare_data(self, sample_frac: Optional[float] = None,
                     winsorize: bool = True,
                     clean: bool = True) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
        """
        Carregar e preparar todos os dados.

        Args:
            sample_frac: Fração de amostragem
            winsorize: Aplicar winsorização
            clean: Aplicar limpeza

        Returns:
            Tuple com dados preparados
        """
        flights_df, airports_df, airlines_df = self.load_all(sample_frac)

        if clean:
            print("\nLimpando dados...")
            flights_df = self.clean_data(flights_df)

        if winsorize:
            print("\nAplicando winsorização...")
            flights_df = self.winsorize_delays(flights_df, self.settings.WINSORIZE_PERCENTILE)

        print("\n" + "="*70)
        print("DADOS PREPARADOS COM SUCESSO")
        print("="*70)

        return flights_df, airports_df, airlines_df

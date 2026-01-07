"""
Engenharia de features temporais e derivadas.
"""
import pandas as pd
import numpy as np
from typing import List
from ..config.settings import Settings


class FeatureEngineering:
    """Classe para criar features derivadas."""

    def __init__(self):
        self.settings = Settings()

    def add_temporal_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Adicionar features temporais ao DataFrame.

        Args:
            df: DataFrame com coluna DATE

        Returns:
            DataFrame com features adicionadas
        """
        print("\n" + "="*70)
        print("ENGENHARIA DE FEATURES TEMPORAIS")
        print("="*70)

        df = df.copy()

        # Garantir que DATE está em datetime
        if 'DATE' not in df.columns:
            df['DATE'] = pd.to_datetime(df[['YEAR', 'MONTH', 'DAY']])

        # Dia da semana
        df['DAY_OF_WEEK_NUM'] = df['DATE'].dt.dayofweek
        df['DAY_OF_WEEK_NAME'] = df['DATE'].dt.day_name()

        # Período do dia
        df['TIME_PERIOD'] = df['SCHEDULED_DEPARTURE'].apply(self._get_time_period)

        # Estação do ano
        df['SEASON'] = df['MONTH'].apply(self._get_season)

        # Flags booleanas
        df['IS_WEEKEND'] = df['DAY_OF_WEEK_NUM'].isin([5, 6]).astype(int)

        # Feriados
        holidays = pd.to_datetime(self.settings.HOLIDAYS)
        df['IS_HOLIDAY'] = df['DATE'].isin(holidays).astype(int)

        # Véspera de feriado
        holiday_eves = holidays - pd.Timedelta(days=1)
        df['IS_HOLIDAY_EVE'] = df['DATE'].isin(holiday_eves).astype(int)

        # Horário de pico (6-9h e 17-20h)
        df['SCHEDULED_HOUR'] = df['SCHEDULED_DEPARTURE'] // 100
        df['IS_PEAK_HOUR'] = df['SCHEDULED_HOUR'].apply(
            lambda h: 1 if (6 <= h <= 9) or (17 <= h <= 20) else 0
        )

        print(f"Features temporais adicionadas:")
        print(f"  - DAY_OF_WEEK_NUM, DAY_OF_WEEK_NAME")
        print(f"  - TIME_PERIOD (Madrugada, Manhã, Tarde, Noite)")
        print(f"  - SEASON (Inverno, Primavera, Verão, Outono)")
        print(f"  - IS_WEEKEND, IS_HOLIDAY, IS_HOLIDAY_EVE")
        print(f"  - SCHEDULED_HOUR, IS_PEAK_HOUR")

        return df

    @staticmethod
    def _get_time_period(scheduled_time: int) -> str:
        """Classificar período do dia."""
        hour = scheduled_time // 100

        if 0 <= hour < 6:
            return 'Madrugada'
        elif 6 <= hour < 12:
            return 'Manhã'
        elif 12 <= hour < 18:
            return 'Tarde'
        else:
            return 'Noite'

    @staticmethod
    def _get_season(month: int) -> str:
        """Determinar estação do ano (Hemisfério Norte)."""
        if month in [12, 1, 2]:
            return 'Inverno'
        elif month in [3, 4, 5]:
            return 'Primavera'
        elif month in [6, 7, 8]:
            return 'Verão'
        else:
            return 'Outono'

    def build_airport_features(self, flights_df: pd.DataFrame,
                               airports_df: pd.DataFrame) -> pd.DataFrame:
        """
        Construir features para clustering de aeroportos.

        Args:
            flights_df: DataFrame de voos
            airports_df: DataFrame de aeroportos

        Returns:
            DataFrame com features de aeroportos
        """
        print("\n" + "="*70)
        print("CONSTRUINDO FEATURES DE AEROPORTOS")
        print("="*70)

        # Converter códigos para string
        flights_df = flights_df.copy()
        flights_df['ORIGIN_AIRPORT'] = flights_df['ORIGIN_AIRPORT'].astype(str)
        flights_df['DESTINATION_AIRPORT'] = flights_df['DESTINATION_AIRPORT'].astype(str)

        # Estatísticas de origem
        origin_stats = flights_df.groupby('ORIGIN_AIRPORT').agg({
            'DEPARTURE_DELAY': ['mean', 'std', 'median'],
            'CANCELLED': 'mean',
            'DIVERTED': 'mean',
            'DISTANCE': 'mean',
            'AIRLINE': 'nunique'
        })

        # Estatísticas de destino
        dest_stats = flights_df.groupby('DESTINATION_AIRPORT').agg({
            'ARRIVAL_DELAY': ['mean', 'std', 'median']
        })

        # Flatten column names
        origin_stats.columns = ['_'.join(col).strip() for col in origin_stats.columns]
        dest_stats.columns = ['_'.join(col).strip() for col in dest_stats.columns]

        # Volumes
        origin_volume = flights_df.groupby('ORIGIN_AIRPORT').size()
        dest_volume = flights_df.groupby('DESTINATION_AIRPORT').size()

        # Todos os aeroportos
        all_airports = sorted(set(origin_stats.index.tolist() + dest_stats.index.tolist()))

        # DataFrame vazio
        airport_features = pd.DataFrame(index=all_airports)

        # Adicionar features
        airport_features['avg_departure_delay'] = origin_stats['DEPARTURE_DELAY_mean']
        airport_features['std_departure_delay'] = origin_stats['DEPARTURE_DELAY_std']
        airport_features['median_departure_delay'] = origin_stats['DEPARTURE_DELAY_median']
        airport_features['avg_arrival_delay'] = dest_stats['ARRIVAL_DELAY_mean']
        airport_features['std_arrival_delay'] = dest_stats['ARRIVAL_DELAY_std']
        airport_features['cancellation_rate_origin'] = origin_stats['CANCELLED_mean'] * 100
        airport_features['cancellation_rate_dest'] = dest_stats.get('CANCELLED_mean', 0) * 100
        airport_features['diversion_rate'] = origin_stats['DIVERTED_mean'] * 100
        airport_features['avg_distance'] = origin_stats['DISTANCE_mean']
        airport_features['num_airlines'] = origin_stats['AIRLINE_nunique']
        airport_features['origin_volume'] = origin_volume
        airport_features['dest_volume'] = dest_volume

        airport_features['total_volume'] = (
            airport_features['origin_volume'].fillna(0) +
            airport_features['dest_volume'].fillna(0)
        )

        # Variabilidade de atraso
        airport_features['delay_variability'] = (
            airport_features['std_departure_delay'] /
            (airport_features['avg_departure_delay'].abs() + 1)
        )

        # Eficiência operacional
        airport_features['operational_efficiency'] = (
            100 - airport_features['cancellation_rate_origin'] -
            airport_features['diversion_rate']
        )

        # Preencher NaNs
        airport_features = airport_features.fillna(airport_features.median())

        print(f"Features criadas para {len(airport_features)} aeroportos")
        print(f"Total de features: {len(airport_features.columns)}")

        return airport_features

    def build_route_features(self, flights_df: pd.DataFrame,
                            min_flights: int = 50) -> pd.DataFrame:
        """
        Construir features para clustering de rotas.

        Args:
            flights_df: DataFrame de voos
            min_flights: Mínimo de voos por rota

        Returns:
            DataFrame com features de rotas
        """
        print("\n" + "="*70)
        print("CONSTRUINDO FEATURES DE ROTAS")
        print("="*70)

        # Criar identificador de rota
        flights_df = flights_df.copy()
        flights_df['ROUTE'] = (
            flights_df['ORIGIN_AIRPORT'].astype(str) + '-' +
            flights_df['DESTINATION_AIRPORT'].astype(str)
        )

        # Filtrar rotas com volume mínimo
        route_counts = flights_df['ROUTE'].value_counts()
        valid_routes = route_counts[route_counts >= min_flights].index

        filtered_df = flights_df[flights_df['ROUTE'].isin(valid_routes)]

        print(f"Rotas com >{min_flights} voos: {len(valid_routes):,}")

        # Agregar estatísticas por rota
        route_features = filtered_df.groupby('ROUTE').agg({
            'DEPARTURE_DELAY': ['mean', 'std'],
            'ARRIVAL_DELAY': ['mean', 'std'],
            'CANCELLED': 'mean',
            'DISTANCE': 'mean',
            'AIRLINE': 'nunique',
            'FLIGHT_NUMBER': 'count'
        })

        route_features.columns = ['_'.join(col).strip() for col in route_features.columns]

        # Renomear colunas
        route_features = route_features.rename(columns={
            'DEPARTURE_DELAY_mean': 'avg_departure_delay',
            'DEPARTURE_DELAY_std': 'std_departure_delay',
            'ARRIVAL_DELAY_mean': 'avg_arrival_delay',
            'ARRIVAL_DELAY_std': 'std_arrival_delay',
            'CANCELLED_mean': 'cancellation_rate',
            'DISTANCE_mean': 'avg_distance',
            'AIRLINE_nunique': 'num_airlines',
            'FLIGHT_NUMBER_count': 'num_flights'
        })

        # Features derivadas
        route_features['delay_consistency'] = (
            route_features['std_departure_delay'] /
            (route_features['avg_departure_delay'].abs() + 1)
        )

        route_features['on_time_rate'] = (
            1 - route_features['cancellation_rate']
        ) * 100

        route_features['competition_level'] = route_features['num_airlines']

        print(f"Features criadas para {len(route_features)} rotas")

        return route_features

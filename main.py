#!/usr/bin/env python3
"""
Tech Challenge 3 - Análise Avançada de Voos
Análise não supervisionada completa de dados de voos dos EUA (2015)

Este é o ponto de entrada principal do projeto.
Executa todas as análises de forma modular e organizada.

Uso:
    python main.py [opções]

Opções:
    --all                Executar todas as análises (padrão)
    --airlines           Apenas clustering de companhias aéreas
    --airports           Apenas clustering de aeroportos
    --routes             Apenas clustering de rotas
    --anomalies          Apenas detecção de anomalias
    --temporal           Apenas análise temporal
    --sample FRAC        Usar amostra dos dados (ex: 0.1 para 10%)
    --help               Mostrar esta mensagem
"""

import sys
import argparse
from pathlib import Path
import warnings
warnings.filterwarnings('ignore')

# Adicionar src ao path
sys.path.insert(0, str(Path(__file__).parent))

from src.config.settings import Settings
from src.utils.data_loader import DataLoader
from src.utils.feature_engineering import FeatureEngineering
from src.analytics.airline_clustering import AirlineClustering
from src.analytics.airport_clustering import AirportClustering
from src.analytics.route_clustering import RouteClustering
from src.analytics.anomaly_detection import AnomalyDetection
from src.analytics.temporal_analysis import TemporalAnalysis
from src.visualization.charts import ChartGenerator
from src.visualization.maps import MapGenerator


def print_header():
    """Imprimir cabeçalho do projeto."""
    print("\n" + "="*80)
    print(" " * 15 + "TECH CHALLENGE 3 - ANÁLISE AVANÇADA DE VOOS")
    print(" " * 20 + "Análise Não Supervisionada - FIAP 2026")
    print("="*80)


def run_airline_clustering(flights_df, airlines_df):
    """Executar clustering de companhias aéreas."""
    print("\n" + "█"*80)
    print("█" + " "*78 + "█")
    print("█" + " "*20 + "CLUSTERING DE COMPANHIAS AÉREAS" + " "*27 + "█")
    print("█" + " "*78 + "█")
    print("█"*80)

    analyzer = AirlineClustering()

    # Construir features
    airline_features = analyzer.build_features(flights_df, airlines_df)

    # Clustering
    labels, silhouette = analyzer.perform_clustering()

    # Analisar clusters
    cluster_profiles = analyzer.analyze_clusters(labels)

    # Salvar
    analyzer.save_results()

    return analyzer, cluster_profiles


def run_airport_clustering(flights_df, airports_df, feature_eng):
    """Executar clustering de aeroportos."""
    print("\n" + "█"*80)
    print("█" + " "*78 + "█")
    print("█" + " "*24 + "CLUSTERING DE AEROPORTOS" + " "*31 + "█")
    print("█" + " "*78 + "█")
    print("█"*80)

    # Construir features
    airport_features = feature_eng.build_airport_features(flights_df, airports_df)

    # Clustering
    analyzer = AirportClustering()
    labels, silhouette = analyzer.perform_clustering(airport_features)

    # Salvar
    analyzer.save_results()

    # Criar mapa
    map_gen = MapGenerator()
    map_gen.create_airport_cluster_map(analyzer.airport_features, airports_df)

    return analyzer


def run_route_clustering(flights_df, airports_df, feature_eng):
    """Executar clustering de rotas."""
    print("\n" + "█"*80)
    print("█" + " "*78 + "█")
    print("█" + " "*27 + "CLUSTERING DE ROTAS" + " "*34 + "█")
    print("█" + " "*78 + "█")
    print("█"*80)

    # Construir features
    route_features = feature_eng.build_route_features(flights_df)

    # Clustering
    analyzer = RouteClustering()
    labels, silhouette = analyzer.perform_clustering(route_features)

    # Salvar
    analyzer.save_results()

    # Criar mapa de rotas
    if analyzer.route_features is not None:
        map_gen = MapGenerator()
        map_gen.create_route_map(analyzer.route_features, airports_df)

    return analyzer


def run_anomaly_detection(flights_df):
    """Executar detecção de anomalias."""
    print("\n" + "█"*80)
    print("█" + " "*78 + "█")
    print("█" + " "*25 + "DETECÇÃO DE ANOMALIAS" + " "*34 + "█")
    print("█" + " "*78 + "█")
    print("█"*80)

    analyzer = AnomalyDetection()

    # Detectar anomalias
    anomaly_df = analyzer.detect_anomalies(flights_df)

    # Salvar
    analyzer.save_results(anomaly_df)

    # Criar dashboard
    chart_gen = ChartGenerator()
    chart_gen.create_anomaly_dashboard(anomaly_df)

    return analyzer, anomaly_df


def run_temporal_analysis(flights_df, feature_eng):
    """Executar análise temporal."""
    print("\n" + "█"*80)
    print("█" + " "*78 + "█")
    print("█" + " "*27 + "ANÁLISE TEMPORAL" + " "*36 + "█")
    print("█" + " "*78 + "█")
    print("█"*80)

    # Adicionar features temporais
    flights_df = feature_eng.add_temporal_features(flights_df)

    analyzer = TemporalAnalysis()

    # Análises
    hourly_df = analyzer.analyze_hourly_patterns(flights_df)
    seasonal_df = analyzer.analyze_seasonal_patterns(flights_df)
    monthly_df = analyzer.analyze_monthly_patterns(flights_df)

    # Salvar
    analyzer.save_results(hourly_df, seasonal_df, monthly_df)

    # Criar heatmap
    chart_gen = ChartGenerator()
    chart_gen.create_temporal_heatmap(flights_df)

    return analyzer, flights_df


def main():
    """Função principal."""
    # Parser de argumentos
    parser = argparse.ArgumentParser(
        description='Tech Challenge 3 - Análise Avançada de Voos',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__
    )

    parser.add_argument('--all', action='store_true', default=True,
                       help='Executar todas as análises (padrão)')
    parser.add_argument('--airlines', action='store_true',
                       help='Apenas clustering de companhias aéreas')
    parser.add_argument('--airports', action='store_true',
                       help='Apenas clustering de aeroportos')
    parser.add_argument('--routes', action='store_true',
                       help='Apenas clustering de rotas')
    parser.add_argument('--anomalies', action='store_true',
                       help='Apenas detecção de anomalias')
    parser.add_argument('--temporal', action='store_true',
                       help='Apenas análise temporal')
    parser.add_argument('--sample', type=float, default=None,
                       help='Fração de amostragem (0-1)')

    args = parser.parse_args()

    # Determinar quais análises executar
    run_all = not any([args.airlines, args.airports, args.routes,
                      args.anomalies, args.temporal])

    # Cabeçalho
    print_header()

    # Criar diretórios
    settings = Settings()
    settings.create_directories()

    # Carregar dados
    print("\n" + "▼"*80)
    loader = DataLoader()
    flights_df, airports_df, airlines_df = loader.prepare_data(
        sample_frac=args.sample,
        winsorize=True,
        clean=True
    )
    print("▲"*80)

    # Feature engineering
    feature_eng = FeatureEngineering()

    # Executar análises
    results = {}

    if run_all or args.airlines:
        results['airlines'] = run_airline_clustering(flights_df, airlines_df)

    if run_all or args.airports:
        results['airports'] = run_airport_clustering(flights_df, airports_df, feature_eng)

    if run_all or args.routes:
        results['routes'] = run_route_clustering(flights_df, airports_df, feature_eng)

    if run_all or args.anomalies:
        results['anomalies'] = run_anomaly_detection(flights_df)

    if run_all or args.temporal:
        results['temporal'] = run_temporal_analysis(flights_df, feature_eng)

    # Resumo final
    print("\n" + "="*80)
    print(" " * 30 + "ANÁLISE CONCLUÍDA!")
    print("="*80)
    print("\n✅ Resultados salvos em:")
    print(f"   - {settings.OUTPUT_DIR}")
    print("\n📊 Para visualizar:")
    print("   streamlit run dashboard_streamlit.py")
    print("\n" + "="*80 + "\n")

    return results


if __name__ == '__main__':
    main()

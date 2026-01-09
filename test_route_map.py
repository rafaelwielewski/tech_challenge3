#!/usr/bin/env python3
"""
Script de teste para gerar apenas o mapa de rotas.
"""
import pandas as pd
from pathlib import Path
from src.visualization.maps import MapGenerator
from src.utils.data_loader import DataLoader

def main():
    print("="*80)
    print("TESTE: Geração de Mapa de Rotas")
    print("="*80)

    # Carregar dados
    print("\nCarregando dados...")
    loader = DataLoader()

    # Carregar aeroportos
    airports_path = Path("data/raw/airports.csv")
    airports_df = pd.read_csv(airports_path)
    print(f"✓ Aeroportos carregados: {len(airports_df)}")

    # Carregar rotas do clustering
    routes_path = Path("outputs/route_clusters.csv")
    if not routes_path.exists():
        print("\n❌ Arquivo de rotas não encontrado!")
        print("   Execute primeiro: python main.py --routes")
        return

    route_clusters = pd.read_csv(routes_path)
    print(f"✓ Rotas carregadas: {len(route_clusters)}")

    # Gerar mapa
    print("\nGerando mapa de rotas...")
    map_gen = MapGenerator()
    map_gen.create_route_map(route_clusters, airports_df, max_routes=500)

    print("\n" + "="*80)
    print("✅ MAPA GERADO COM SUCESSO!")
    print("="*80)
    print("\nPara visualizar:")
    print("1. Abra o arquivo: outputs/route_map.html")
    print("2. Ou execute: streamlit run dashboard_streamlit.py")
    print("="*80 + "\n")

if __name__ == '__main__':
    main()

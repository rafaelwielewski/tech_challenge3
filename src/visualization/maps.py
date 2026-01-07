"""
Geração de mapas geográficos.
"""
import pandas as pd
import numpy as np
import folium
from ..config.settings import Settings


class MapGenerator:
    """Gerador de mapas interativos."""

    def __init__(self):
        self.settings = Settings()

    def create_airport_cluster_map(self, airport_features: pd.DataFrame,
                                   airports_df: pd.DataFrame):
        """
        Criar mapa de clusters de aeroportos.

        Args:
            airport_features: DataFrame com features e clusters
            airports_df: DataFrame com informações dos aeroportos
        """
        print("\nCriando mapa de clusters de aeroportos...")

        # Merge com coordenadas
        airport_map_data = airport_features.join(
            airports_df.set_index('IATA_CODE')[['AIRPORT', 'CITY', 'STATE',
                                                 'LATITUDE', 'LONGITUDE']],
            how='inner'
        )

        # Filtrar coordenadas válidas
        airport_map_data = airport_map_data.dropna(subset=['LATITUDE', 'LONGITUDE'])

        if len(airport_map_data) == 0:
            print("  Aviso: Nenhum aeroporto com coordenadas válidas")
            return

        # Centro do mapa
        center_lat = airport_map_data['LATITUDE'].mean()
        center_lon = airport_map_data['LONGITUDE'].mean()

        # Criar mapa
        m = folium.Map(
            location=[center_lat, center_lon],
            zoom_start=self.settings.MAP_ZOOM
        )

        # Cores por cluster
        colors = ['red', 'blue', 'green', 'purple', 'orange']

        for cluster in sorted(airport_map_data['cluster'].unique()):
            cluster_data = airport_map_data[airport_map_data['cluster'] == cluster]

            for _, row in cluster_data.iterrows():
                if pd.notna(row['LATITUDE']) and pd.notna(row['LONGITUDE']):
                    # Tamanho baseado no volume
                    radius = np.log10(row['total_volume'] + 1) * 2

                    folium.CircleMarker(
                        location=[row['LATITUDE'], row['LONGITUDE']],
                        radius=radius,
                        popup=f"<b>{row.get('AIRPORT', 'Unknown')}</b><br>"
                              f"{row.get('CITY', 'Unknown')}, {row.get('STATE', 'Unknown')}<br>"
                              f"Cluster: {cluster}<br>"
                              f"Voos: {int(row['total_volume']):,}<br>"
                              f"Atraso Médio: {row['avg_departure_delay']:.1f} min",
                        color=colors[int(cluster) % len(colors)],
                        fill=True,
                        fillColor=colors[int(cluster) % len(colors)],
                        fillOpacity=0.6
                    ).add_to(m)

        # Salvar
        output_path = self.settings.get_output_path('airport_clusters_map.html')
        m.save(output_path)
        print(f"Salvo: {output_path}")

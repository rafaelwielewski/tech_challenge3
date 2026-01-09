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

    def create_route_map(self, route_clusters: pd.DataFrame,
                        airports_df: pd.DataFrame,
                        max_routes: int = 500):
        """
        Criar mapa de rotas com trajetos entre aeroportos.

        Args:
            route_clusters: DataFrame com clusters de rotas
            airports_df: DataFrame com informações dos aeroportos
            max_routes: Número máximo de rotas a exibir (para performance)
        """
        print("\nCriando mapa de rotas...")

        # Fazer uma cópia e resetar o índice para ter ROUTE como coluna
        route_clusters = route_clusters.copy()
        if route_clusters.index.name == 'ROUTE' or 'ROUTE' not in route_clusters.columns:
            route_clusters = route_clusters.reset_index()

        # Preparar dados de aeroportos
        airports_dict = airports_df.set_index('IATA_CODE')[['AIRPORT', 'CITY',
                                                             'STATE', 'LATITUDE',
                                                             'LONGITUDE']].to_dict('index')

        # Separar origem e destino
        route_clusters['ORIGIN'] = route_clusters['ROUTE'].str.split('-').str[0]
        route_clusters['DEST'] = route_clusters['ROUTE'].str.split('-').str[1]

        # Filtrar rotas com coordenadas válidas
        valid_routes = []
        for _, row in route_clusters.iterrows():
            origin_code = row['ORIGIN']
            dest_code = row['DEST']

            if origin_code in airports_dict and dest_code in airports_dict:
                origin = airports_dict[origin_code]
                dest = airports_dict[dest_code]

                if (pd.notna(origin.get('LATITUDE')) and
                    pd.notna(origin.get('LONGITUDE')) and
                    pd.notna(dest.get('LATITUDE')) and
                    pd.notna(dest.get('LONGITUDE'))):
                    valid_routes.append({
                        'route': row['ROUTE'],
                        'origin_lat': origin['LATITUDE'],
                        'origin_lon': origin['LONGITUDE'],
                        'origin_name': origin['AIRPORT'],
                        'origin_city': origin['CITY'],
                        'dest_lat': dest['LATITUDE'],
                        'dest_lon': dest['LONGITUDE'],
                        'dest_name': dest['AIRPORT'],
                        'dest_city': dest['CITY'],
                        'cluster': row['cluster'],
                        'num_flights': row['num_flights'],
                        'avg_delay': row['avg_departure_delay'],
                        'distance': row['avg_distance']
                    })

        if len(valid_routes) == 0:
            print("  Aviso: Nenhuma rota com coordenadas válidas")
            return

        # Ordenar por número de voos e pegar top N
        valid_routes = sorted(valid_routes, key=lambda x: x['num_flights'], reverse=True)
        valid_routes = valid_routes[:max_routes]

        print(f"  Exibindo {len(valid_routes)} rotas")

        # Centro do mapa (EUA)
        m = folium.Map(
            location=[39.8283, -98.5795],  # Centro dos EUA
            zoom_start=4
        )

        # Cores por cluster
        cluster_colors = {
            0: '#FF4444',  # Vermelho
            1: '#4444FF',  # Azul
            2: '#44FF44',  # Verde
            3: '#FF44FF',  # Magenta
            4: '#FFAA44',  # Laranja
        }

        # Desenhar rotas
        for route in valid_routes:
            cluster = int(route['cluster'])
            color = cluster_colors.get(cluster, '#888888')

            # Espessura baseada no volume de voos (logarítmica)
            weight = np.log10(route['num_flights'] + 1) * 0.8
            weight = max(0.5, min(weight, 5))  # Limitar entre 0.5 e 5

            # Opacidade baseada no atraso (menor atraso = mais opaco)
            opacity = max(0.3, min(0.8, 1 - (route['avg_delay'] / 100)))

            # Linha da rota
            folium.PolyLine(
                locations=[
                    [route['origin_lat'], route['origin_lon']],
                    [route['dest_lat'], route['dest_lon']]
                ],
                color=color,
                weight=weight,
                opacity=opacity,
                popup=f"<b>{route['route']}</b><br>"
                      f"{route['origin_city']} → {route['dest_city']}<br>"
                      f"Cluster: {cluster}<br>"
                      f"Voos: {int(route['num_flights']):,}<br>"
                      f"Distância: {int(route['distance'])} mi<br>"
                      f"Atraso Médio: {route['avg_delay']:.1f} min"
            ).add_to(m)

        # Adicionar aeroportos como marcadores
        airports_in_routes = set()
        for route in valid_routes:
            airports_in_routes.add((route['origin_lat'], route['origin_lon'],
                                   route['origin_name'], route['origin_city']))
            airports_in_routes.add((route['dest_lat'], route['dest_lon'],
                                   route['dest_name'], route['dest_city']))

        for lat, lon, name, city in airports_in_routes:
            folium.CircleMarker(
                location=[lat, lon],
                radius=3,
                popup=f"<b>{name}</b><br>{city}",
                color='black',
                fill=True,
                fillColor='white',
                fillOpacity=0.8,
                weight=1
            ).add_to(m)

        # Adicionar legenda
        legend_html = '''
        <div style="position: fixed;
                    bottom: 50px; left: 50px; width: 250px; height: 180px;
                    background-color: white; border:2px solid grey; z-index:9999;
                    font-size:14px; padding: 10px">
            <p style="margin-bottom: 10px;"><b>Clusters de Rotas</b></p>
        '''

        for cluster, color in cluster_colors.items():
            legend_html += f'<p><span style="color:{color}">━━━</span> Cluster {cluster}</p>'

        legend_html += '''
            <p style="margin-top: 10px; font-size: 11px;">
            <b>Espessura:</b> Volume de voos<br>
            <b>Opacidade:</b> Pontualidade
            </p>
        </div>
        '''
        m.get_root().html.add_child(folium.Element(legend_html))

        # Salvar
        output_path = self.settings.get_output_path('route_map.html')
        m.save(output_path)
        print(f"Salvo: {output_path}")

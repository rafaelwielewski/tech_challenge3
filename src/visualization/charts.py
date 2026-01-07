"""
Geração de gráficos e visualizações.
"""
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path
from ..config.settings import Settings


class ChartGenerator:
    """Gerador de gráficos interativos."""

    def __init__(self):
        self.settings = Settings()

    def create_anomaly_dashboard(self, anomaly_df: pd.DataFrame):
        """Criar dashboard de anomalias."""
        print("\nCriando dashboard de anomalias...")

        from plotly.subplots import make_subplots

        fig = make_subplots(
            rows=2, cols=2,
            subplot_titles=(
                'Comparação Normal vs Anômalo',
                'Distribuição por Período',
                'Anomalias por Método',
                'Atrasos vs Distância'
            )
        )

        # Chart 1: Box plot normal vs anômalo
        for anomaly_type in [0, 1]:
            data = anomaly_df[anomaly_df['anomaly_iso'] == anomaly_type]
            fig.add_trace(
                go.Box(y=data['DEPARTURE_DELAY'],
                      name='Anômalo' if anomaly_type == 1 else 'Normal'),
                row=1, col=1
            )

        # Chart 2: Distribuição por período
        if 'TIME_PERIOD' in anomaly_df.columns:
            period_counts = anomaly_df.groupby('TIME_PERIOD')['anomaly_iso'].sum()
            fig.add_trace(
                go.Bar(x=period_counts.index, y=period_counts.values,
                      name='Anomalias por Período'),
                row=1, col=2
            )

        # Chart 3: Comparação de métodos
        methods_data = pd.DataFrame({
            'Método': ['Isolation Forest', 'LOF', 'Consenso'],
            'Anomalias': [
                anomaly_df['anomaly_iso'].sum(),
                anomaly_df['anomaly_lof'].sum(),
                anomaly_df['anomaly_consensus'].sum()
            ]
        })
        fig.add_trace(
            go.Bar(x=methods_data['Método'], y=methods_data['Anomalias'],
                  name='Comparação de Métodos'),
            row=2, col=1
        )

        # Chart 4: Scatter atrasos vs distância
        fig.add_trace(
            go.Scatter(
                x=anomaly_df['DISTANCE'],
                y=anomaly_df['DEPARTURE_DELAY'],
                mode='markers',
                marker=dict(
                    color=anomaly_df['anomaly_iso'],
                    colorscale='Viridis',
                    size=5
                ),
                name='Voos'
            ),
            row=2, col=2
        )

        fig.update_layout(height=800, showlegend=True,
                         title_text="Dashboard de Detecção de Anomalias")

        output_path = self.settings.get_output_path('anomaly_dashboard.html')
        fig.write_html(output_path)
        print(f"Salvo: {output_path}")

    def create_temporal_heatmap(self, flights_df: pd.DataFrame):
        """Criar heatmap temporal."""
        print("\nCriando heatmap temporal...")

        # Garantir que temos as colunas necessárias
        if 'SCHEDULED_HOUR' not in flights_df.columns:
            flights_df['SCHEDULED_HOUR'] = flights_df['SCHEDULED_DEPARTURE'] // 100

        if 'DAY_OF_WEEK_NUM' not in flights_df.columns:
            if 'DATE' in flights_df.columns:
                flights_df['DAY_OF_WEEK_NUM'] = pd.to_datetime(flights_df['DATE']).dt.dayofweek
            else:
                print("  Aviso: Coluna DATE não encontrada, pulando heatmap")
                return

        # Criar pivot
        heatmap_data = flights_df.pivot_table(
            values='DEPARTURE_DELAY',
            index='DAY_OF_WEEK_NUM',
            columns='SCHEDULED_HOUR',
            aggfunc='mean'
        )

        # Nomes dos dias
        day_names = ['Segunda', 'Terça', 'Quarta', 'Quinta', 'Sexta', 'Sábado', 'Domingo']
        heatmap_data.index = [day_names[i] if i < len(day_names) else f'Dia {i}'
                             for i in heatmap_data.index]

        # Criar heatmap
        fig = go.Figure(data=go.Heatmap(
            z=heatmap_data.values,
            x=heatmap_data.columns,
            y=heatmap_data.index,
            colorscale='RdYlGn_r',
            text=np.round(heatmap_data.values, 1),
            texttemplate='%{text}',
            textfont={"size": 8},
            colorbar=dict(title="Atraso Médio (min)")
        ))

        fig.update_layout(
            title='Padrão de Atrasos: Hora × Dia da Semana',
            xaxis_title='Hora do Dia',
            yaxis_title='Dia da Semana',
            height=500,
            width=1200
        )

        output_path = self.settings.get_output_path('temporal_heatmap.html')
        fig.write_html(output_path)
        print(f"Salvo: {output_path}")

# 🏗️ Arquitetura do Projeto

Documentação detalhada da arquitetura modular do Tech Challenge 3.

---

## 📐 Visão Geral da Arquitetura

O projeto foi refatorado para seguir uma **arquitetura modular** baseada em princípios de **separação de responsabilidades** e **clean code**.

### Princípios Arquiteturais

1. **Modularidade**: Cada módulo tem uma responsabilidade específica
2. **Reutilização**: Componentes podem ser usados independentemente
3. **Configuração Centralizada**: Todas as configurações em um único local
4. **Testabilidade**: Módulos independentes facilitam testes
5. **Manutenibilidade**: Código organizado e documentado

---

## 📦 Estrutura de Pacotes

```
src/
├── config/         # Configurações globais
├── utils/          # Utilitários e helpers
├── analytics/      # Módulos de análise
└── visualization/  # Geração de visualizações
```

---

## 🔧 Módulo: config

**Localização**: `src/config/`

### `settings.py`

Configurações centralizadas do projeto.

**Classe Principal**: `Settings`

**Responsabilidades**:
- Definir caminhos de diretórios
- Configurar parâmetros de algoritmos
- Gerenciar constantes globais
- Criar diretórios necessários

**Principais Configurações**:
```python
# Clustering
N_CLUSTERS_AIRLINES = 4
N_CLUSTERS_AIRPORTS = 3
N_CLUSTERS_ROUTES = 3

# Amostragem
ANOMALY_SAMPLE_SIZE = 100_000

# Detecção de Anomalias
ISOLATION_FOREST_CONTAMINATION = 0.05
LOF_CONTAMINATION = 0.05

# Feriados
HOLIDAYS = ['2015-01-01', '2015-12-25', ...]
```

**Uso**:
```python
from src.config.settings import Settings

settings = Settings()
settings.create_directories()
output_path = settings.get_output_path('results.csv')
```

---

## 🛠️ Módulo: utils

**Localização**: `src/utils/`

### `data_loader.py`

Carregamento e pré-processamento de dados.

**Classe Principal**: `DataLoader`

**Métodos**:
- `load_flights(sample_frac)` - Carregar dados de voos
- `load_airports()` - Carregar dados de aeroportos
- `load_airlines()` - Carregar dados de companhias
- `load_all()` - Carregar todos os datasets
- `clean_data(df)` - Limpeza básica
- `winsorize_delays(df)` - Tratar outliers
- `prepare_data()` - Pipeline completo

**Exemplo**:
```python
from src.utils.data_loader import DataLoader

loader = DataLoader()
flights_df, airports_df, airlines_df = loader.prepare_data(
    sample_frac=0.1,  # 10% dos dados
    winsorize=True,
    clean=True
)
```

### `feature_engineering.py`

Engenharia de features temporais e derivadas.

**Classe Principal**: `FeatureEngineering`

**Métodos**:
- `add_temporal_features(df)` - Adicionar features temporais
- `build_airport_features(flights_df, airports_df)` - Features de aeroportos
- `build_route_features(flights_df)` - Features de rotas

**Features Temporais Criadas**:
- `TIME_PERIOD` - Madrugada, Manhã, Tarde, Noite
- `SEASON` - Inverno, Primavera, Verão, Outono
- `IS_WEEKEND` - Flag de fim de semana
- `IS_HOLIDAY` - Flag de feriado
- `IS_HOLIDAY_EVE` - Flag de véspera de feriado
- `IS_PEAK_HOUR` - Flag de horário de pico

**Exemplo**:
```python
from src.utils.feature_engineering import FeatureEngineering

fe = FeatureEngineering()
flights_df = fe.add_temporal_features(flights_df)
airport_features = fe.build_airport_features(flights_df, airports_df)
```

---

## 📈 Módulo: analytics

**Localização**: `src/analytics/`

### `airline_clustering.py`

Clustering de companhias aéreas.

**Classe Principal**: `AirlineClustering`

**Pipeline**:
1. `build_features()` - Construir matriz de features
2. `perform_clustering()` - Executar K-Means
3. `analyze_clusters()` - Analisar perfis
4. `save_results()` - Salvar resultados

**Exemplo**:
```python
from src.analytics.airline_clustering import AirlineClustering

analyzer = AirlineClustering()
airline_features = analyzer.build_features(flights_df, airlines_df)
labels, silhouette = analyzer.perform_clustering()
profiles = analyzer.analyze_clusters(labels)
analyzer.save_results()
```

### `airport_clustering.py`

Clustering de aeroportos.

**Classe Principal**: `AirportClustering`

**Métodos**:
- `perform_clustering(airport_features)` - K-Means
- `save_results()` - Salvar

### `route_clustering.py`

Clustering de rotas.

**Classe Principal**: `RouteClustering`

Similar ao airport_clustering.

### `anomaly_detection.py`

Detecção de anomalias.

**Classe Principal**: `AnomalyDetection`

**Algoritmos**:
- Isolation Forest
- Local Outlier Factor (LOF)

**Métodos**:
- `detect_anomalies(flights_df)` - Detectar anomalias
- `save_results()` - Salvar

**Exemplo**:
```python
from src.analytics.anomaly_detection import AnomalyDetection

detector = AnomalyDetection()
anomaly_df = detector.detect_anomalies(flights_df, sample_size=100_000)
detector.save_results(anomaly_df)
```

### `temporal_analysis.py`

Análise temporal de padrões.

**Classe Principal**: `TemporalAnalysis`

**Métodos**:
- `analyze_hourly_patterns()` - Análise por hora
- `analyze_seasonal_patterns()` - Análise sazonal
- `analyze_monthly_patterns()` - Análise mensal
- `save_results()` - Salvar todas as análises

**Exemplo**:
```python
from src.analytics.temporal_analysis import TemporalAnalysis

analyzer = TemporalAnalysis()
hourly_df = analyzer.analyze_hourly_patterns(flights_df)
seasonal_df = analyzer.analyze_seasonal_patterns(flights_df)
monthly_df = analyzer.analyze_monthly_patterns(flights_df)
analyzer.save_results(hourly_df, seasonal_df, monthly_df)
```

---

## 🎨 Módulo: visualization

**Localização**: `src/visualization/`

### `charts.py`

Geração de gráficos interativos.

**Classe Principal**: `ChartGenerator`

**Métodos**:
- `create_anomaly_dashboard(anomaly_df)` - Dashboard de anomalias
- `create_temporal_heatmap(flights_df)` - Heatmap temporal

**Tecnologias**:
- Plotly (gráficos interativos)

### `maps.py`

Geração de mapas geográficos.

**Classe Principal**: `MapGenerator`

**Métodos**:
- `create_airport_cluster_map(airport_features, airports_df)` - Mapa de clusters

**Tecnologias**:
- Folium (mapas interativos)

**Exemplo**:
```python
from src.visualization.maps import MapGenerator

map_gen = MapGenerator()
map_gen.create_airport_cluster_map(airport_features, airports_df)
# Salva em: outputs_advanced/airport_clusters_map.html
```

---

## 🚀 Arquivo Principal: main.py

O `main.py` orquestra todas as análises.

### Fluxo de Execução

```
1. Carregar configurações (Settings)
2. Criar diretórios necessários
3. Carregar e preparar dados (DataLoader)
4. Executar análises selecionadas:
   - Clustering de companhias
   - Clustering de aeroportos
   - Clustering de rotas
   - Detecção de anomalias
   - Análise temporal
5. Gerar visualizações
6. Salvar resultados
```

### Argumentos de Linha de Comando

```bash
python main.py [opções]

Opções:
  --all          Todas as análises (padrão)
  --airlines     Apenas companhias aéreas
  --airports     Apenas aeroportos
  --routes       Apenas rotas
  --anomalies    Apenas anomalias
  --temporal     Apenas análise temporal
  --sample 0.1   Usar 10% dos dados
```

### Funções Principais

```python
def run_airline_clustering(flights_df, airlines_df)
def run_airport_clustering(flights_df, airports_df, feature_eng)
def run_route_clustering(flights_df, feature_eng)
def run_anomaly_detection(flights_df)
def run_temporal_analysis(flights_df, feature_eng)
def main()
```

---

## 🔄 Fluxo de Dados

```
┌─────────────────┐
│  data/raw/      │
│  - flights.csv  │
│  - airports.csv │
│  - airlines.csv │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  DataLoader     │
│  - load_all()   │
│  - clean_data() │
│  - winsorize()  │
└────────┬────────┘
         │
         ▼
┌──────────────────────┐
│  FeatureEngineering  │
│  - temporal_features │
│  - airport_features  │
│  - route_features    │
└────────┬─────────────┘
         │
         ├─────────────────────┬──────────────────┬─────────────┐
         ▼                     ▼                  ▼             ▼
┌─────────────────┐  ┌──────────────┐  ┌─────────────┐  ┌──────────────┐
│ AirlineClustering│  │AirportCluster│  │RouteCluster │  │AnomalyDetect │
└────────┬────────┘  └──────┬───────┘  └──────┬──────┘  └──────┬───────┘
         │                  │                 │                 │
         └──────────────────┴─────────────────┴─────────────────┘
                            │
                            ▼
                  ┌──────────────────┐
                  │  Visualization   │
                  │  - Charts        │
                  │  - Maps          │
                  └────────┬─────────┘
                           │
                           ▼
                  ┌──────────────────┐
                  │  outputs/        │
                  │  outputs_advanced│
                  └──────────────────┘
```

---

## 🎯 Vantagens da Nova Arquitetura

### 1. **Modularidade**
- Cada análise é independente
- Pode executar análises específicas
- Fácil adicionar novas análises

### 2. **Manutenibilidade**
- Código organizado por responsabilidade
- Fácil localizar e corrigir bugs
- Documentação clara

### 3. **Reutilização**
- Mesmas classes podem ser usadas em diferentes contextos
- DataLoader reutilizável em outros projetos
- FeatureEngineering modular

### 4. **Testabilidade**
- Módulos independentes
- Fácil criar testes unitários
- Mocking simplificado

### 5. **Configuração Centralizada**
- Todos os parâmetros em um lugar
- Fácil ajustar configurações
- Experimentos reprodutíveis

### 6. **Escalabilidade**
- Fácil adicionar novos módulos
- Pode processar em paralelo
- Suporta amostragem para testes rápidos

---

## 🔌 Extensibilidade

### Adicionar Nova Análise

1. Criar novo arquivo em `src/analytics/`
2. Implementar classe com métodos padrão
3. Adicionar função no `main.py`
4. Atualizar documentação

**Exemplo**:
```python
# src/analytics/nova_analise.py
from ..config.settings import Settings

class NovaAnalise:
    def __init__(self):
        self.settings = Settings()

    def perform_analysis(self, data):
        # Implementar lógica
        pass

    def save_results(self):
        # Salvar resultados
        pass
```

### Adicionar Nova Visualização

1. Adicionar método em `ChartGenerator` ou `MapGenerator`
2. Chamar no fluxo apropriado do `main.py`

---

## 📊 Comparação: Antes vs Depois

| Aspecto | Antes | Depois |
|---------|-------|--------|
| **Arquivos** | 2 scripts monolíticos | Módulos organizados |
| **Linhas/Arquivo** | ~1000+ linhas | ~200-300 linhas |
| **Reutilização** | Difícil | Fácil |
| **Testes** | Complicado | Simples |
| **Manutenção** | Difícil | Fácil |
| **Configuração** | Espalhada | Centralizada |
| **Execução** | Tudo ou nada | Modular |

---

## 🎓 Conclusão

A nova arquitetura oferece:

- ✅ Código mais limpo e organizado
- ✅ Fácil manutenção e extensão
- ✅ Reutilização de componentes
- ✅ Melhor testabilidade
- ✅ Configuração centralizada
- ✅ Execução flexível

**Pronto para produção e apresentação!** 🚀

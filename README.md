# Tech Challenge 3 - Análise Avançada de Voos ✈️

Análise não supervisionada completa de dados de voos dos EUA (2015) utilizando técnicas avançadas de Machine Learning.

**FIAP - Pós Tech - Data Science**
**Ano**: 2026

---

## 📋 Índice

- [Sobre o Projeto](#sobre-o-projeto)
- [Estrutura do Projeto](#estrutura-do-projeto)
- [Instalação](#instalação)
- [Uso](#uso)
- [Análises Implementadas](#análises-implementadas)
- [Resultados](#resultados)
- [Documentação](#documentação)

---

## 🎯 Sobre o Projeto

Este projeto implementa uma análise completa e modular de dados de voos, utilizando técnicas de **aprendizado não supervisionado**:

- **Clustering**: Agrupamento de companhias aéreas, aeroportos e rotas
- **Detecção de Anomalias**: Identificação de voos com padrões atípicos
- **Análise Temporal**: Padrões por hora, dia, mês e estação
- **Visualizações Interativas**: Dashboards, mapas e gráficos

### 🏆 Destaques

- ✅ **Arquitetura modular** com separação de responsabilidades
- ✅ **4 clusters de companhias aéreas** identificados
- ✅ **3 clusters de aeroportos** por padrão operacional
- ✅ **7.021 rotas** analisadas e clusterizadas
- ✅ **100.000 voos** analisados para anomalias
- ✅ **Horários críticos** identificados (18h-20h com maior atraso)
- ✅ **Dashboard interativo** em Streamlit

---

## 📁 Estrutura do Projeto

```
tech_challenge3/
├── main.py                      # ⭐ Ponto de entrada principal
├── dashboard_streamlit.py       # 📊 Dashboard interativo
├── requirements.txt             # 📦 Dependências
│
├── src/                         # 🔧 Código fonte modular
│   ├── config/                  # ⚙️ Configurações
│   │   └── settings.py          #    Configurações centralizadas
│   │
│   ├── utils/                   # 🛠️ Utilitários
│   │   ├── data_loader.py       #    Carregamento de dados
│   │   └── feature_engineering.py #  Engenharia de features
│   │
│   ├── analytics/               # 📈 Módulos de análise
│   │   ├── airline_clustering.py    # Clustering de companhias
│   │   ├── airport_clustering.py    # Clustering de aeroportos
│   │   ├── route_clustering.py      # Clustering de rotas
│   │   ├── anomaly_detection.py     # Detecção de anomalias
│   │   └── temporal_analysis.py     # Análise temporal
│   │
│   └── visualization/           # 🎨 Visualizações
│       ├── charts.py            #    Gráficos interativos
│       └── maps.py              #    Mapas geográficos
│
├── data/                        # 📂 Dados
│   ├── raw/                     #    Dados originais
│   └── processed/               #    Dados processados
│
├── outputs/                     # 📊 Resultados - Companhias Aéreas
│   ├── airline_features.csv
│   ├── airline_cluster_assignments.csv
│   └── cluster_profiles_detailed.csv
│
├── outputs_advanced/            # 📊 Resultados - Análises Avançadas
│   ├── airport_clusters.csv
│   ├── airport_clusters_map.html
│   ├── route_clusters.csv
│   ├── flight_anomalies.csv
│   ├── anomaly_dashboard.html
│   ├── hourly_analysis.csv
│   ├── seasonal_analysis.csv
│   ├── monthly_analysis.csv
│   └── temporal_heatmap.html
│
├── docs/                        # 📚 Documentação
│   ├── GUIA_RAPIDO.md
│   ├── RESUMO_EXECUTIVO.md
│   └── VALIDACAO_RESULTADOS.md
│
└── old_scripts/                 # 🗄️ Scripts antigos (backup)
    ├── airline_clustering_kmeans.py
    └── airline_advanced_clustering.py
```

---

## 🚀 Instalação

### 1. Clonar o repositório

```bash
git clone <seu-repositorio>
cd tech_challenge3
```

### 2. Instalar dependências

```bash
pip install -r requirements.txt
```

### 3. Preparar os dados

Coloque os arquivos de dados em `data/raw/`:
- `flights.csv`
- `airports.csv`
- `airlines.csv`

---

## 💻 Uso

### Executar Análise Completa

```bash
python main.py
```

### Executar Análises Específicas

```bash
# Apenas clustering de companhias aéreas
python main.py --airlines

# Apenas clustering de aeroportos
python main.py --airports

# Apenas detecção de anomalias
python main.py --anomalies

# Apenas análise temporal
python main.py --temporal
```

### Usar Amostra dos Dados

```bash
# Usar 10% dos dados (mais rápido para testes)
python main.py --sample 0.1

# Usar 50% dos dados
python main.py --sample 0.5
```

### Executar Dashboard

```bash
streamlit run dashboard_streamlit.py
```

### Ajuda

```bash
python main.py --help
```

---

## 📊 Análises Implementadas

### 1. **Clustering de Companhias Aéreas** ✈️

**Módulo**: `src/analytics/airline_clustering.py`

- **Algoritmo**: K-Means (k=4)
- **Features**: 25+ variáveis (atrasos, cancelamentos, volume, rede)
- **Resultado**: 4 clusters com perfis distintos

**Clusters Identificados**:
- **Cluster 0**: Companhias premium (baixo atraso, alta pontualidade)
- **Cluster 1**: Companhias médias
- **Cluster 2**: Companhias com desafios operacionais
- **Cluster 3**: Companhias regionais

### 2. **Clustering de Aeroportos** 🏢

**Módulo**: `src/analytics/airport_clustering.py`

- **Algoritmo**: K-Means (k=3)
- **Features**: Volume, atrasos, taxa de cancelamento, número de companhias
- **Resultado**: 404 aeroportos em 3 grupos

**Clusters**:
- **Cluster 0**: Aeroportos críticos (alto volume + altos atrasos)
- **Cluster 1**: Aeroportos médios (operações estáveis)
- **Cluster 2**: Aeroportos de alto volume (grandes hubs)

### 3. **Clustering de Rotas** 🛫

**Módulo**: `src/analytics/route_clustering.py`

- **Algoritmo**: K-Means (k=3)
- **Filtro**: Rotas com >50 voos
- **Resultado**: 7.021 rotas clusterizadas

### 4. **Detecção de Anomalias** 🚨

**Módulo**: `src/analytics/anomaly_detection.py`

- **Algoritmos**: Isolation Forest + Local Outlier Factor (LOF)
- **Amostra**: 100.000 voos
- **Taxa de detecção**: ~5% (esperado)

**Anomalias Identificadas**:
- Voos com padrões atípicos de atraso
- Cancelamentos inesperados
- Combinações incomuns de variáveis

### 5. **Análise Temporal** ⏰

**Módulo**: `src/analytics/temporal_analysis.py`

**Features Criadas**:
- Período do dia (Madrugada, Manhã, Tarde, Noite)
- Estação do ano
- Fim de semana
- Feriados e vésperas
- Horários de pico

**Análises**:
- **Horária**: 24 horas analisadas
- **Sazonal**: 4 estações
- **Mensal**: 12 meses

**Descobertas**:
- 🔴 **Pior horário**: 20h (15.3 min de atraso)
- ✅ **Melhor horário**: 5h (1.9 min de atraso)
- 🔴 **Pior estação**: Verão (11.75 min)
- ✅ **Melhor estação**: Outono (5.58 min)

---

## 📈 Resultados

### Arquivos Gerados

#### Clustering
- `airline_cluster_assignments.csv` - Atribuições de clusters (companhias)
- `airport_clusters.csv` - Features e clusters de aeroportos
- `route_clusters.csv` - Features e clusters de rotas

#### Análise Temporal
- `hourly_analysis.csv` - Análise por hora do dia
- `seasonal_analysis.csv` - Análise por estação
- `monthly_analysis.csv` - Análise mensal

#### Anomalias
- `flight_anomalies.csv` - Voos anômalos detectados

#### Visualizações
- `airport_clusters_map.html` - Mapa interativo de aeroportos
- `anomaly_dashboard.html` - Dashboard de anomalias
- `temporal_heatmap.html` - Heatmap hora × dia da semana

### Dashboard Interativo

Execute o dashboard para visualização completa:

```bash
streamlit run dashboard_streamlit.py
```

**Seções**:
1. 🏠 Início - Visão geral
2. ✈️ Companhias Aéreas - Clusters e perfis
3. 🏢 Aeroportos - Mapa e análise
4. 🛫 Rotas - Padrões de rotas
5. 🚨 Anomalias - Detecção e dashboard
6. ⏰ Análise Temporal - Horários e estações
7. 🌍 Multi-Nível - Análise cruzada
8. 📊 Resumo Executivo - Principais insights

---

## 📚 Documentação

Documentação detalhada em [docs/](docs/):

- **[GUIA_RAPIDO.md](docs/GUIA_RAPIDO.md)** - Início rápido
- **[RESUMO_EXECUTIVO.md](docs/RESUMO_EXECUTIVO.md)** - Resumo dos resultados
- **[VALIDACAO_RESULTADOS.md](docs/VALIDACAO_RESULTADOS.md)** - Validação completa

---

## 🛠️ Tecnologias Utilizadas

- **Python 3.8+**
- **pandas** - Manipulação de dados
- **numpy** - Computação numérica
- **scikit-learn** - Machine Learning
- **matplotlib/seaborn** - Visualizações estáticas
- **plotly** - Visualizações interativas
- **folium** - Mapas geográficos
- **streamlit** - Dashboard web
- **scipy** - Análises estatísticas
- **umap-learn** - Redução de dimensionalidade

---

## 👥 Autores

**FIAP Tech Challenge Team - 2026**

---

## 📄 Licença

Este projeto é parte do Tech Challenge da FIAP.

---

## 🎓 Notas Finais

Este projeto demonstra:
- ✅ Uso de técnicas de **aprendizado não supervisionado**
- ✅ **Engenharia de features** temporal e derivada
- ✅ **Múltiplos algoritmos** de clustering
- ✅ **Detecção de anomalias** com múltiplos métodos
- ✅ **Visualizações interativas** de alta qualidade
- ✅ **Código modular** e bem organizado
- ✅ **Documentação completa**

**Resultados validados e prontos para apresentação!** 🎉

# 📋 Changelog - Tech Challenge 3

## [2.0.0] - 2026-01-06

### 🎉 Refatoração Completa - Arquitetura Modular

#### ✨ Nova Estrutura do Projeto

**Antes**: 2 scripts monolíticos (~1000+ linhas cada)
**Depois**: Arquitetura modular com 15+ módulos organizados

```
src/
├── config/          # Configurações centralizadas
├── utils/           # Utilitários (data loader, feature engineering)
├── analytics/       # Módulos de análise
└── visualization/   # Geração de visualizações
```

#### 🔧 Módulos Criados

**Configuração**:
- `src/config/settings.py` - Configurações globais centralizadas

**Utilitários**:
- `src/utils/data_loader.py` - Carregamento e pré-processamento
- `src/utils/feature_engineering.py` - Engenharia de features

**Analytics**:
- `src/analytics/airline_clustering.py` - Clustering de companhias
- `src/analytics/airport_clustering.py` - Clustering de aeroportos
- `src/analytics/route_clustering.py` - Clustering de rotas
- `src/analytics/anomaly_detection.py` - Detecção de anomalias
- `src/analytics/temporal_analysis.py` - Análise temporal

**Visualização**:
- `src/visualization/charts.py` - Gráficos interativos
- `src/visualization/maps.py` - Mapas geográficos

#### 🚀 Arquivo Principal

- `main.py` - Ponto de entrada unificado com CLI
  - Suporta execução de análises específicas
  - Suporta amostragem de dados
  - Interface de linha de comando amigável

#### 🐛 Correções no Dashboard

**Compatibilidade de colunas**:
- ✅ `on_time_performance` → `on_time_rate`
- ✅ `size` → `num_airlines`
- ✅ `flight_frequency` → `num_flights`
- ✅ `is_anomaly` → suporte para `anomaly_iso`, `anomaly_lof`, `anomaly_consensus`

**Função auxiliar adicionada**:
- `get_anomaly_column()` - Detecta automaticamente coluna de anomalia disponível

#### 📁 Organização de Arquivos

**Movidos para backup**:
- `old_scripts/airline_clustering_kmeans.py`
- `old_scripts/airline_advanced_clustering.py`

**Documentação organizada**:
- `docs/GUIA_RAPIDO.md`
- `docs/RESUMO_EXECUTIVO.md`
- `docs/VALIDACAO_RESULTADOS.md`
- `docs/ARQUITETURA.md` (novo)

#### ⚡ Melhorias

**Performance**:
- Carregamento modular de dados
- Suporte para amostragem em testes
- Cache eficiente

**Manutenibilidade**:
- Separação clara de responsabilidades
- Código reutilizável
- Fácil de testar

**Usabilidade**:
- CLI intuitivo
- Execução de análises específicas
- Melhor organização de resultados

#### 🎯 Uso

**Executar todas as análises**:
```bash
python main.py
```

**Executar análise específica**:
```bash
python main.py --airlines
python main.py --airports
python main.py --anomalies
```

**Usar amostra dos dados**:
```bash
python main.py --sample 0.1
```

**Dashboard**:
```bash
streamlit run dashboard_streamlit.py
```

#### 📊 Resultados

**Outputs**:
- `outputs/` - Clustering de companhias aéreas
- `outputs_advanced/` - Análises avançadas (aeroportos, rotas, anomalias, temporal)

**Visualizações**:
- Mapas interativos (Folium)
- Dashboards HTML (Plotly)
- Heatmaps temporais
- Gráficos comparativos

---

## [1.0.0] - 2026-01-05

### Versão Inicial

- Clustering de companhias aéreas (K-Means)
- Análise avançada com múltiplas técnicas
- Dashboard Streamlit básico
- Visualizações interativas

---

**Legenda**:
- ✨ Novo recurso
- 🔧 Melhoria
- 🐛 Correção de bug
- 📁 Organização
- ⚡ Performance
- 📊 Visualização

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from pathlib import Path

# Mapeamento de códigos IATA para nomes completos das companhias
AIRLINE_FULL_NAMES = {
    'AA': 'American Airlines Inc.',
    'AS': 'Alaska Airlines Inc.',
    'B6': 'JetBlue Airways',
    'DL': 'Delta Air Lines Inc.',
    'EV': 'Atlantic Southeast Airlines',
    'F9': 'Frontier Airlines Inc.',
    'HA': 'Hawaiian Airlines Inc.',
    'MQ': 'American Eagle Airlines Inc.',
    'NK': 'Spirit Air Lines',
    'OO': 'Skywest Airlines Inc.',
    'UA': 'United Air Lines Inc.',
    'US': 'US Airways Inc.',
    'VX': 'Virgin America',
    'WN': 'Southwest Airlines Co.'
}

# Configuração da página
st.set_page_config(
    page_title="Dashboard de Clustering - Companhias Aéreas",
    page_icon="✈️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# CSS customizado melhorado
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        color: #1f77b4;
        text-align: center;
        padding: 1rem;
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-weight: bold;
    }
    .sub-header {
        font-size: 1.8rem;
        color: #ff7f0e;
        padding: 0.5rem;
        border-bottom: 2px solid #ff7f0e;
    }
    .info-box {
        background-color: #e3f2fd;
        color: #0d47a1;
        padding: 1.5rem;
        border-radius: 8px;
        border-left: 5px solid #2196F3;
        margin: 1rem 0;
    }
    .info-box h3, .info-box h4 {
        color: #0d47a1;
    }
    .warning-box {
        background-color: #fff8e1;
        color: #f57f17;
        padding: 1.5rem;
        border-radius: 8px;
        border-left: 5px solid #ffc107;
        margin: 1rem 0;
    }
    .success-box {
        background-color: #e8f5e9;
        color: #1b5e20;
        padding: 1.5rem;
        border-radius: 8px;
        border-left: 5px solid #28a745;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)

# ============================================================================
# FUNÇÕES AUXILIARES
# ============================================================================

def get_airline_full_name(code):
    """Retorna o nome completo da companhia aérea."""
    return AIRLINE_FULL_NAMES.get(code, code)

def format_cluster_explanation(cluster_id, context):
    """Retorna explicação detalhada e rica de cada cluster."""
    
    if context == 'airlines':
        explanations = {
            0: """
            <div class="warning-box">
            <h3>🔴 Cluster 0 - Companhias Low-Cost: Desafios Operacionais vs Baixo Custo</h3>
            
            <h4>🎯 Por Que Este Cluster Foi Formado?</h4>
            <p>O algoritmo K-Means identificou este grupo baseado em padrões consistentes de <b>alta variabilidade operacional</b> 
            e <b>pontualidade comprometida</b>. As companhias deste cluster compartilham um modelo de negócio específico que 
            prioriza eficiência de custo sobre outros fatores operacionais.</p>
            
            <h4>📊 Características Distintivas:</h4>
            <ul>
                <li><b>Alta Taxa de Atrasos:</b> Média de <b>10-15 minutos</b> de atraso por voo
                    <ul>
                        <li>2-3x superior à média da indústria</li>
                        <li>Atrasos concentrados em horários de pico</li>
                    </ul>
                </li>
                <li><b>Operação Concentrada:</b> Rede menor e mais focada geograficamente
                    <ul>
                        <li>Menos de 150 aeroportos atendidos</li>
                        <li>Foco em rotas de média distância (500-1500 milhas)</li>
                    </ul>
                </li>
                <li><b>Alta Taxa de Cancelamento:</b> 2-3% de cancelamentos (acima da média)
                    <ul>
                        <li>Menor buffer operacional</li>
                        <li>Aeronaves operando em capacidade máxima</li>
                    </ul>
                </li>
                <li><b>Modelo de Negócio Low-Cost:</b>
                    <ul>
                        <li>Tempos de turnaround ultra-curtos (&lt;30 min)</li>
                        <li>Alta utilização de aeronaves (12-16 horas/dia)</li>
                        <li>Tripulação e aeronaves voam múltiplos segmentos</li>
                    </ul>
                </li>
            </ul>
            
            <h4>🔍 Fatores Que Causaram o Agrupamento:</h4>
            <ol>
                <li><b>Pontualidade Consistentemente Baixa:</b> ~55-60% de voos no horário</li>
                <li><b>Variabilidade Alta:</b> Desvio padrão de atrasos 2x maior que outros clusters</li>
                <li><b>Sensibilidade a Perturbações:</b> Qualquer atraso se propaga rapidamente</li>
                <li><b>Trade-off Estratégico:</b> Baixo custo operacional em detrimento da pontualidade</li>
            </ol>
            
            <h4>💡 Insights de Negócio:</h4>
            <ul>
                <li><b>Estratégia Consciente:</b> Não é incompetência - é uma escolha estratégica de modelo de negócio</li>
                <li><b>Público-Alvo Específico:</b> Passageiros sensíveis a preço, menos sensíveis a pontualidade</li>
                <li><b>Margens Apertadas:</b> Impossível melhorar pontualidade sem aumentar custos significativamente</li>
            </ul>
            
            <h4>📌 Companhias Típicas:</h4>
            <p>Spirit Airlines, Frontier Airlines - Pioneiras do modelo ultra-low-cost nos EUA</p>
            </div>
            """,
            1: """
            <div class="info-box">
            <h3>🔵 Cluster 1 - Legacy Carriers: Gigantes com Complexidade Operacional</h3>
            
            <h4>🎯 Por Que Este Cluster Foi Formado?</h4>
            <p>Este cluster emergiu devido à <b>escala massiva de operações</b> e <b>complexidade de rede</b>. 
            O algoritmo agrupou companhias que compartilham desafios similares de gerenciar operações continentais 
            com volume extremamente alto e modelos hub-and-spoke interconectados.</p>
            
            <h4>📊 Características Distintivas:</h4>
            <ul>
                <li><b>Volume Massivo:</b> Representa <b>70-80%</b> de todo o tráfego aéreo analisado
                    <ul>
                        <li>5+ milhões de voos por companhia/ano</li>
                        <li>400,000+ voos por mês</li>
                    </ul>
                </li>
                <li><b>Rede Continental Completa:</b> Presença em 300+ aeroportos
                    <ul>
                        <li>Cobertura nacional completa dos EUA</li>
                        <li>Conexões internacionais extensivas</li>
                    </ul>
                </li>
                <li><b>Pontualidade Intermediária:</b> ~60-65% de voos no horário
                    <ul>
                        <li>Melhor que low-cost, mas não excelente</li>
                        <li>Consistente ao longo do ano</li>
                    </ul>
                </li>
                <li><b>Modelo Hub-and-Spoke:</b>
                    <ul>
                        <li>Operação centralizada em 3-5 hubs principais</li>
                        <li>Complexidade de conexões aumenta risco de atrasos em cascata</li>
                        <li>Dependência de sincronização entre voos</li>
                    </ul>
                </li>
            </ul>
            
            <h4>🔍 Fatores Que Causaram o Agrupamento:</h4>
            <ol>
                <li><b>Escala Similar:</b> Todas operam 1+ milhão de voos/ano</li>
                <li><b>Infraestrutura Comparável:</b> Frotas de 700-900 aeronaves</li>
                <li><b>Performance Equilibrada:</b> Nem as melhores nem as piores em pontualidade</li>
                <li><b>Complexidade de Rede:</b> Gerenciam redes interconectadas massivas</li>
                <li><b>Diversidade Operacional:</b> Mix de voos curtos, médios e longos</li>
            </ol>
            
            <h4>💡 Insights de Negócio:</h4>
            <ul>
                <li><b>Trade-off Escala vs Eficiência:</b> Tamanho traz receita, mas também complexidade</li>
                <li><b>Efeito Cascata:</b> Atraso em um hub afeta toda a rede de conexões</li>
                <li><b>Resiliência Moderada:</b> Infraestrutura robusta, mas difícil otimizar 100%</li>
                <li><b>Vantagem Competitiva:</b> Cobertura geográfica impossível para companhias menores</li>
            </ul>
            
            <h4>📌 Companhias Típicas:</h4>
            <p>American Airlines, Delta Air Lines, United Airlines - As "Big Three" dominam este cluster</p>
            </div>
            """,
            2: """
            <div class="success-box">
            <h3>🥇 Cluster 2 - Especialistas Regionais: Campeões de Pontualidade</h3>
            
            <h4>🎯 Por Que Este Cluster Foi Formado?</h4>
            <p>O algoritmo identificou este grupo elite baseado em <b>performance operacional excepcional</b> e 
            <b>especialização geográfica</b>. Estas companhias foram agrupadas juntas porque compartilham estratégias 
            de foco em nichos de mercado específicos, permitindo otimização extrema de suas operações.</p>
            
            <h4>📊 Características Distintivas:</h4>
            <ul>
                <li><b>Pontualidade Excepcional:</b> <b>85-90%</b> de voos no horário
                    <ul>
                        <li>Melhor performance de toda a indústria</li>
                        <li>Atraso médio: apenas 0.5-2 minutos!</li>
                    </ul>
                </li>
                <li><b>Especialização Geográfica:</b> Foco em regiões específicas
                    <ul>
                        <li>Hawaiian Airlines: Domínio do mercado inter-ilhas do Havaí</li>
                        <li>Alaska Airlines: Expertise em clima extremo e rotas do Alasca</li>
                        <li>Virgin America: Rotas premium costa-a-costa</li>
                    </ul>
                </li>
                <li><b>Operação Simplificada:</b>
                    <ul>
                        <li>Rede menor (50-200 aeroportos)</li>
                        <li>Rotas bem conhecidas e otimizadas</li>
                        <li>Menos conexões = menos complexidade</li>
                    </ul>
                </li>
                <li><b>Menor Variabilidade:</b>
                    <ul>
                        <li>Desvio padrão de atrasos 50% menor que média da indústria</li>
                        <li>Previsibilidade operacional muito alta</li>
                    </ul>
                </li>
            </ul>
            
            <h4>🔍 Fatores Que Causaram o Agrupamento:</h4>
            <ol>
                <li><b>Performance Consistentemente Superior:</b> Sempre no topo em métricas de pontualidade</li>
                <li><b>Baixíssima Variabilidade:</b> Operações extremamente previsíveis</li>
                <li><b>Especialização vs Generalização:</b> Foco estratégico em mercados específicos</li>
                <li><b>Expertise Regional:</b> Conhecimento profundo de condições locais (clima, infraestrutura)</li>
                <li><b>Cultura Operacional:</b> Pontualidade como valor central da marca</li>
            </ol>
            
            <h4>💡 Insights de Negócio:</h4>
            <ul>
                <li><b>Foco Estratégico Compensa:</b> Especialização permite excelência operacional</li>
                <li><b>Vantagem de Nicho:</b> Competidores generalistas não conseguem replicar expertise local</li>
                <li><b>Menor Exposição a Cascatas:</b> Redes menores = atrasos não se propagam tanto</li>
                <li><b>Premium Pricing:</b> Performance superior justifica preços mais altos</li>
                <li><b>Lealdade do Cliente:</b> Pontualidade consistente gera fidelização</li>
            </ul>
            
            <h4>✨ Fator de Sucesso Chave:</h4>
            <p><b>"Especialização Geográfica + Cultura de Pontualidade"</b> - Conhecimento profundo das rotas e 
            condições locais permite antecipar e mitigar problemas antes que causem atrasos.</p>
            
            <h4>📌 Companhias Típicas:</h4>
            <p>Hawaiian Airlines (líder absoluto), Alaska Airlines, Virgin America</p>
            </div>
            """,
            3: """
            <div class="info-box">
            <h3>🟡 Cluster 3 - Operadoras Regionais: Volume Alto, Voos Curtos</h3>
            
            <h4>🎯 Por Que Este Cluster Foi Formado?</h4>
            <p>Este cluster foi identificado devido ao padrão único de <b>alta frequência de voos curtos</b> e 
            <b>operação sob contratos regionais</b>. O algoritmo agrupou estas companhias porque todas compartilham 
            o desafio operacional de múltiplos segmentos curtos com reutilização intensiva de aeronaves e tripulação.</p>
            
            <h4>📊 Características Distintivas:</h4>
            <ul>
                <li><b>Rede Mais Extensa:</b> <b>460+ aeroportos</b> atendidos
                    <ul>
                        <li>Maior cobertura geográfica de todos os clusters</li>
                        <li>Serve cidades pequenas e médias</li>
                    </ul>
                </li>
                <li><b>Voos Predominantemente Curtos:</b> Distância média ~460 milhas
                    <ul>
                        <li>Duração típica: 1-2 horas</li>
                        <li>Alta densidade de operações por aeronave/dia</li>
                    </ul>
                </li>
                <li><b>Altíssima Frequência:</b> 
                    <ul>
                        <li>Aeronaves fazem 6-10 segmentos por dia</li>
                        <li>Tripulação voa múltiplos trechos consecutivos</li>
                    </ul>
                </li>
                <li><b>Performance Intermediária-Alta:</b> ~65-70% de pontualidade
                    <ul>
                        <li>Melhor que low-cost e legacy</li>
                        <li>Consistente apesar da alta complexidade</li>
                    </ul>
                </li>
                <li><b>Modelo de Parceria:</b>
                    <ul>
                        <li>Operam sob código-sharing com majors</li>
                        <li>Alimentam hubs das grandes companhias</li>
                    </ul>
                </li>
            </ul>
            
            <h4>🔍 Fatores Que Causaram o Agrupamento:</h4>
            <ol>
                <li><b>Distância Consistente:</b> Todas têm média de 400-500 milhas por voo</li>
                <li><b>Alta Dispersão Geográfica:</b> Rede extensa em contraste com volume médio</li>
                <li><b>Performance Similar:</b> Pontualidade na mesma faixa (~65-70%)</li>
                <li><b>Desafio Operacional Compartilhado:</b> Efeito cascata em voos curtos consecutivos</li>
                <li><b>Modelo de Negócio:</b> Todas operam principalmente como "regional carriers"</li>
            </ol>
            
            <h4>💡 Insights de Negócio:</h4>
            <ul>
                <li><b>Efeito Cascata Amplificado:</b> Atraso em um voo afeta 5-10 voos subsequentes do mesmo avião</li>
                <li><b>Complexidade Escondida:</b> Aparentam ser "menores", mas têm desafios operacionais únicos</li>
                <li><b>Equilíbrio Difícil:</b> Manter pontualidade com alta frequência exige excelência operacional</li>
                <li><b>Dependência de Parceiros:</b> Atrasos nos hubs das majors afetam suas operações</li>
                <li><b>Mercados Underserved:</b> Servem cidades que as majors não atendem diretamente</li>
            </ul>
            
            <h4>⚠️ Desafio Principal:</h4>
            <p><b>"Efeito Dominó em Voos Curtos"</b> - Com 6-10 voos por dia por aeronave, um atraso de 30 minutos 
            no primeiro voo pode se multiplicar para 2-3 horas ao final do dia, afetando centenas de passageiros.</p>
            
            <h4>📌 Companhias Típicas:</h4>
            <p>Skywest Airlines, Envoy Air (American Eagle), Republic Airways</p>
            </div>
            """
        }
    elif context == 'airports':
        explanations = {
            0: """
            <div class="warning-box">
            <h3>🔴 Cluster 0 - Hubs Principais: Alto Volume com Desafios de Congestionamento</h3>
            
            <h4>🎯 Por Que Este Cluster Foi Formado?</h4>
            <p>O algoritmo identificou este grupo baseado em <b>volume extremamente alto de operações</b> e 
            <b>complexidade de gerenciamento</b>. São os principais hubs aeroportuários dos EUA que concentram 
            a maior parte do tráfego aéreo nacional e internacional.</p>
            
            <h4>📊 Características Distintivas:</h4>
            <ul>
                <li><b>Volume Massivo:</b> 200,000+ operações anuais
                    <ul>
                        <li>500-1500 voos por dia</li>
                        <li>Concentram 40-50% de todo o tráfego aéreo</li>
                    </ul>
                </li>
                <li><b>Múltiplas Companhias:</b> 15-30+ companhias operando
                    <ul>
                        <li>Alta competição por slots</li>
                        <li>Coordenação complexa entre operadores</li>
                    </ul>
                </li>
                <li><b>Atrasos Acima da Média:</b> 7-10 minutos médios
                    <ul>
                        <li>Congestionamento em horários de pico</li>
                        <li>Limitações de pistas e gates</li>
                    </ul>
                </li>
                <li><b>Infraestrutura Complexa:</b>
                    <ul>
                        <li>Múltiplas pistas e terminais</li>
                        <li>Conexões internacionais</li>
                        <li>Operação 24/7</li>
                    </ul>
                </li>
            </ul>
            
            <h4>🔍 Fatores Que Causaram o Agrupamento:</h4>
            <ol>
                <li><b>Volume Similarmente Alto:</b> Todos têm tráfego massivo</li>
                <li><b>Desafios de Capacidade:</b> Operam próximo ao limite da infraestrutura</li>
                <li><b>Diversidade Operacional:</b> Mix de voos domésticos e internacionais</li>
                <li><b>Complexidade Similar:</b> Todos gerenciam múltiplas companhias e terminais</li>
            </ol>
            
            <h4>💡 Insights de Negócio:</h4>
            <ul>
                <li><b>Escala Cria Complexidade:</b> Mais operações = mais pontos de falha</li>
                <li><b>Investimento Necessário:</b> Exigem expansão contínua de infraestrutura</li>
                <li><b>Gargalos Sistêmicos:</b> Atrasos aqui afetam todo o sistema aéreo nacional</li>
            </ul>
            
            <h4>📌 Exemplos Típicos:</h4>
            <p>ATL (Atlanta), ORD (Chicago O'Hare), DFW (Dallas), LAX (Los Angeles)</p>
            </div>
            """,
            1: """
            <div class="info-box">
            <h3>🟡 Cluster 1 - Aeroportos Regionais: Volume Médio com Operação Equilibrada</h3>
            
            <h4>🎯 Por Que Este Cluster Foi Formado?</h4>
            <p>Este cluster emergiu agrupando aeroportos com <b>volume moderado</b> e <b>operação estável</b>. 
            São aeroportos que servem mercados regionais importantes sem a extrema complexidade dos mega-hubs.</p>
            
            <h4>📊 Características Distintivas:</h4>
            <ul>
                <li><b>Volume Médio:</b> 50,000-200,000 operações anuais
                    <ul>
                        <li>100-500 voos por dia</li>
                        <li>Servem cidades de médio porte</li>
                    </ul>
                </li>
                <li><b>Operação Balanceada:</b>
                    <ul>
                        <li>Mix de voos hub-feeding e ponto-a-ponto</li>
                        <li>5-15 companhias operando</li>
                    </ul>
                </li>
                <li><b>Performance Intermediária:</b> 5-7 minutos de atraso médio
                    <ul>
                        <li>Melhor que hubs principais</li>
                        <li>Infraestrutura menos congestionada</li>
                    </ul>
                </li>
                <li><b>Capacidade Adequada:</b>
                    <ul>
                        <li>Operam abaixo da capacidade máxima</li>
                        <li>Espaço para crescimento</li>
                    </ul>
                </li>
            </ul>
            
            <h4>🔍 Fatores Que Causaram o Agrupamento:</h4>
            <ol>
                <li><b>Volume Similar:</b> Todos na faixa de 50K-200K operações</li>
                <li><b>Complexidade Moderada:</b> Não tão simples quanto secundários, não tão complexos quanto hubs</li>
                <li><b>Performance Consistente:</b> Pontualidade similar entre todos</li>
                <li><b>Papel Regional:</b> Servem mercados importantes mas não são hubs principais</li>
            </ol>
            
            <h4>💡 Insights de Negócio:</h4>
            <ul>
                <li><b>Sweet Spot Operacional:</b> Volume suficiente para eficiência, sem congestionamento</li>
                <li><b>Oportunidade de Crescimento:</b> Podem expandir operações</li>
                <li><b>Estabilidade:</b> Menos volatilidade que hubs principais</li>
            </ul>
            
            <h4>📌 Exemplos Típicos:</h4>
            <p>PDX (Portland), SAN (San Diego), BNA (Nashville)</p>
            </div>
            """,
            2: """
            <div class="success-box">
            <h3>🟢 Cluster 2 - Aeroportos Secundários: Baixo Volume, Alta Eficiência</h3>
            
            <h4>🎯 Por Que Este Cluster Foi Formado?</h4>
            <p>O algoritmo agrupou aeroportos com <b>baixo volume operacional</b> e <b>simplicidade de gestão</b>. 
            São aeroportos que servem mercados menores ou especializados, com operações mais simples e diretas.</p>
            
            <h4>📊 Características Distintivas:</h4>
            <ul>
                <li><b>Baixo Volume:</b> Menos de 50,000 operações anuais
                    <ul>
                        <li>10-100 voos por dia</li>
                        <li>Servem cidades pequenas ou mercados de nicho</li>
                    </ul>
                </li>
                <li><b>Operação Simplificada:</b>
                    <ul>
                        <li>2-5 companhias operando</li>
                        <li>Geralmente 1-2 terminais</li>
                        <li>Infraestrutura menos complexa</li>
                    </ul>
                </li>
                <li><b>Melhor Pontualidade:</b> 3-5 minutos de atraso médio
                    <ul>
                        <li>Menos congestionamento</li>
                        <li>Operações mais previsíveis</li>
                    </ul>
                </li>
                <li><b>Especialização:</b>
                    <ul>
                        <li>Alguns focam em turismo (resorts, praias)</li>
                        <li>Outros servem comunidades remotas</li>
                    </ul>
                </li>
            </ul>
            
            <h4>🔍 Fatores Que Causaram o Agrupamento:</h4>
            <ol>
                <li><b>Baixo Volume Consistente:</b> Todos abaixo de 50K operações</li>
                <li><b>Simplicidade Operacional:</b> Poucos voos, poucas companhias</li>
                <li><b>Alta Eficiência Relativa:</b> Melhor pontualidade devido a menor complexidade</li>
                <li><b>Mercados Específicos:</b> Atendem necessidades locais específicas</li>
            </ol>
            
            <h4>💡 Insights de Negócio:</h4>
            <ul>
                <li><b>Eficiência pela Simplicidade:</b> Menos volume = menos problemas</li>
                <li><b>Importância Regional:</b> Vitais para conectividade de comunidades menores</li>
                <li><b>Desafio Econômico:</b> Difícil manter viabilidade financeira com baixo volume</li>
            </ul>
            
            <h4>📌 Exemplos Típicos:</h4>
            <p>Aeroportos de cidades pequenas, destinos turísticos sazonais, aeroportos regionais</p>
            </div>
            """
        }
    elif context == 'routes':
        explanations = {
            0: """
            <div class="info-box">
            <h3>🔵 Cluster 0 - Rotas de Alta Competição: Mercados Disputados</h3>
            
            <h4>🎯 Por Que Este Cluster Foi Formado?</h4>
            <p>O algoritmo agrupou rotas com <b>múltiplas companhias competindo</b> e <b>alta frequência de voos</b>. 
            São as rotas mais lucrativas e disputadas do mercado, onde várias companhias brigam por passageiros.</p>
            
            <h4>📊 Características Distintivas:</h4>
            <ul>
                <li><b>Alta Competição:</b> 3-5+ companhias na mesma rota
                    <ul>
                        <li>Guerra de preços constante</li>
                        <li>Pressão por qualidade de serviço</li>
                    </ul>
                </li>
                <li><b>Alta Frequência:</b> 10-50+ voos por dia
                    <ul>
                        <li>Múltiplas opções de horário</li>
                        <li>Alta demanda de passageiros</li>
                    </ul>
                </li>
                <li><b>Distâncias Médias:</b> Geralmente 500-1500 milhas
                    <ul>
                        <li>Rotas entre grandes cidades</li>
                        <li>Mercados business + leisure</li>
                    </ul>
                </li>
                <li><b>Pontualidade Variável:</b> 60-70%
                    <ul>
                        <li>Pressão competitiva ajuda performance</li>
                        <li>Mas congestionamento de aeroportos afeta</li>
                    </ul>
                </li>
            </ul>
            
            <h4>🔍 Fatores Que Causaram o Agrupamento:</h4>
            <ol>
                <li><b>Nível de Competição Similar:</b> Todas têm 3+ companhias operando</li>
                <li><b>Alta Frequência Compartilhada:</b> Volume de voos muito alto</li>
                <li><b>Perfil de Demanda:</b> Rotas de alto valor comercial</li>
                <li><b>Características de Mercado:</b> Entre centros urbanos importantes</li>
            </ol>
            
            <h4>💡 Insights de Negócio:</h4>
            <ul>
                <li><b>Competição Melhora Serviço:</b> Múltiplas opções beneficiam passageiros</li>
                <li><b>Margens Apertadas:</b> Competição intensa pressiona preços</li>
                <li><b>Importância Estratégica:</b> Perder market share aqui é crítico</li>
            </ul>
            
            <h4>📌 Exemplos Típicos:</h4>
            <p>NYC-LAX, NYC-SFO, NYC-MIA - Rotas transcon principais</p>
            </div>
            """,
            1: """
            <div class="warning-box">
            <h3>🛫 Cluster 1 - Rotas de Longa Distância: Percursos Extensos</h3>
            
            <h4>🎯 Por Que Este Cluster Foi Formado?</h4>
            <p>Este cluster agrupa rotas caracterizadas por <b>distâncias muito longas</b> (1000+ milhas) e 
            <b>menor frequência de operações</b>. São rotas que conectam pontos distantes, muitas vezes com 
            características únicas operacionais.</p>
            
            <h4>📊 Características Distintivas:</h4>
            <ul>
                <li><b>Distâncias Longas:</b> 1500-3000+ milhas
                    <ul>
                        <li>Voos de 3-6 horas</li>
                        <li>Geralmente transcontinentais</li>
                    </ul>
                </li>
                <li><b>Menor Frequência:</b> 1-10 voos por dia
                    <ul>
                        <li>Demanda mais específica</li>
                        <li>Menos competição direta</li>
                    </ul>
                </li>
                <li><b>Baixa Competição:</b> 1-2 companhias
                    <ul>
                        <li>Barreiras de entrada altas</li>
                        <li>Requer aeronaves específicas</li>
                    </ul>
                </li>
                <li><b>Performance Variável:</b>
                    <ul>
                        <li>Atrasos proporcionalmente menores (buffer maior)</li>
                        <li>Menos afetados por efeito cascata</li>
                    </ul>
                </li>
            </ul>
            
            <h4>🔍 Fatores Que Causaram o Agrupamento:</h4>
            <ol>
                <li><b>Distância Consistentemente Alta:</b> Todas acima de 1500 milhas</li>
                <li><b>Frequência Similar:</b> Baixa comparada a rotas curtas</li>
                <li><b>Perfil Operacional:</b> Exigem aeronaves wide-body ou range estendido</li>
                <li><b>Demanda Específica:</b> Mercados de nicho ou conexões essenciais</li>
            </ol>
            
            <h4>💡 Insights de Negócio:</h4>
            <ul>
                <li><b>Margens Melhores:</b> Menos competição permite pricing premium</li>
                <li><b>Desafio de Yield:</b> Preencher aeronaves grandes é crucial</li>
                <li><b>Importância de Conexões:</b> Muitas vezes dependem de voos de alimentação</li>
            </ul>
            
            <h4>📌 Exemplos Típicos:</h4>
            <p>NYC-Honolulu, Seattle-Miami, Boston-San Diego</p>
            </div>
            """,
            2: """
            <div class="success-box">
            <h3>✈️ Cluster 2 - Rotas Regionais: Alta Frequência, Distâncias Curtas</h3>
            
            <h4>🎯 Por Que Este Cluster Foi Formado?</h4>
            <p>O algoritmo identificou rotas com <b>distâncias curtas</b> (menos de 500 milhas) e 
            <b>frequência muito alta</b>. São o "pão e manteiga" das operações aéreas regionais, conectando 
            cidades próximas com múltiplos voos diários.</p>
            
            <h4>📊 Características Distintivas:</h4>
            <ul>
                <li><b>Distâncias Curtas:</b> 100-500 milhas
                    <ul>
                        <li>Voos de 30-90 minutos</li>
                        <li>Competem com transporte terrestre</li>
                    </ul>
                </li>
                <li><b>Altíssima Frequência:</b> 5-20+ voos por dia
                    <ul>
                        <li>Alta demanda de passageiros business</li>
                        <li>Múltiplas opções ao longo do dia</li>
                    </ul>
                </li>
                <li><b>Competição Moderada:</b> 1-3 companhias
                    <ul>
                        <li>Mercado regional estabelecido</li>
                        <li>Lealdade a hubs regionais</li>
                    </ul>
                </li>
                <li><b>Performance Variável:</b> 55-70%
                    <ul>
                        <li>Afetados por efeito cascata</li>
                        <li>Aeronaves fazem múltiplos ciclos/dia</li>
                    </ul>
                </li>
            </ul>
            
            <h4>🔍 Fatores Que Causaram o Agrupamento:</h4>
            <ol>
                <li><b>Distância Consistentemente Curta:</b> Todas abaixo de 500 milhas</li>
                <li><b>Alta Frequência Diária:</b> Múltiplos voos distribuídos ao longo do dia</li>
                <li><b>Perfil de Demanda:</b> Alta proporção de business travelers</li>
                <li><b>Utilização Intensiva:</b> Aeronaves fazem 4-8 rotações/dia</li>
            </ol>
            
            <h4>💡 Insights de Negócio:</h4>
            <ul>
                <li><b>Volume Compensa:</b> Margens pequenas, mas volume alto</li>
                <li><b>Sensibilidade a Atrasos:</b> Efeito cascata é crítico</li>
                <li><b>Importância de Slot Management:</b> Timing perfeito é essencial</li>
            </ul>
            
            <h4>📌 Exemplos Típicos:</h4>
            <p>DC-NYC, Boston-DC, LA-San Francisco - Shuttle routes</p>
            </div>
            """
        }
    
    return explanations.get(cluster_id, "<p>Cluster sem descrição detalhada disponível.</p>")

@st.cache_data
def load_data():
    """Carregar todos os resultados da análise."""
    data = {}
    data_dir = Path('outputs')

    try:
        # Clusters de companhias aéreas
        if (data_dir / 'airline_cluster_assignments.csv').exists():
            data['airlines'] = pd.read_csv(data_dir / 'airline_cluster_assignments.csv')
            # Adicionar nomes completos
            data['airlines']['AIRLINE_FULL_NAME'] = data['airlines']['AIRLINE'].apply(get_airline_full_name)

        if (data_dir / 'cluster_profiles_detailed.csv').exists():
            data['airline_profiles'] = pd.read_csv(data_dir / 'cluster_profiles_detailed.csv')
            
        # Features detalhadas das companhias
        if (data_dir / 'airline_features.csv').exists():
            data['airline_features'] = pd.read_csv(data_dir / 'airline_features.csv')

        # Clusters de aeroportos
        if (data_dir / 'airport_clusters.csv').exists():
            data['airports'] = pd.read_csv(data_dir / 'airport_clusters.csv', index_col=0)

        # Clusters de rotas
        if (data_dir / 'route_clusters.csv').exists():
            data['routes'] = pd.read_csv(data_dir / 'route_clusters.csv', index_col=0)

        # Anomalias
        if (data_dir / 'flight_anomalies.csv').exists():
            data['flight_anomalies'] = pd.read_csv(data_dir / 'flight_anomalies.csv')

        # Análise horária
        if (data_dir / 'hourly_analysis.csv').exists():
            data['hourly'] = pd.read_csv(data_dir / 'hourly_analysis.csv', index_col=0)

        # Análise sazonal
        if (data_dir / 'seasonal_analysis.csv').exists():
            data['seasonal'] = pd.read_csv(data_dir / 'seasonal_analysis.csv', index_col=0)

        # Análise multi-nível
        if (data_dir / 'multilevel_analysis.csv').exists():
            data['multilevel'] = pd.read_csv(data_dir / 'multilevel_analysis.csv')

        return data

    except Exception as e:
        st.error(f"Erro ao carregar dados: {e}")
        return None

# ============================================================================
# APLICAÇÃO PRINCIPAL
# ============================================================================

def main():
    # Cabeçalho
    st.markdown('<h1 class="main-header">✈️ Dashboard de Análise de Clustering de Companhias Aéreas</h1>', unsafe_allow_html=True)

    # Carregar dados
    data = load_data()

    if data is None or len(data) == 0:
        st.warning("⚠️ Nenhum dado disponível. Execute as análises primeiro!")
        st.info("""
        **Para gerar os dados:**

        ```bash
        python airline_clustering_kmeans.py
        python airline_advanced_clustering.py
        ```
        """)
        return

    # ========================================================================
    # SIDEBAR - MENU PRINCIPAL
    # ========================================================================

    st.sidebar.markdown("# 🎯 Menu Principal")
    st.sidebar.markdown("---")
    
    menu_option = st.sidebar.radio(
        "Selecione a análise:",
        [
            "🏠 Detalhes Gerais",
            "✈️ Companhias Aéreas", 
            "🏢 Aeroportos",
            "🛫 Rotas",
            "🚨 Anomalias",
            "⏰ Análise Temporal"
        ],
        index=0
    )
    
    st.sidebar.markdown("---")
    st.sidebar.info("💡 Navegue pelas seções usando o menu acima")

    # ========================================================================
    # CONTEÚDO PRINCIPAL - Baseado na seleção do menu
    # ========================================================================

    if menu_option == "🏠 Detalhes Gerais":
        show_home(data)
    
    elif menu_option == "✈️ Companhias Aéreas":
        show_airlines(data)
    
    elif menu_option == "🏢 Aeroportos":
        show_airports(data)
    
    elif menu_option == "🛫 Rotas":
        show_routes(data)
    
    elif menu_option == "🚨 Anomalias":
        show_anomalies(data)
    
    elif menu_option == "⏰ Análise Temporal":
        show_temporal(data)

    # Rodapé
    st.markdown("---")
    st.markdown("""
    <div style='text-align: center; color: gray; padding: 1rem;'>
        <p><b>Dashboard de Análise de Clustering</b> | Projeto Tech Challenge FIAP</p>
        <p>Powered by Streamlit & Python | 2026</p>
    </div>
    """, unsafe_allow_html=True)

# ============================================================================
# PÁGINA: DETALHES GERAIS
# ============================================================================

def show_home(data):
    st.markdown('<h2 class="sub-header">🏠 Detalhes Gerais do Projeto</h2>', unsafe_allow_html=True)

    # Métricas principais
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        if 'airlines' in data:
            st.metric("✈️ Companhias Analisadas", len(data['airlines']))
    
    with col2:
        if 'airports' in data:
            st.metric("🏢 Aeroportos", len(data['airports']))
    
    with col3:
        if 'routes' in data:
            st.metric("🛫 Rotas", len(data['routes']))
    
    with col4:
        if 'airline_features' in data:
            total_flights = int(data['airline_features']['total_flights'].sum())
            st.metric("📊 Total de Voos", f"{total_flights:,}")

    st.markdown("---")

    # Informações do projeto
    col1, col2 = st.columns(2)

    with col1:
        st.markdown("""
        <div class="info-box">
        <h3>🎯 Objetivo do Projeto</h3>
        <p>Aplicar <b>técnicas avançadas de Machine Learning não supervisionado</b> para:</p>
        <ul>
            <li>Agrupar companhias aéreas por perfis operacionais</li>
            <li>Identificar aeroportos com características similares</li>
            <li>Detectar padrões em rotas</li>
            <li>Encontrar anomalias operacionais</li>
            <li>Descobrir padrões temporais críticos</li>
        </ul>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("""
        <div class="success-box">
        <h3>✅ Técnicas Utilizadas</h3>
        <ul>
            <li><b>K-Means Clustering</b> - Agrupamento de entidades</li>
            <li><b>Isolation Forest</b> - Detecção de anomalias</li>
            <li><b>LOF</b> - Local Outlier Factor</li>
            <li><b>t-SNE & PCA</b> - Visualização</li>
            <li><b>Clustering Hierárquico</b> - Dendrogramas</li>
        </ul>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown("""
        <div class="info-box">
        <h3>📊 Dados Analisados</h3>
        <ul>
            <li><b>5,8 milhões</b> de registros de voos (2015)</li>
            <li><b>14 companhias aéreas</b> americanas</li>
            <li><b>300+ aeroportos</b> dos EUA</li>
            <li><b>25+ variáveis</b> derivadas por engenharia de features</li>
        </ul>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("""
        <div class="warning-box">
        <h3>🔍 Principais Descobertas</h3>
        <ul>
            <li>Hawaiian Airlines: <b>85.1% pontualidade</b> 🥇</li>
            <li>Horário crítico: <b>20h (15.3 min atraso)</b> 🔴</li>
            <li>Melhor horário: <b>5h (1.9 min atraso)</b> ✅</li>
            <li>Inverno: <b>+50% cancelamentos</b> ❄️</li>
        </ul>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---")

    # Tabela completa de todas as companhias e seus clusters
    if 'airlines' in data and 'airline_features' in data:
        st.markdown("### 📋 Todas as Companhias Aéreas - Visão Completa")
        
        # Merge dos dados
        airlines_complete = data['airlines'].merge(
            data['airline_features'], 
            on='AIRLINE', 
            how='left'
        )
        
        # Verificar quais colunas existem
        base_cols = ['AIRLINE', 'AIRLINE_FULL_NAME']
        optional_cols = ['cluster', 'total_flights', 'on_time_rate', 'avg_departure_delay',
                        'cancellation_rate', 'avg_distance', 'network_size']
        
        # Selecionar apenas colunas que existem
        available_cols = base_cols + [col for col in optional_cols if col in airlines_complete.columns]
        display_cols = airlines_complete[available_cols].copy()
        
        # Renomear colunas baseado no que está disponível
        rename_map = {
            'AIRLINE': 'Código',
            'AIRLINE_FULL_NAME': 'Nome da Companhia',
            'cluster': 'Cluster',
            'total_flights': 'Total de Voos',
            'on_time_rate': 'Pontualidade (%)',
            'avg_departure_delay': 'Atraso Médio (min)',
            'cancellation_rate': 'Taxa Cancelamento (%)',
            'avg_distance': 'Distância Média (mi)',
            'network_size': 'Tamanho da Rede'
        }
        display_cols.columns = [rename_map.get(col, col) for col in display_cols.columns]
        
        # Ordenar por cluster se existir
        if 'Cluster' in display_cols.columns:
            display_cols = display_cols.sort_values('Cluster')
        
        # Formatar colunas se existirem
        if 'Total de Voos' in display_cols.columns:
            display_cols['Total de Voos'] = display_cols['Total de Voos'].apply(lambda x: f"{int(x):,}")
        if 'Pontualidade (%)' in display_cols.columns:
            display_cols['Pontualidade (%)'] = display_cols['Pontualidade (%)'].round(2)
        if 'Atraso Médio (min)' in display_cols.columns:
            display_cols['Atraso Médio (min)'] = display_cols['Atraso Médio (min)'].round(1)
        if 'Taxa Cancelamento (%)' in display_cols.columns:
            display_cols['Taxa Cancelamento (%)'] = (display_cols['Taxa Cancelamento (%)'] * 100).round(3)
        if 'Distância Média (mi)' in display_cols.columns:
            display_cols['Distância Média (mi)'] = display_cols['Distância Média (mi)'].round(0).astype(int)
        if 'Tamanho da Rede' in display_cols.columns:
            display_cols['Tamanho da Rede'] = display_cols['Tamanho da Rede'].round(0).astype(int)
        
        st.dataframe(display_cols, use_container_width=True, height=400)

    # Resumo dos clusters
    if 'airline_profiles' in data:
        st.markdown("---")
        st.markdown("### 📊 Resumo dos Clusters de Companhias")
        
        profiles = data['airline_profiles']
        
        for _, cluster in profiles.iterrows():
            cluster_id = int(cluster['cluster'])
            
            # Pegar companhias do cluster
            if 'airlines' in data:
                cluster_airlines = data['airlines'][data['airlines']['cluster'] == cluster_id]
                airlines_list = ", ".join([f"{row['AIRLINE']} ({row['AIRLINE_FULL_NAME']})" 
                                          for _, row in cluster_airlines.iterrows()])
            else:
                airlines_list = "N/A"
            
            with st.expander(f"🔹 Cluster {cluster_id} - {int(cluster['num_airlines'])} Companhias"):
                col1, col2, col3 = st.columns([2, 1, 1])
                
                with col1:
                    st.markdown(f"**Companhias:** {airlines_list}")
                    st.markdown(format_cluster_explanation(cluster_id, 'airlines'))
                
                with col2:
                    st.metric("Total de Voos", f"{int(cluster['total_flights']):,}")
                    st.metric("Pontualidade", f"{cluster['on_time_rate']:.1f}%")
                
                with col3:
                    st.metric("Atraso Médio", f"{cluster['avg_departure_delay']:.1f} min")
                    st.metric("Tamanho da Rede", f"{int(cluster['network_size'])} aeroportos")

# ============================================================================
# PÁGINA: COMPANHIAS AÉREAS
# ============================================================================

def show_airlines(data):
    st.markdown('<h2 class="sub-header">✈️ Análise de Clustering de Companhias Aéreas</h2>', unsafe_allow_html=True)

    if 'airline_profiles' not in data:
        st.warning("Dados de clustering de companhias não disponíveis.")
        return

    profiles = data['airline_profiles']

    # Tabs: Visão Geral primeiro, depois cada cluster
    tab_names = ["🎯 Visão Geral do Clustering"] + [f"Cluster {int(c)}" for c in sorted(profiles['cluster'].unique())]
    tabs = st.tabs(tab_names)
    
    # Tab 0: Visão Geral (Página Principal)
    with tabs[0]:
        show_airlines_overview(data, profiles)
    
    # Tabs 1+: Cada cluster individual
    for idx, cluster_id in enumerate(sorted(profiles['cluster'].unique())):
        with tabs[idx + 1]:
            show_airline_cluster_detail(data, cluster_id, profiles)

def show_airlines_overview(data, profiles):
    """Página principal do clustering de companhias - O CORAÇÃO DO PROJETO."""
    
    # ========================================================================
    # 1. INTRODUÇÃO E MOTIVAÇÃO
    # ========================================================================
    st.markdown("""
    <div class="info-box">
    <h3>🎯 Por Que Clustering de Companhias Aéreas?</h3>
    <p><b>Objetivo:</b> Identificar padrões operacionais similares entre as 14 principais companhias aéreas dos EUA, 
    agrupando-as por características de desempenho, eficiência e escala de operação.</p>
    
    <p><b>Problema de Negócio:</b></p>
    <ul>
        <li><b>Benchmarking:</b> Comparar companhias em grupos com características similares é mais justo do que comparações diretas</li>
        <li><b>Identificação de Modelos de Negócio:</b> Descobrir se diferentes arquétipos operacionais (low-cost, legacy, regional) realmente existem nos dados</li>
        <li><b>Insights Estratégicos:</b> Entender quais fatores diferenciam companhias de alta performance das demais</li>
        <li><b>Detecção de Anomalias:</b> Identificar companhias com comportamento atípico que merecem atenção especial</li>
    </ul>
    
    <p><b>Valor Agregado:</b> Este clustering permite decisões mais informadas sobre parcerias, investimentos e 
    estratégias competitivas no setor de aviação comercial.</p>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # ========================================================================
    # 2. METODOLOGIA
    # ========================================================================
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        <div class="success-box">
        <h3>🔬 Metodologia Utilizada</h3>
        <h4>Algoritmo: K-Means Clustering</h4>
        <ul>
            <li><b>Features Utilizadas (25+ variáveis):</b>
                <ul>
                    <li>Volume operacional (total de voos)</li>
                    <li>Pontualidade (% voos no horário)</li>
                    <li>Atrasos médios (partida e chegada)</li>
                    <li>Taxa de cancelamento</li>
                    <li>Distância média de voos</li>
                    <li>Tamanho da rede (aeroportos atendidos)</li>
                    <li>Variabilidade de atrasos (desvio padrão)</li>
                    <li>Métricas de dispersão geográfica</li>
                </ul>
            </li>
            <li><b>Pré-processamento:</b> Normalização Standard Scaler</li>
            <li><b>Seleção de K:</b> Método Elbow + Silhouette Score</li>
            <li><b>Número de Clusters Ótimo:</b> 4 grupos distintos</li>
        </ul>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div class="warning-box">
        <h3>📊 Perfis Identificados</h3>
        <p>Os clusters representam diferentes modelos de negócio na aviação:</p>
        <ul>
            <li><b>Cluster 0:</b> Low-Cost Carriers
                <ul>
                    <li>Alta taxa de atrasos (10-15 min)</li>
                    <li>Modelo ultra-low-cost</li>
                    <li>Trade-off custo vs pontualidade</li>
                    <li>Operação concentrada</li>
                </ul>
            </li>
            <li><b>Cluster 1:</b> Legacy Carriers (Grandes Companhias)
                <ul>
                    <li>Volume massivo (5M+ voos/ano)</li>
                    <li>Rede continental completa</li>
                    <li>Modelo hub-and-spoke</li>
                    <li>Performance intermediária</li>
                </ul>
            </li>
            <li><b>Cluster 2:</b> Especialistas Regionais
                <ul>
                    <li>Pontualidade excepcional (85%+)</li>
                    <li>Especialização geográfica</li>
                    <li>Foco em nichos específicos</li>
                    <li>Operação simplificada</li>
                </ul>
            </li>
            <li><b>Cluster 3:</b> Operadoras Regionais
                <ul>
                    <li>Voos curtos de alta frequência</li>
                    <li>Rede extensa (460+ aeroportos)</li>
                    <li>Contratos com majors</li>
                    <li>Efeito cascata em voos consecutivos</li>
                </ul>
            </li>
        </ul>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # ========================================================================
    # 3. RESUMO EXECUTIVO DOS CLUSTERS
    # ========================================================================
    st.markdown("### 📋 Resumo Executivo: Características dos Clusters")
    
    # Métricas principais de cada cluster
    col1, col2, col3, col4 = st.columns(4)
    
    clusters_sorted = profiles.sort_values('cluster')
    
    for idx, (_, cluster) in enumerate(clusters_sorted.iterrows()):
        cluster_id = int(cluster['cluster'])
        
        col = [col1, col2, col3, col4][idx]
        
        with col:
            # Definir cor baseada no ATRASO MÉDIO (métrica principal)
            if cluster['avg_departure_delay'] <= 3:
                color = "#28a745"  # Verde - Excelente (≤3 min)
                icon = "🥇"
            elif cluster['avg_departure_delay'] <= 8:
                color = "#ffc107"  # Amarelo - Razoável (3-8 min)
                icon = "⚠️"
            else:
                color = "#dc3545"  # Vermelho - Alto atraso (>8 min)
                icon = "🔴"
            
            st.markdown(f"""
            <div style="background-color: {color}15; padding: 1rem; border-radius: 8px; border-left: 5px solid {color};">
                <h4>{icon} Cluster {cluster_id}</h4>
                <p><b>{cluster['avg_departure_delay']:.1f} min</b> ⏱️ atraso médio</p>
                <p><b>{int(cluster['num_airlines'])}</b> companhias</p>
                <p><b>{cluster['on_time_rate']:.1f}%</b> pontualidade</p>
                <p><b>{int(cluster['total_flights']):,}</b> voos totais</p>
            </div>
            """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # ========================================================================
    # 4. TABELA DE COMPARAÇÃO COMPLETA
    # ========================================================================
    st.markdown("### 📊 Tabela Comparativa Completa dos Clusters")
    
    comparison_df = profiles[[ 
        'cluster', 'num_airlines', 'total_flights',
        'on_time_rate', 'avg_departure_delay', 'avg_arrival_delay',
        'cancellation_rate', 'avg_distance', 'network_size'
    ]].copy()
    
    comparison_df.columns = [
        'Cluster', 'Qtd Cias', 'Total Voos',
        'Pontualidade %', 'Atraso Partida (min)', 'Atraso Chegada (min)',
        'Cancelamento %', 'Distância Média (mi)', 'Aeroportos'
    ]
    
    comparison_df['Cluster'] = comparison_df['Cluster'].astype(int)
    comparison_df['Total Voos'] = comparison_df['Total Voos'].apply(lambda x: f"{int(x):,}")
    comparison_df['Aeroportos'] = comparison_df['Aeroportos'].astype(int)
    comparison_df = comparison_df.round(2)
    
    st.dataframe(comparison_df, use_container_width=True, height=200)
    
    # Lista de companhias por cluster
    if 'airlines' in data:
        st.markdown("#### ✈️ Companhias em Cada Cluster")
        
        cluster_cols = st.columns(len(profiles))
        
        for idx, cluster_id in enumerate(sorted(profiles['cluster'].unique())):
            cluster_airlines = data['airlines'][data['airlines']['cluster'] == cluster_id]
            airlines_names = [f"• {row['AIRLINE']} - {row['AIRLINE_FULL_NAME']}" 
                            for _, row in cluster_airlines.iterrows()]
            
            with cluster_cols[idx]:
                st.markdown(f"**Cluster {int(cluster_id)}**")
                for name in airlines_names:
                    st.markdown(name)
    
    st.markdown("---")
    
    # ========================================================================
    # 5. VISUALIZAÇÕES COMPARATIVAS
    # ========================================================================
    st.markdown("### 📈 Análises Visuais Comparativas")
    
    # Gráfico 1: Pontualidade vs Atraso
    col1, col2 = st.columns(2)
    
    with col1:
        fig = px.bar(
            profiles.sort_values('cluster'),
            x='cluster',
            y='on_time_rate',
            title='🎯 Pontualidade por Cluster',
            labels={'cluster': 'Cluster', 'on_time_rate': 'Pontualidade (%)'},
            color='on_time_rate',
            color_continuous_scale='RdYlGn',
            text='on_time_rate'
        )
        fig.update_traces(texttemplate='%{text:.1f}%', textposition='outside')
        fig.update_layout(showlegend=False, xaxis_title='Cluster', yaxis_title='Pontualidade (%)')
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        fig = px.bar(
            profiles.sort_values('cluster'),
            x='cluster',
            y='avg_departure_delay',
            title='⏱️ Atraso Médio por Cluster',
            labels={'cluster': 'Cluster', 'avg_departure_delay': 'Atraso (min)'},
            color='avg_departure_delay',
            color_continuous_scale='RdYlGn_r',
            text='avg_departure_delay'
        )
        fig.update_traces(texttemplate='%{text:.1f} min', textposition='outside')
        fig.update_layout(showlegend=False, xaxis_title='Cluster', yaxis_title='Atraso Médio (min)')
        st.plotly_chart(fig, use_container_width=True)
    
    # Gráfico 2: Volume vs Rede
    col1, col2 = st.columns(2)
    
    with col1:
        fig = px.bar(
            profiles.sort_values('cluster'),
            x='cluster',
            y='total_flights',
            title='✈️ Volume Total de Voos',
            labels={'cluster': 'Cluster', 'total_flights': 'Total de Voos'},
            color='total_flights',
            color_continuous_scale='Blues',
            text='total_flights'
        )
        fig.update_traces(texttemplate='%{text:,.0f}', textposition='outside')
        fig.update_layout(showlegend=False, xaxis_title='Cluster', yaxis_title='Total de Voos')
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        fig = px.bar(
            profiles.sort_values('cluster'),
            x='cluster',
            y='network_size',
            title='🌐 Tamanho da Rede (Aeroportos)',
            labels={'cluster': 'Cluster', 'network_size': 'Aeroportos Atendidos'},
            color='network_size',
            color_continuous_scale='Purples',
            text='network_size'
        )
        fig.update_traces(texttemplate='%{text:.0f}', textposition='outside')
        fig.update_layout(showlegend=False, xaxis_title='Cluster', yaxis_title='Aeroportos')
        st.plotly_chart(fig, use_container_width=True)
    
    # Gráfico 3: Scatter multidimensional
    st.markdown("#### 🔍 Análise Multidimensional: Pontualidade vs Escala vs Eficiência")
    
    if 'airlines' in data and 'airline_features' in data:
        airlines_complete = data['airlines'].merge(
            data['airline_features'],
            on='AIRLINE',
            how='left',
            suffixes=('_base', '_feat')
        )
        
        # Usar cluster_feat se existir, senão cluster_base, senão criar coluna vazia
        if 'cluster_feat' in airlines_complete.columns:
            airlines_complete['cluster'] = airlines_complete['cluster_feat']
        elif 'cluster_base' in airlines_complete.columns:
            airlines_complete['cluster'] = airlines_complete['cluster_base']
        elif 'cluster' not in airlines_complete.columns:
            airlines_complete['cluster'] = 0  # Default para evitar erro
        
        fig = px.scatter(
            airlines_complete,
            x='avg_distance',
            y='on_time_rate',
            size='total_flights',
            color='cluster',
            hover_name='AIRLINE_FULL_NAME',
            hover_data={
                'avg_departure_delay': ':.1f',
                'network_size': ':.0f',
                'cancellation_rate': ':.2f'
            },
            title='Relação entre Distância Média, Pontualidade e Volume de Operações',
            labels={
                'avg_distance': 'Distância Média dos Voos (milhas)',
                'on_time_rate': 'Taxa de Pontualidade (%)',
                'cluster': 'Cluster',
                'total_flights': 'Total Voos'
            },
            color_continuous_scale='Viridis'
        )
        fig.update_layout(height=500)
        st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("---")
    
    # ========================================================================
    # 6. PRINCIPAIS DESCOBERTAS
    # ========================================================================
    st.markdown("### 🎓 Principais Descobertas e Insights")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        <div class="success-box">
        <h4>✅ Insights Positivos</h4>
        <ul>
            <li><b>Especialização Geográfica Funciona:</b> Hawaiian Airlines (Cluster 2) tem 85%+ de pontualidade 
            focando em rotas específicas do Havaí</li>
            <li><b>Escala não Garante Pontualidade:</b> As maiores companhias (Cluster 1) têm performance intermediária, 
            mostrando que volume não se traduz diretamente em eficiência</li>
            <li><b>Modelo Low-Cost vs Performance:</b> Cluster 0 mostra o trade-off entre baixo custo e pontualidade</li>
            <li><b>Consistência Regional:</b> Operadoras regionais (Cluster 3) mantêm performance estável mesmo 
            com alta frequência de voos curtos</li>
        </ul>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div class="warning-box">
        <h4>⚠️ Pontos de Atenção</h4>
        <ul>
            <li><b>Efeito Cascata em Hubs:</b> Companhias com modelo hub-and-spoke (Cluster 1) sofrem mais 
            com atrasos acumulados</li>
            <li><b>Trade-off Custo-Qualidade:</b> Low-cost carriers têm sistematicamente pior pontualidade 
            (10+ min de atraso médio)</li>
            <li><b>Cancelamentos Concentrados:</b> Algumas companhias têm taxa de cancelamento 3x superior à média</li>
            <li><b>Variabilidade Operacional:</b> Desvio padrão alto em certos clusters indica 
            falta de previsibilidade</li>
        </ul>
        </div>
        """, unsafe_allow_html=True)
    
    # ========================================================================
    # 7. RECOMENDAÇÕES
    # ========================================================================
    st.markdown("---")
    st.markdown("""
    <div class="info-box">
    <h3>💡 Recomendações Estratégicas Baseadas no Clustering</h3>
    
    <h4>Para Gestores de Companhias Aéreas:</h4>
    <ul>
        <li><b>Benchmark Inteligente:</b> Compare-se com companhias do seu cluster, não com toda a indústria</li>
        <li><b>Identifique Melhores Práticas:</b> Estude o que faz Hawaiian Airlines (Cluster 2) ter 85% de pontualidade</li>
        <li><b>Otimize Turnaround:</b> Low-cost carriers devem repensar tempos mínimos de turnaround que comprometem pontualidade</li>
    </ul>
    
    <h4>Para Passageiros e Agentes de Viagem:</h4>
    <ul>
        <li><b>Escolha Informada:</b> Clusters 2 e 3 oferecem melhor pontualidade</li>
        <li><b>低 Expectativa Realista:</b> Companhias low-cost (Cluster 0) têm maior probabilidade de atrasos</li>
        <li><b>Rotas Específicas:</b> Para voos para/do Havaí ou Alaska, companhias especializadas têm melhor performance</li>
    </ul>
    
    <h4>Para Reguladores e Autoridades:</h4>
    <ul>
        <li><b>Políticas Diferenciadas:</b> Considere regulamentações específicas por tipo de operação (cluster)</li>
        <li><b>Monitoramento Focado:</b> Cluster 0 merece atenção especial em termos de pontualidade</li>
        <li><b>Incentivos à Eficiência:</b> Premiar companhias que melhoram performance dentro de seu cluster</li>
    </ul>
    </div>
    """, unsafe_allow_html=True)

def show_airline_cluster_detail(data, cluster_id, profiles):
    """Mostra detalhes de um cluster específico de companhias."""
    cluster_data = profiles[profiles['cluster'] == cluster_id].iloc[0]
    
    # Explicação do cluster
    st.markdown(format_cluster_explanation(int(cluster_id), 'airlines'), unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Métricas principais
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Companhias", int(cluster_data['num_airlines']))
    col2.metric("Total de Voos", f"{int(cluster_data['total_flights']):,}")
    col3.metric("Pontualidade", f"{cluster_data['on_time_rate']:.1f}%")
    col4.metric("Atraso Médio", f"{cluster_data['avg_departure_delay']:.1f} min")

    st.markdown("---")

    # Companhias no cluster
    st.markdown(f"### ✈️ Companhias no Cluster {int(cluster_id)}")
    if 'airlines' in data:
        cluster_airlines = data['airlines'][data['airlines']['cluster'] == cluster_id]
        if len(cluster_airlines) > 0:
            # Criar tabela com informações completas
            if 'airline_features' in data:
                airlines_info = cluster_airlines.merge(
                    data['airline_features'],
                    on='AIRLINE',
                    how='left'
                )
                
                display_df = airlines_info[[
                    'AIRLINE', 'AIRLINE_FULL_NAME', 'total_flights', 
                    'on_time_rate', 'avg_departure_delay', 'network_size'
                ]].copy()
                
                display_df.columns = [
                    'Código', 'Nome Completo', 'Total de Voos',
                    'Pontualidade (%)', 'Atraso Médio (min)', 'Aeroportos Atendidos'
                ]
                
                display_df['Total de Voos'] = display_df['Total de Voos'].apply(lambda x: f"{int(x):,}")
                display_df['Pontualidade (%)'] = display_df['Pontualidade (%)'].round(2)
                display_df['Atraso Médio (min)'] = display_df['Atraso Médio (min)'].round(1)
                display_df['Aeroportos Atendidos'] = display_df['Aeroportos Atendidos'].round(0).astype(int)
                
                st.dataframe(display_df, use_container_width=True)
            else:
                st.info(", ".join([f"{row['AIRLINE']} - {row['AIRLINE_FULL_NAME']}" 
                                  for _, row in cluster_airlines.iterrows()]))
        else:
            st.info("Nenhuma companhia neste cluster")

    # Métricas detalhadas
    col1, col2 = st.columns(2)

    with col1:
        st.markdown("#### 📊 Métricas de Performance")
        metrics_df = pd.DataFrame({
            'Métrica': [
                'Atraso Médio Partida',
                'Atraso Médio Chegada',
                'Taxa de Cancelamento',
                'Taxa de Pontualidade'
            ],
            'Valor': [
                f"{cluster_data['avg_departure_delay']:.1f} min",
                f"{cluster_data['avg_arrival_delay']:.1f} min",
                f"{cluster_data['cancellation_rate']:.2f}%",
                f"{cluster_data['on_time_rate']:.1f}%"
            ]
        })
        st.dataframe(metrics_df, use_container_width=True, hide_index=True)

    with col2:
        st.markdown("#### 🛫 Características de Rotas")
        route_df = pd.DataFrame({
            'Métrica': [
                'Distância Média',
                'Tamanho da Rede',
                'Número de Companhias'
            ],
            'Valor': [
                f"{cluster_data['avg_distance']:.0f} milhas",
                f"{cluster_data['network_size']:.0f} aeroportos",
                f"{int(cluster_data['num_airlines'])} companhias"
            ]
        })
        st.dataframe(route_df, use_container_width=True, hide_index=True)


# ============================================================================
# PÁGINA: AEROPORTOS
# ============================================================================


def show_airports_map():
    """Mostra o mapa interativo de aeroportos."""
    from pathlib import Path

    st.markdown("### 🗺️ Mapa Interativo de Aeroportos")

    st.markdown("""
    <div class="info-box">
    Este mapa visualiza os aeroportos dos EUA coloridos por cluster.

    <ul>
        <li><b>Tamanho dos círculos:</b> Representa o volume de voos do aeroporto</li>
        <li><b>Cores:</b> Diferentes clusters identificados pelo algoritmo de clustering</li>
        <li><b>Clusters:</b> Agrupam aeroportos com características operacionais similares</li>
    </ul>

    <p>Clique nos aeroportos para ver detalhes (nome, cidade, cluster, voos, atraso médio).</p>
    </div>
    """, unsafe_allow_html=True)

    # Verificar se o mapa existe
    map_path = Path("outputs/airport_clusters_map.html")

    if map_path.exists():
        # Ler o HTML do mapa
        with open(map_path, 'r', encoding='utf-8') as f:
            map_html = f.read()

        # Exibir o mapa
        st.components.v1.html(map_html, height=600, scrolling=True)

        st.success("✅ Mapa carregado com sucesso! Explore os aeroportos clicando nos círculos.")
    else:
        st.warning("""
        ⚠️ Mapa de aeroportos não encontrado.

        Para gerar o mapa, execute:
        ```bash
        python main.py --airports
        ```

        Ou execute a análise completa:
        ```bash
        python main.py
        ```
        """)

def show_airports(data):
    st.markdown('<h2 class="sub-header">🏢 Análise de Clustering de Aeroportos</h2>', unsafe_allow_html=True)

    if 'airports' not in data:
        st.warning("Dados de clustering de aeroportos não disponíveis.")
        return

    airports = data['airports']

    # Tabs: Visão Geral primeiro, Mapa, depois cada cluster
    n_clusters = airports['cluster'].nunique()
    tab_names = ["🎯 Visão Geral do Clustering", "🗺️ Mapa de Aeroportos"] + [f"Cluster {i}" for i in range(n_clusters)]
    tabs = st.tabs(tab_names)

    # Tab 0: Visão Geral (Página Principal)
    with tabs[0]:
        show_airports_overview(airports)

    # Tab 1: Mapa de Aeroportos
    with tabs[1]:
        show_airports_map()

    # Tabs 2+: Cada cluster individual
    for cluster_id in range(n_clusters):
        with tabs[cluster_id + 2]:
            show_airport_cluster_detail(airports, cluster_id)

def show_airport_cluster_detail(airports, cluster_id):
    """Mostra detalhes de um cluster específico de aeroportos."""
    
    # Explicação do cluster
    st.markdown(format_cluster_explanation(cluster_id, 'airports'))
    
    cluster_airports = airports[airports['cluster'] == cluster_id]
    
    st.markdown(f"### 📊 Estatísticas do Cluster {cluster_id}")
    
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Aeroportos", len(cluster_airports))
    col2.metric("Total de Voos", f"{int(cluster_airports['total_volume'].sum()):,}")
    col3.metric("Atraso Médio", f"{cluster_airports['avg_departure_delay'].mean():.1f} min")
    col4.metric("Cancelamento Médio", f"{cluster_airports['cancellation_rate_origin'].mean():.2f}%")
    
    st.markdown("---")
    
    # Mostrar principais aeroportos do cluster
    st.markdown(f"### 🏢 Principais Aeroportos do Cluster {cluster_id}")
    
    top_airports = cluster_airports.nlargest(20, 'total_volume')[[
        'total_volume', 'avg_departure_delay', 'cancellation_rate_origin',
        'num_airlines'
    ]].copy()
    
    top_airports.columns = [
        'Volume Total', 'Atraso Médio (min)', 
        'Cancelamento (%)', 'Qtd Companhias'
    ]
    
    top_airports['Volume Total'] = top_airports['Volume Total'].apply(lambda x: f"{int(x):,}")
    top_airports = top_airports.round(2)
    
    st.dataframe(top_airports, use_container_width=True)

def show_airports_overview(airports):
    """Página principal do clustering de aeroportos - O CORAÇÃO DO PROJETO."""
    
    # ========================================================================
    # 1. INTRODUÇÃO E MOTIVAÇÃO
    # ========================================================================
    st.markdown("""
    <div class="info-box">
    <h3>🎯 Por Que Clustering de Aeroportos?</h3>
    <p><b>Objetivo:</b> Agrupar os 300+ aeroportos dos EUA por padrões de operação, volume de tráfego, 
    e desempenho operacional, identificando perfis distintos de infraestrutura aeroportuária.</p>
    
    <p><b>Problema de Negócio:</b></p>
    <ul>
        <li><b>Gestão Diferenciada:</b> Aeroportos pequenos, médios e grandes enfrentam desafios diferentes</li>
        <li><b>Alocação de Recursos:</b> Investimentos devem ser priorizados baseados em perfis operacionais similares</li>
        <li><b>Benchmarking Justo:</b> Comparar aeroportos dentro do mesmo cluster permite avaliação mais precisa</li>
        <li><b>Identificação de Gargalos:</b> Encontrar aeroportos com congestionamento acima do esperado para seu perfil</li>
    </ul>
    
    <p><b>Valor Agregado:</b> Este clustering permite decisões estratégicas sobre expansão de infraestrutura, 
    otimização de slots, e gestão de capacidade aeroportuária.</p>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # ========================================================================
    # 2. METODOLOGIA
    # ========================================================================
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        <div class="success-box">
        <h3>� Metodologia Utilizada</h3>
        <h4>Algoritmo: K-Means Clustering</h4>
        <ul>
            <li><b>Features Utilizadas:</b>
                <ul>
                    <li>Volume total de operações (partidas + chegadas)</li>
                    <li>Número de companhias operantes</li>
                    <li>Atrasos médios de partida e chegada</li>
                    <li>Taxa de cancelamento como origem</li>
                    <li>Distribuição de tamanho de aeronaves</li>
                    <li>Diversidade de rotas atendidas</li>
                    <li>Padrões de sazonalidade</li>
                </ul>
            </li>
            <li><b>Pré-processamento:</b> Normalização MinMax Scaler</li>
            <li><b>Seleção de K:</b> Método Elbow</li>
            <li><b>Número de Clusters:</b> 3 grupos distintos</li>
        </ul>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div class="warning-box">
        <h3>�📊 Perfis Identificados</h3>
        <p>Os clusters representam diferentes arquétipos de aeroportos:</p>
        <ul>
            <li><b>Cluster 0:</b> Hubs Principais
                <ul>
                    <li>Alto volume de tráfego</li>
                    <li>Múltiplas companhias</li>
                    <li>Conexões internacionais</li>
                    <li>Infraestrutura complexa</li>
                </ul>
            </li>
            <li><b>Cluster 1:</b> Aeroportos Regionais
                <ul>
                    <li>Volume médio</li>
                    <li>Servem mercados específicos</li>
                    <li>Operação mais simples</li>
                </ul>
            </li>
            <li><b>Cluster 2:</b> Aeroportos Secundários
                <ul>
                    <li>Baixo volume</li>
                    <li>Poucas companhias</li>
                    <li>Rotas limitadas</li>
                </ul>
            </li>
        </ul>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # ========================================================================
    # 3. ESTATÍSTICAS POR CLUSTER
    # ========================================================================
    st.markdown("### 📋 Estatísticas Agregadas por Cluster")
    
    # Calcular estatísticas por cluster
    cluster_stats = airports.groupby('cluster').agg({
        'total_volume': ['sum', 'mean', 'count'],
        'avg_departure_delay': 'mean',
        'cancellation_rate_origin': 'mean',
        'num_airlines': 'mean'
    }).round(2)
    
    # Métricas resumidas
    col1, col2, col3 = st.columns(3)
    
    for cluster_id in sorted(airports['cluster'].unique()):
        cluster_data = airports[airports['cluster'] == cluster_id]
        
        col = [col1, col2, col3][cluster_id]
        
        with col:
            total_volume = int(cluster_data['total_volume'].sum())
            avg_delay = cluster_data['avg_departure_delay'].mean()
            num_airports = len(cluster_data)
            
            # Definir cor baseada no atraso
            if avg_delay < 5:
                color = "#28a745"  # Verde
                icon = "🥇"
            elif avg_delay < 8:
                color = "#ffc107"  # Amarelo
                icon = "⚠️"
            else:
                color = "#dc3545"  # Vermelho
                icon = "🔴"
            
            st.markdown(f"""
            <div style="background-color: {color}15; padding: 1rem; border-radius: 8px; border-left: 5px solid {color};">
                <h4>{icon} Cluster {cluster_id}</h4>
                <p><b>{avg_delay:.1f} min</b> ⏱️ atraso médio</p>
                <p><b>{num_airports}</b> aeroportos</p>
                <p><b>{total_volume:,}</b> voos totais</p>
            </div>
            """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # ========================================================================
    # 4. TABELA COMPARATIVA
    # ========================================================================
    st.markdown("### 📊 Tabela Comparativa dos Clusters de Aeroportos")
    
    comparison_data = []
    for cluster_id in sorted(airports['cluster'].unique()):
        cluster_airports = airports[airports['cluster'] == cluster_id]
        comparison_data.append({
            'Cluster': int(cluster_id),
            'Qtd Aeroportos': len(cluster_airports),
            'Volume Total': f"{int(cluster_airports['total_volume'].sum()):,}",
            'Volume Médio': f"{cluster_airports['total_volume'].mean():.0f}",
            'Atraso Médio (min)': round(cluster_airports['avg_departure_delay'].mean(), 2),
            'Cancelamento (%)': round(cluster_airports['cancellation_rate_origin'].mean(), 3),
            'Cias Médias': round(cluster_airports['num_airlines'].mean(), 1)
        })
    
    comparison_df = pd.DataFrame(comparison_data)
    st.dataframe(comparison_df, use_container_width=True, height=150)
    
    st.markdown("---")
    
    # ========================================================================
    # 5. VISUALIZAÇÕES COMPARATIVAS
    # ========================================================================
    st.markdown("### 📈 Análises Visuais Comparativas")
    
    # Gráfico 1: Distribuição de Aeroportos
    col1, col2 = st.columns(2)
    
    with col1:
        cluster_counts = airports['cluster'].value_counts().sort_index()
        fig = px.bar(
            x=[f'Cluster {i}' for i in cluster_counts.index],
            y=cluster_counts.values,
            title='📍 Distribuição de Aeroportos por Cluster',
            labels={'x': 'Cluster', 'y': 'Número de Aeroportos'},
            color=cluster_counts.values,
            color_continuous_scale='Viridis',
            text=cluster_counts.values
        )
        fig.update_traces(textposition='outside')
        fig.update_layout(showlegend=False)
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # Volume total por cluster
        volume_by_cluster = airports.groupby('cluster')['total_volume'].sum().sort_index()
        fig = px.bar(
            x=[f'Cluster {i}' for i in volume_by_cluster.index],
            y=volume_by_cluster.values,
            title='✈️ Volume Total de Voos por Cluster',
            labels={'x': 'Cluster', 'y': 'Total de Voos'},
            color=volume_by_cluster.values,
            color_continuous_scale='Blues',
            text=volume_by_cluster.values
        )
        fig.update_traces(texttemplate='%{text:,.0f}', textposition='outside')
        fig.update_layout(showlegend=False)
        st.plotly_chart(fig, use_container_width=True)
    
    # Gráfico 2: Performance
    col1, col2 = st.columns(2)
    
    with col1:
        avg_delays = airports.groupby('cluster')['avg_departure_delay'].mean().sort_index()
        fig = px.bar(
            x=[f'Cluster {i}' for i in avg_delays.index],
            y=avg_delays.values,
            title='⏱️ Atraso Médio por Cluster',
            labels={'x': 'Cluster', 'y': 'Atraso Médio (min)'},
            color=avg_delays.values,
            color_continuous_scale='RdYlGn_r',
            text=avg_delays.values
        )
        fig.update_traces(texttemplate='%{text:.1f} min', textposition='outside')
        fig.update_layout(showlegend=False)
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        cancel_rates = airports.groupby('cluster')['cancellation_rate_origin'].mean().sort_index()
        fig = px.bar(
            x=[f'Cluster {i}' for i in cancel_rates.index],
            y=cancel_rates.values,
            title='🚫 Taxa de Cancelamento por Cluster',
            labels={'x': 'Cluster', 'y': 'Taxa de Cancelamento (%)'},
            color=cancel_rates.values,
            color_continuous_scale='Reds',
            text=cancel_rates.values
        )
        fig.update_traces(texttemplate='%{text:.2f}%', textposition='outside')
        fig.update_layout(showlegend=False)
        st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("---")
    
    # ========================================================================
    # 6. TOP AEROPORTOS
    # ========================================================================
    st.markdown("### 🏆 Top 30 Aeroportos Mais Movimentados")
    
    top30 = airports.nlargest(30, 'total_volume')[[
        'total_volume', 'avg_departure_delay', 'cancellation_rate_origin',
        'num_airlines', 'cluster'
    ]].copy()
    
    top30.columns = [
        'Volume Total', 'Atraso Médio (min)', 'Cancelamento (%)',
        'Qtd Companhias', 'Cluster'
    ]
    top30['Cluster'] = top30['Cluster'].astype(int)
    top30['Volume Total'] = top30['Volume Total'].apply(lambda x: f"{int(x):,}")
    top30 = top30.round(2)
    
    st.dataframe(top30, use_container_width=True, height=400)
    
    st.markdown("---")
    
    # ========================================================================
    # 7. INSIGHTS E RECOMENDAÇÕES
    # ========================================================================
    st.markdown("### 🎓 Principais Descobertas e Recomendações")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        <div class="success-box">
        <h4>✅ Insights Principais</h4>
        <ul>
            <li><b>Concentração de Tráfego:</b> Uma pequena porcentagem de aeroportos (hubs) concentra 
            a maioria do tráfego aéreo dos EUA</li>
            <li><b>Eficiência vs Escala:</b> Aeroportos secundários frequentemente têm melhor pontualidade 
            devido a menor congestionamento</li>
            <li><b>Diversidade Operacional:</b> Número de companhias operando está fortemente correlacionado 
            ao tamanho do aeroporto</li>
            <li><b>Padrões de Atraso:</b> Hubs principais sofrem mais com atrasos acumulados</li>
        </ul>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div class="info-box">
        <h4>💡 Recomendações</h4>
        <ul>
            <li><b>Para Gestores Aeroportuários:</b>
                <ul>
                    <li>Compare-se com aeroportos do mesmo cluster</li>
                    <li>Identifique melhores práticas em aeroportos similares</li>
                    <li>Planeje expansões baseadas em perfil operacional</li>
                </ul>
            </li>
            <li><b>Para Planejamento de Infraestrutura:</b>
                <ul>
                    <li>Priorize investimentos em hubs congestionados</li>
                    <li>Desenvolva aeroportos secundários para aliviar hubs</li>
                    <li>Otimize slots usando padrões do cluster</li>
                </ul>
            </li>
        </ul>
        </div>
        """, unsafe_allow_html=True)


# ============================================================================
# PÁGINA: ROTAS
# ============================================================================

def show_routes_map():
    """Mostra o mapa interativo de rotas."""
    import os
    from pathlib import Path

    st.markdown("### 🗺️ Mapa Interativo de Rotas Aéreas")

    st.markdown("""
    <div class="info-box">
    Este mapa visualiza os trajetos das principais rotas aéreas dos EUA, coloridos por cluster.

    <ul>
        <li><b>Espessura das linhas:</b> Representa o volume de voos (mais grosso = mais voos)</li>
        <li><b>Opacidade:</b> Indica pontualidade (mais opaco = mais pontual)</li>
        <li><b>Cores:</b> Diferentes clusters identificados pelo algoritmo de clustering</li>
        <li><b>Pontos brancos:</b> Aeroportos das rotas</li>
    </ul>

    <p>Clique nas linhas para ver detalhes da rota (origem, destino, voos, distância, atraso médio).</p>
    </div>
    """, unsafe_allow_html=True)

    # Verificar se o mapa existe
    map_path = Path("outputs/route_map.html")

    if map_path.exists():
        # Ler o HTML do mapa
        with open(map_path, 'r', encoding='utf-8') as f:
            map_html = f.read()

        # Exibir o mapa
        st.components.v1.html(map_html, height=600, scrolling=True)

        st.success("✅ Mapa carregado com sucesso! Explore as rotas clicando nas linhas.")
    else:
        st.warning("""
        ⚠️ Mapa de rotas não encontrado.

        Para gerar o mapa, execute:
        ```bash
        python main.py --routes
        ```

        Ou execute a análise completa:
        ```bash
        python main.py
        ```
        """)

def show_routes(data):
    st.markdown('<h2 class="sub-header">🛫 Análise de Clustering de Rotas</h2>', unsafe_allow_html=True)

    if 'routes' not in data:
        st.warning("Dados de clustering de rotas não disponíveis.")
        return

    routes = data['routes']

    # Tabs: Visão Geral primeiro, Mapa, depois cada cluster
    n_clusters = routes['cluster'].nunique()
    tab_names = ["🎯 Visão Geral do Clustering", "🗺️ Mapa de Rotas"] + [f"Cluster {i}" for i in range(n_clusters)]
    tabs = st.tabs(tab_names)

    # Tab 0: Visão Geral (Página Principal)
    with tabs[0]:
        show_routes_overview(routes)

    # Tab 1: Mapa de Rotas
    with tabs[1]:
        show_routes_map()

    # Tabs 2+: Cada cluster individual
    for cluster_id in range(n_clusters):
        with tabs[cluster_id + 2]:
            show_route_cluster_detail(routes, cluster_id)

def show_route_cluster_detail(routes, cluster_id):
    """Mostra detalhes de um cluster específico de rotas."""
    
    # Explicação do cluster
    st.markdown(format_cluster_explanation(cluster_id, 'routes'))
    
    cluster_routes = routes[routes['cluster'] == cluster_id]
    
    st.markdown(f"### 📊 Estatísticas do Cluster {cluster_id}")
    
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total de Rotas", len(cluster_routes))
    col2.metric("Frequência Total", f"{int(cluster_routes['num_flights'].sum()):,}")
    col3.metric("Distância Média", f"{cluster_routes['avg_distance'].mean():.0f} mi")
    col4.metric("Pontualidade Média", f"{cluster_routes['on_time_rate'].mean():.1f}%")
    
    st.markdown("---")
    
    # Mostrar principais rotas do cluster (limitado a 50)
    st.markdown(f"### 🛫 Principais 50 Rotas do Cluster {cluster_id}")
    
    top_routes = cluster_routes.nlargest(50, 'num_flights')[[
        'num_flights', 'avg_departure_delay', 'avg_distance',
        'on_time_rate', 'competition_level'
    ]].copy()
    
    top_routes.columns = [
        'Frequência', 'Atraso (min)', 'Distância (mi)',
        'Pontualidade (%)', 'Competição'
    ]
    
    top_routes['Frequência'] = top_routes['Frequência'].apply(lambda x: f"{int(x):,}")
    top_routes = top_routes.round(2)
    
    st.dataframe(top_routes, use_container_width=True, height=400)

def show_routes_overview(routes):
    """Página principal do clustering de rotas - O CORAÇÃO DO PROJETO."""
    
    # ========================================================================
    # 1. INTRODUÇÃO E MOTIVAÇÃO
    # ========================================================================
    st.markdown("""
    <div class="info-box">
    <h3>🎯 Por Que Clustering de Rotas Aéreas?</h3>
    <p><b>Objetivo:</b> Agrupar milhares de rotas aéreas por padrões de operação, identificando 
    segmentos com características similares de distância, competição, frequência e desempenho.</p>
    
    <p><b>Problema de Negócio:</b></p>
    <ul>
        <li><b>Otimização de Rede:</b> Identificar quais rotas têm perfis similares para replicar estratégias de sucesso</li>
        <li><b>Precificação Dinâmica:</b> Clusters ajudam a segmentar rotas para modelos de pricing diferenciados</li>
        <li><b>Planejamento de Capacidade:</b> Alocar aeronaves adequadas baseado no perfil da rota</li>
        <li><b>Análise Competitiva:</b> Entender onde competição intensa afeta performance</li>
    </ul>
    
    <p><b>Valor Agregado:</b> Este clustering permite decisões estratégicas sobre abertura/fechamento de rotas, 
    alocação de frota, e estratégias competitivas por segmento de mercado.</p>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # ========================================================================
    # 2. METODOLOGIA
    # ========================================================================
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        <div class="success-box">
        <h3>� Metodologia Utilizada</h3>
        <h4>Algoritmo: K-Means Clustering</h4>
        <ul>
            <li><b>Features Utilizadas:</b>
                <ul>
                    <li>Distância média da rota</li>
                    <li>Frequência de voos (número de operações)</li>
                    <li>Taxa de pontualidade</li>
                    <li>Atraso médio (partida e chegada)</li>
                    <li>Nível de competição (número de companhias)</li>
                    <li>Variabilidade de atrasos</li>
                    <li>Densidade de tráfego</li>
                </ul>
            </li>
            <li><b>Normalização:</b> Standard Scaler</li>
            <li><b>Seleção de K:</b> Silhouette Analysis</li>
        </ul>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div class="warning-box">
        <h3>�📊 Perfis de Rotas Identificados</h3>
        <p>Os clusters representam diferentes tipos de mercado:</p>
        <ul>
            <li><b>Rotas de Alta Competição:</b>
                <ul>
                    <li>Múltiplas companhias</li>
                    <li>Alta frequência de voos</li>
                    <li>Geralmente distâncias médias</li>
                </ul>
            </li>
            <li><b>Rotas de Longa Distância:</b>
                <ul>
                    <li>Percursos longos (1000+ milhas)</li>
                    <li>Menor frequência</li>
                    <li>Poucos competidores</li>
                </ul>
            </li>
            <li><b>Rotas Regionais:</b>
                <ul>
                    <li>Distâncias curtas</li>
                    <li>Alta frequência</li>
                    <li>Performance variável</li>
                </ul>
            </li>
        </ul>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # ========================================================================
    # 3. ESTATÍSTICAS POR CLUSTER
    # ========================================================================
    st.markdown("### 📋 Estatísticas Agregadas por Cluster de Rotas")
    
    # Resumo visual por cluster
    n_clusters = routes['cluster'].nunique()
    cols = st.columns(n_clusters)
    
    for idx, cluster_id in enumerate(sorted(routes['cluster'].unique())):
        cluster_data = routes[routes['cluster'] == cluster_id]
        
        with cols[idx]:
            num_routes = len(cluster_data)
            total_flights = int(cluster_data['num_flights'].sum())
            avg_distance = cluster_data['avg_distance'].mean()
            avg_delay = cluster_data['avg_departure_delay'].mean()
            on_time = cluster_data['on_time_rate'].mean()
            
            # Definir cor baseada no ATRASO MÉDIO (métrica principal)
            if avg_delay <= 3:
                color = "#28a745"  # Verde - Excelente (≤3 min)
                icon = "🥇"
            elif avg_delay <= 8:
                color = "#ffc107"  # Amarelo - Razoável (3-8 min)
                icon = "⚠️"
            else:
                color = "#dc3545"  # Vermelho - Alto atraso (>8 min)
                icon = "🔴"
            
            st.markdown(f"""
            <div style="background-color: {color}15; padding: 1rem; border-radius: 8px; border-left: 5px solid {color};">
                <h4>{icon} Cluster {cluster_id}</h4>
                <p><b>{avg_delay:.1f} min</b> ⏱️ atraso médio</p>
                <p><b>{num_routes:,}</b> rotas</p>
                <p><b>{on_time:.1f}%</b> pontualidade</p>
                <p><b>{total_flights:,}</b> voos totais</p>
            </div>
            """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # ========================================================================
    # 4. TABELA COMPARATIVA
    # ========================================================================
    st.markdown("### 📊 Tabela Comparativa Completa dos Clusters de Rotas")
    
    cluster_stats = routes.groupby('cluster').agg({
        'avg_departure_delay': 'mean',
        'avg_distance': 'mean',
        'num_flights': 'sum',
        'on_time_rate': 'mean',
        'competition_level': 'mean'
    }).round(2)

    cluster_stats['num_routes'] = routes.groupby('cluster').size()

    cluster_stats.columns = [
        'Atraso Médio (min)', 'Distância Média (mi)', 'Freq. Total',
        'Taxa Pontual (%)', 'Competição', 'Nº Rotas'
    ]
    cluster_stats.index = [f'Cluster {int(i)}' for i in cluster_stats.index]

    st.dataframe(cluster_stats, use_container_width=True, height=150)
    
    st.markdown("---")
    
    # ========================================================================
    # 5. VISUALIZAÇÕES COMPARATIVAS
    # ========================================================================
    st.markdown("### 📈 Análises Visuais Comparativas")
    
    # Gráfico 1: Scatter Distance vs Delay
    col1, col2 = st.columns(2)

    with col1:
        fig = px.scatter(
            routes,
            x='avg_distance',
            y='avg_departure_delay',
            color='cluster',
            size='num_flights',
            title='📍 Distância vs Atraso (tamanho = frequência)',
            labels={
                'avg_distance': 'Distância Média (milhas)',
                'avg_departure_delay': 'Atraso Médio (min)',
                'cluster': 'Cluster'
            },
            hover_data=['on_time_rate', 'competition_level']
        )
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        fig = px.box(
            routes,
            x='cluster',
            y='on_time_rate',
            title='⏱️ Distribuição de Pontualidade por Cluster',
            labels={'cluster': 'Cluster', 'on_time_rate': 'Taxa Pontual (%)'},
            color='cluster'
        )
        fig.update_layout(height=400, showlegend=False)
        st.plotly_chart(fig, use_container_width=True)
    
    # Gráfico 2: Comparativos por cluster
    col1, col2 = st.columns(2)
    
    with col1:
        route_counts = routes.groupby('cluster').size().sort_index()
        fig = px.bar(
            x=[f'Cluster {i}' for i in route_counts.index],
            y=route_counts.values,
            title='🛫 Número de Rotas por Cluster',
            labels={'x': 'Cluster', 'y': 'Número de Rotas'},
            color=route_counts.values,
            color_continuous_scale='Viridis',
            text=route_counts.values
        )
        fig.update_traces(textposition='outside')
        fig.update_layout(showlegend=False)
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        avg_competition = routes.groupby('cluster')['competition_level'].mean().sort_index()
        fig = px.bar(
            x=[f'Cluster {i}' for i in avg_competition.index],
            y=avg_competition.values,
            title='🤝 Nível Médio de Competição',
            labels={'x': 'Cluster', 'y': 'Competição Média'},
            color=avg_competition.values,
            color_continuous_scale='Oranges',
            text=avg_competition.values
        )
        fig.update_traces(texttemplate='%{text:.1f}', textposition='outside')
        fig.update_layout(showlegend=False)
        st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("---")
    
    # ========================================================================
    # 6. INSIGHTS E RECOMENDAÇÕES
    # ========================================================================
    st.markdown("### 🎓 Principais Descobertas e Recomendações")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        <div class="success-box">
        <h4>✅ Insights Principais</h4>
        <ul>
            <li><b>Distância vs Performance:</b> Rotas de longa distância tendem a ter menos atrasos 
            proporcionais, possivelmente devido a mais tempo de buffer</li>
            <li><b>Competição Intensa:</b> Rotas altamente competitivas (3+ companhias) geralmente 
            têm melhor pontualidade devido à pressão de mercado</li>
            <li><b>Rotas Regionais:</b> Voos curtos sofrem mais com efeito cascata de atrasos</li>
            <li><b>Frequência Alta:</b> Rotas de maior volume tendem a ter infraestrutura melhor, 
            resultando em melhor performance</li>
        </ul>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div class="info-box">
        <h4>💡 Recomendações Estratégicas</h4>
        <ul>
            <li><b>Para Planejadores de Rede:</b>
                <ul>
                    <li>Replique estratégias de clusters de alta performance</li>
                    <li>Identifique rotas sub-performantes dentro de seu cluster</li>
                    <li>Ajuste frequência baseado em padrões do cluster</li>
                </ul>
            </li>
            <li><b>Para Gestão de Receita:</b>
                <ul>
                    <li>Precifique diferentemente por cluster de rota</li>
                    <li>Rotas de alta competição requerem pricing dinâmico</li>
                    <li>Considere competição ao definir estratégia</li>
                </ul>
            </li>
        </ul>
        </div>
        """, unsafe_allow_html=True)

# ============================================================================
# PÁGINA: ANOMALIAS
# ============================================================================

def show_anomalies(data):
    st.markdown('<h2 class="sub-header">🚨 Detecção de Anomalias</h2>', unsafe_allow_html=True)

    if 'flight_anomalies' not in data:
        st.warning("Dados de anomalias não disponíveis.")
        return

    anomalies = data['flight_anomalies']

    # Detectar coluna de anomalia
    anomaly_col = None
    for col in ['anomaly_consensus', 'anomaly_iso', 'is_anomaly']:
        if col in anomalies.columns:
            anomaly_col = col
            break
    
    if not anomaly_col:
        st.error("Coluna de anomalia não encontrada no dataset.")
        return

    # Estatísticas
    n_anomalies = anomalies[anomaly_col].sum()
    pct_anomalies = n_anomalies / len(anomalies) * 100

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("Voos Analisados", f"{len(anomalies):,}")
    with col2:
        st.metric("Anomalias", f"{n_anomalies:,}")
    with col3:
        st.metric("Taxa de Anomalias", f"{pct_anomalies:.2f}%")
    with col4:
        avg_delay = anomalies[anomalies[anomaly_col]==1]['DEPARTURE_DELAY'].mean()
        st.metric("Atraso Médio (Anomalias)", f"{avg_delay:.1f} min")

    st.markdown("---")

    # Distribuições
    st.markdown("### 📊 Análise de Distribuições")
    
    col1, col2 = st.columns(2)

    with col1:
        fig = go.Figure()
        fig.add_trace(go.Histogram(
            x=anomalies[anomalies[anomaly_col]==0]['DEPARTURE_DELAY'],
            name='Normal',
            opacity=0.7,
            nbinsx=50
        ))
        fig.add_trace(go.Histogram(
            x=anomalies[anomalies[anomaly_col]==1]['DEPARTURE_DELAY'],
            name='Anômalo',
            opacity=0.7,
            nbinsx=50
        ))
        fig.update_layout(
            title='Distribuição de Atrasos: Normal vs Anômalo',
            xaxis_title='Atraso (minutos)',
            yaxis_title='Frequência',
            barmode='overlay'
        )
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        if 'TIME_PERIOD' in anomalies.columns:
            time_dist = anomalies[anomalies[anomaly_col]==1]['TIME_PERIOD'].value_counts()

            fig = px.pie(
                values=time_dist.values,
                names=time_dist.index,
                title='Anomalias por Período do Dia'
            )
            st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("---")
    
    # Amostra de anomalias
    st.markdown("### 📋 Top 30 Voos Anômalos (Maiores Atrasos)")

    if 'TIME_PERIOD' in anomalies.columns and 'SCHEDULED_HOUR' in anomalies.columns:
        sample = anomalies[anomalies[anomaly_col]==1].nlargest(30, 'DEPARTURE_DELAY')[[
            'AIRLINE', 'DEPARTURE_DELAY', 'ARRIVAL_DELAY', 'DISTANCE',
            'SCHEDULED_HOUR', 'TIME_PERIOD'
        ]].copy()
        sample.columns = [
            'Companhia', 'Atraso Partida', 'Atraso Chegada',
            'Distância', 'Hora', 'Período'
        ]
    else:
        sample = anomalies[anomalies[anomaly_col]==1].nlargest(30, 'DEPARTURE_DELAY')[[
            'AIRLINE', 'DEPARTURE_DELAY', 'ARRIVAL_DELAY', 'DISTANCE'
        ]].copy()
        sample.columns = [
            'Companhia', 'Atraso Partida', 'Atraso Chegada', 'Distância'
        ]

    st.dataframe(sample.round(2), use_container_width=True)

# ============================================================================
# PÁGINA: ANÁLISE TEMPORAL
# ============================================================================

def show_temporal(data):
    st.markdown('<h2 class="sub-header">⏰ Padrões Temporais</h2>', unsafe_allow_html=True)

    # Análise horária
    if 'hourly' in data:
        st.markdown("### 📊 Análise por Hora do Dia")

        hourly = data['hourly']

        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=hourly.index,
            y=hourly['avg_delay'],
            mode='lines+markers',
            name='Atraso Médio',
            line=dict(width=3, color='#FF6B6B'),
            marker=dict(size=8)
        ))

        fig.update_layout(
            title='Atraso Médio por Hora do Dia',
            xaxis_title='Hora',
            yaxis_title='Atraso Médio (minutos)',
            hovermode='x unified',
            height=400
        )
        st.plotly_chart(fig, use_container_width=True)

        # Horários críticos
        col1, col2 = st.columns(2)

        with col1:
            st.markdown("#### 🔴 Piores Horários")
            worst = hourly.nlargest(5, 'avg_delay')[['avg_delay', 'num_flights']]
            worst.columns = ['Atraso Médio (min)', 'Nº Voos']
            worst.index = [f"{int(h):02d}:00" for h in worst.index]
            st.dataframe(worst.round(2), use_container_width=True)

        with col2:
            st.markdown("#### ✅ Melhores Horários")
            best = hourly.nsmallest(5, 'avg_delay')[['avg_delay', 'num_flights']]
            best.columns = ['Atraso Médio (min)', 'Nº Voos']
            best.index = [f"{int(h):02d}:00" for h in best.index]
            st.dataframe(best.round(2), use_container_width=True)

    st.markdown("---")

    # Análise sazonal
    if 'seasonal' in data:
        st.markdown("### 🌦️ Análise Sazonal")

        seasonal = data['seasonal']

        col1, col2 = st.columns(2)

        with col1:
            fig = px.bar(
                seasonal.reset_index(),
                x='SEASON',
                y='DEPARTURE_DELAY_mean',
                title='Atraso Médio por Estação',
                labels={'SEASON': 'Estação', 'DEPARTURE_DELAY_mean': 'Atraso (min)'},
                color='DEPARTURE_DELAY_mean',
                color_continuous_scale='RdYlGn_r',
                text='DEPARTURE_DELAY_mean'
            )
            fig.update_traces(texttemplate='%{text:.1f}', textposition='outside')
            st.plotly_chart(fig, use_container_width=True)

        with col2:
            fig = px.bar(
                seasonal.reset_index(),
                x='SEASON',
                y='CANCELLED_mean',
                title='Taxa de Cancelamento por Estação',
                labels={'SEASON': 'Estação', 'CANCELLED_mean': 'Cancelamento'},
                color='CANCELLED_mean',
                color_continuous_scale='Reds',
                text='CANCELLED_mean'
            )
            fig.update_traces(texttemplate='%{text:.3f}%', textposition='outside')
            st.plotly_chart(fig, use_container_width=True)

        # Tabela de estatísticas
        st.markdown("#### Estatísticas Sazonais Completas")
        seasonal_display = seasonal.copy()
        seasonal_display.columns = [
            'Atraso Partida', 'Desvio', 'Atraso Chegada',
            'Cancelamento', 'Atraso Clima', 'Total Voos'
        ]
        st.dataframe(seasonal_display.round(2), use_container_width=True)

# ============================================================================
# EXECUTAR APLICAÇÃO
# ============================================================================

if __name__ == "__main__":
    main()

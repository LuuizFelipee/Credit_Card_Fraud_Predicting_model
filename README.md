# Detector de Fraudes em Transações de Crédito

Projeto acadêmico de Inteligência Artificial para identificar possíveis fraudes em transações de cartão de crédito. A solução segue o processo CRISP-DM e inclui um notebook com análise exploratória e comparação de modelos, além de uma aplicação web interativa desenvolvida com Streamlit.

> Esta demonstração não deve ser usada isoladamente para bloquear transações reais. Decisões financeiras exigem validação adicional, monitoramento contínuo e revisão humana.

## Funcionalidades

- Interface web para informar os atributos de uma transação.
- Estimativa da probabilidade de fraude.
- Classificação como **Possível fraude** ou **Não fraude**.
- Uso de um limiar de decisão otimizado para F1-score.
- Notebook documentado seguindo as etapas da CRISP-DM.
- Pipeline completo de pré-processamento e modelagem em um artefato `joblib`.

## Tecnologias

- Python
- Streamlit
- pandas e NumPy
- scikit-learn
- LightGBM
- Matplotlib
- Joblib
- Jupyter Notebook

## Estrutura do projeto

```text
.
├── app.py                                  # Aplicação Streamlit
├── projeto_crisp_dm_fraude_credito.ipynb  # Análise e treinamento
├── modelo_fraude_credito.joblib           # Modelo e metadados
├── train.csv                               # Dados rotulados de treinamento
├── test.csv                                # Dados sem rótulo para previsão
├── requirements.txt                        # Dependências do projeto
└── README.md
```

## Base de dados

Os dados fornecidos possuem atributos como valor da transação, histórico recente, distância da residência, idade do cartão, categoria do estabelecimento, método de autenticação e indicadores de risco.

- `train.csv`: 699.960 registros e 26 colunas, incluindo o alvo `is_fraud`.
- `test.csv`: 299.984 registros e 25 colunas, sem a coluna `is_fraud`.
- `id`: identificador removido do treinamento por não representar uma característica da transação.

A base é desbalanceada: aproximadamente 98% dos registros pertencem à classe não fraude e 2% à classe fraude.

## Metodologia

O notebook implementa as fases da CRISP-DM:

1. compreensão do negócio e definição do problema;
2. exploração da distribuição dos dados e da variável-alvo;
3. preparação de atributos numéricos, categóricos e booleanos;
4. comparação entre Regressão Logística e LightGBM;
5. avaliação em validação e escolha do melhor modelo;
6. treinamento final e exportação do artefato;
7. discussão das limitações e próximos passos.

O pré-processamento inclui:

- imputação pela mediana para variáveis numéricas;
- imputação pelo valor mais frequente para variáveis categóricas e booleanas;
- padronização das variáveis numéricas;
- codificação one-hot das variáveis categóricas;
- tratamento de classes com balanceamento por peso.

O limiar padrão de classificação está armazenado no modelo. Neste projeto, o melhor limiar foi calculado na validação por meio da busca que maximiza o F1-score.

## Modelo

O artefato `modelo_fraude_credito.joblib` contém:

- pipeline completo de pré-processamento e classificação;
- nome do modelo selecionado;
- limiar de decisão;
- lista das variáveis de entrada;
- categorias conhecidas;
- valores padrão usados pela interface;
- métricas registradas na validação.

O modelo selecionado no treinamento foi a **Regressão Logística**. Os resultados da avaliação de validação foram:

| Métrica | Valor |
|---|---:|
| ROC-AUC | 0.9401 |
| PR-AUC | 0.4939 |
| Precisão | 0.5338 |
| Recall | 0.4525 |
| F1-score | 0.4898 |
| Acurácia | 0.9843 |
| Limiar | 0.955 |

A ROC-AUC isolada não é suficiente para concluir a qualidade em uma base desbalanceada. Assim, o projeto considera também PR-AUC, precisão, recall e F1-score.

## Instalação

### Pré-requisitos

- Python 3.10 ou superior
- `pip`
- Ambiente virtual recomendado

### Configuração no Windows

Na raiz do projeto, execute:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Se o PowerShell bloquear a ativação do ambiente virtual, use:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.venv\Scripts\Activate.ps1
```

## Execução da aplicação

Com o ambiente virtual ativo, execute:

```powershell
streamlit run app.py
```

O Streamlit mostrará no terminal o endereço local da aplicação, normalmente `http://localhost:8501`.

## Uso

1. Abra a aplicação no navegador.
2. Ajuste os campos da transação.
3. Clique em **Analisar transação**.
4. Consulte a classificação, a probabilidade estimada e o limiar aplicado.

Valores ausentes ou não previstos não devem ser interpretados como confirmação de legitimidade ou fraude.

## Executar o notebook

Para abrir o notebook no Jupyter:

```powershell
python -m pip install jupyter
jupyter notebook projeto_crisp_dm_fraude_credito.ipynb
```

Execute as células de cima para baixo. As etapas de treinamento podem exigir memória e tempo de processamento devido ao tamanho dos arquivos CSV.

## Limitações

- Os resultados dependem da distribuição e da qualidade da base fornecida.
- A base sintética pode não representar todos os padrões de fraude existentes no mundo real.
- Um falso negativo pode permitir uma transação fraudulenta; um falso positivo pode gerar atrito ao cliente.
- Probabilidades do modelo não são evidência definitiva de fraude.
- Novos tipos de estabelecimento, métodos de autenticação ou dispositivos podem não ser conhecidos pelo modelo.
- O desempenho deve ser monitorado e recalibrado quando os dados mudarem.

## Próximos passos

- realizar validação temporal em vez de aleatória;
- comparar novos modelos e métodos de calibração;
- investigar custo assimétrico de falsos positivos e falsos negativos;
- avaliar métricas por região, canal, faixa de valor e segmento de cliente;
- implementar monitoramento de deriva e de distribuição das características;
- adicionar explicabilidade com técnicas como SHAP;
- incorporar revisão humana e retreinamento periódico.

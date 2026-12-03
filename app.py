import streamlit as st
import pandas as pd
import joblib
from pathlib import Path

st.set_page_config(page_title="Detector de Fraudes de Crédito", page_icon="💳", layout="wide")
st.title("💳 Detector de Fraudes em Transações de Crédito")
st.caption("Demonstração acadêmica — modelo treinado com a base fornecida.")

@st.cache_resource
def carregar_modelo():
    return joblib.load(Path(__file__).with_name("modelo_fraude_credito.joblib"))

artefato = carregar_modelo()
modelo = artefato["model"]
limiar = artefato["threshold"]
valores_padrao = artefato["defaults"]
colunas_numericas = artefato["numeric_cols"]
colunas_categoricas = artefato["categorical_cols"]
colunas_booleanas = artefato["boolean_cols"]

nomes = {'amount_usd': 'Valor da transação (USD)', 'hours_since_last_txn': 'Horas desde a última transação', 'txn_count_last_24h': 'Quantidade de transações nas últimas 24h', 'distance_from_home_km': 'Distância de casa (km)', 'card_age_months': 'Tempo de existência do cartão (meses)', 'customer_age': 'Idade do cliente', 'account_balance_usd': 'Saldo da conta (USD)', 'cvv_retry_count': 'Tentativas de CVV', 'velocity_score': 'Pontuação de velocidade', 'time_of_day_hour': 'Hora da transação', 'day_of_week': 'Dia da semana (0 = segunda-feira)', 'merchant_risk_score': 'Risco do estabelecimento', 'prior_disputes': 'Disputas anteriores', 'merchant_category': 'Categoria do estabelecimento', 'card_type': 'Tipo de cartão', 'auth_method': 'Método de autenticação', 'channel': 'Canal da transação', 'device_type': 'Tipo de dispositivo', 'is_foreign_transaction': 'Transação internacional', 'is_new_merchant': 'Estabelecimento novo', 'used_vpn': 'Uso de VPN', 'ip_country_mismatch': 'País do IP diferente do esperado', 'billing_shipping_mismatch': 'Endereço de cobrança diferente do envio', 'is_ai_generated_scam_attempt': 'Indício de golpe gerado por IA'}
ajudas = {'velocity_score': 'Pontuação de velocidade registrada na base.', 'merchant_risk_score': 'Pontuação de risco atribuída ao estabelecimento.', 'day_of_week': 'Na base: 0 representa segunda-feira; 6 representa domingo.', 'time_of_day_hour': 'Hora do dia, de 0 a 23.'}

st.info(
    f"Modelo: **{artefato['model_name']}** | "
    f"Limiar de decisão: **{limiar:.3f}**. "
    "A probabilidade é uma estimativa do classificador, não uma confirmação bancária."
)

with st.form("formulario_transacao"):
    st.subheader("Características da transação")
    st.write("Altere os campos abaixo e clique em **Analisar transação**.")
    valores = {}
    coluna_esquerda, coluna_direita = st.columns(2)

    for i, coluna in enumerate(artefato["feature_columns"]):
        recipiente = coluna_esquerda if i % 2 == 0 else coluna_direita
        rotulo = nomes.get(coluna, coluna.replace("_", " ").capitalize())
        with recipiente:
            if coluna in colunas_numericas:
                valor = float(valores_padrao[coluna])
                if coluna in ["txn_count_last_24h", "card_age_months", "customer_age",
                              "cvv_retry_count", "time_of_day_hour", "day_of_week", "prior_disputes"]:
                    valores[coluna] = st.number_input(
                        rotulo, value=int(round(valor)), step=1,
                        help=ajudas.get(coluna)
                    )
                else:
                    valores[coluna] = st.number_input(
                        rotulo, value=valor, format="%.2f",
                        help=ajudas.get(coluna)
                    )
            elif coluna in colunas_booleanas:
                valores[coluna] = st.checkbox(
                    rotulo, value=bool(valores_padrao[coluna]),
                    help=ajudas.get(coluna)
                )
            else:
                opcoes = artefato["categories"].get(coluna, [str(valores_padrao[coluna])])
                valor_padrao = str(valores_padrao[coluna])
                indice = opcoes.index(valor_padrao) if valor_padrao in opcoes else 0
                valores[coluna] = st.selectbox(
                    rotulo, opcoes, index=indice,
                    help=ajudas.get(coluna)
                )

    enviado = st.form_submit_button("Analisar transação", type="primary")

if enviado:
    linha = pd.DataFrame([valores], columns=artefato["feature_columns"])
    for coluna in colunas_booleanas:
        linha[coluna] = linha[coluna].astype("int64")

    probabilidade = float(modelo.predict_proba(linha)[0, 1])
    previsao = int(probabilidade >= limiar)

    st.divider()
    st.subheader("Resultado da análise")
    resultado, indicador = st.columns(2)
    with resultado:
        if previsao:
            st.error("⚠️ Classificação: POSSÍVEL FRAUDE")
        else:
            st.success("✅ Classificação: NÃO FRAUDE")
    with indicador:
        st.metric("Probabilidade estimada de fraude", f"{probabilidade*100:.2f}%")
        st.progress(min(max(probabilidade, 0.0), 1.0))

    st.caption(
        f"Regra aplicada: probabilidade ≥ {limiar:.3f} → fraude; "
        f"caso contrário → não fraude. O limiar foi escolhido na validação "
        "para maximizar o F1-score."
    )
    st.warning(
        "Uso educacional: esta aplicação não deve ser usada isoladamente para "
        "bloquear transações reais. Decisões financeiras exigem validação, "
        "monitoramento, análise de vieses e revisão humana."
    )

with st.expander("Sobre o modelo e suas limitações"):
    st.markdown(
        "- Os dados de treino contêm o rótulo `is_fraud`; o arquivo de teste não contém esse rótulo.\n"
        "- O atributo `id` foi removido do treinamento por ser identificador.\n"
        "- A base é altamente desbalanceada; por isso, acurácia isolada não é suficiente.\n"
        "- A probabilidade depende da distribuição e da qualidade dos dados usados no treinamento."
    )

from pathlib import Path
import json

import joblib
import pandas as pd
import streamlit as st
from math import isfinite
import random

from opcoes import CAMPOS
from escala import FONTE_ESCALA, identificar_faixa, obter_tabela
from referencias import buscar_referencia

st.set_page_config(
    page_title="Proficiência em Matemática | Saeb Maranhão",
    page_icon=":material/school:",
    layout="wide",
)

RAIZ = Path(__file__).resolve().parents[1]
PASTA_MODELOS = RAIZ / "models"


@st.cache_resource
def carregar_artefatos():
    # Reutiliza os arquivos exportados, sem executar treinamento.
    modelo = joblib.load(PASTA_MODELOS / "ridge_saeb_2023.joblib")

    with (PASTA_MODELOS / "metadados.json").open(encoding="utf-8") as arquivo:
        metadados = json.load(arquivo)

    with (PASTA_MODELOS / "incerteza_ridge.json").open(encoding="utf-8") as arquivo:
        incerteza = json.load(arquivo)

    # Impede a exibição de uma faixa inválida ou de outro modelo.
    raio = float(incerteza["raio_pontos"])
    if not isfinite(raio) or raio <= 0:
        raise ValueError("O raio da margem de erro estimada deve ser positivo e finito.")

    if (
        incerteza["modelo"] != metadados["modelo"]
        or incerteza["alpha_ridge"] != metadados["alpha"]
    ):
        raise ValueError("A margem de erro estimada não corresponde ao modelo carregado.")

    return modelo, metadados, incerteza

def preencher_perfil_aleatorio():
    """Preenche os campos com opções aleatórias."""
    for nome, campo in CAMPOS.items():
        st.session_state[nome] = random.choice(
            list(campo["opcoes"])
        )

def selecionar_campo(nome):
    """Exibe o rótulo e preserva o código original esperado pelo modelo."""
    campo = CAMPOS[nome]
    return st.selectbox(
        campo["rotulo"],
        options=list(campo["opcoes"]),
        format_func=campo["opcoes"].__getitem__,
        index=None,
        placeholder="Selecione uma alternativa",
        key=nome,
    )


# Uma largura máxima mantém a leitura confortável em monitores grandes.
# Os containers e as colunas nativas se ajustam em telas menores.
with st.container(horizontal_alignment="center"):
    with st.container(width=1120):
        st.badge("SAEB 2023 · MARANHÃO", icon=":material/school:", color="blue")
        st.title(":blue[Um novo olhar sobre a aprendizagem]")
        # Explicita a população utilizada no treinamento do modelo.
        st.write(
            "Explore uma estimativa de proficiência em Matemática para o "
            "**9º ano do ensino fundamental**, a partir do contexto do estudante."
        )
        st.markdown(
            "**Dados exclusivos do Maranhão:** o modelo foi treinado com "
            "estudantes desse estado nos microdados do Saeb 2023."
        )
        st.caption("01  Preencha o perfil     /     02  Consulte a estimativa     /     03  Explore os fatores")
        st.space("small")

        try:
            modelo, metadados, incerteza = carregar_artefatos()
        except FileNotFoundError:
            st.error("Os arquivos necessários não foram encontrados na pasta models.")
            st.stop()
        except (ValueError, KeyError, TypeError):
            st.error("Os arquivos do modelo possuem informações inválidas ou incompatíveis.")
            st.stop()

        if (
            set(CAMPOS) != set(metadados["entradas"])
            or list(modelo.feature_names_in_) != metadados["entradas"]
        ):
            st.error("O formulário e os arquivos do modelo são incompatíveis.")
            st.stop()

        # Formulário e resultado são áreas independentes. Futuras referências
        # e tabelas poderão entrar em contexto_resultado, sem mudar os campos.
        coluna_formulario, coluna_resultado = st.columns([1.65, 1], gap="large")
        respostas = {}

        with coluna_formulario:
            with st.form("formulario_estudante", border=True):
                st.subheader(":material/edit_note: Perfil do estudante")
                st.caption("Selecione uma alternativa em cada campo para calcular a estimativa.")

                st.markdown("#### :blue[01] · Estudante e família")
                campos = st.columns(2)
                with campos[0]:
                    respostas["faixa_idade"] = selecionar_campo("faixa_idade")
                with campos[1]:
                    respostas["moradores_casa"] = selecionar_campo("moradores_casa")
                # Alternativas longas ficam na largura inteira para facilitar a leitura.
                for nome in ["escolaridade_mae_responsavel", "escolaridade_pai_responsavel"]:
                    respostas[nome] = selecionar_campo(nome)

                st.divider()
                st.markdown("#### :blue[02] · Recursos em casa")
                campos = st.columns(2)
                with campos[0]:
                    respostas["quantidade_computadores"] = selecionar_campo("quantidade_computadores")
                    respostas["wifi_casa"] = selecionar_campo("wifi_casa")
                with campos[1]:
                    respostas["quantidade_celulares_com_internet"] = selecionar_campo("quantidade_celulares_com_internet")
                    respostas["mesa_estudo"] = selecionar_campo("mesa_estudo")

                st.divider()
                st.markdown("#### :blue[03] · Contexto escolar")
                st.caption("A localização e a área abaixo se referem à escola.")
                campos = st.columns(2)
                with campos[0]:
                    respostas["escola_publica"] = selecionar_campo("escola_publica")
                with campos[1]:
                    respostas["localizacao_escola"] = selecionar_campo("localizacao_escola")
                respostas["capital_interior"] = selecionar_campo("capital_interior")
                st.space("small")
                enviado = st.form_submit_button(
                    "Estimar proficiência",
                    type="primary",
                    icon=":material/auto_graph:",
                    width="stretch",
                )

            # Preeencher formulário com dados aleatórios.
            st.button(
                "Preencher perfil fictício",
                key="preencher_perfil",
                on_click=preencher_perfil_aleatorio,
                icon=":material/shuffle:",
                width="stretch",
            )
            st.caption(
                "Gera respostas aleatórias para demonstração. "
                "O perfil não representa um estudante real."
            )

        # Mantém a validação e os códigos usados no treinamento.
        proficiencia = None
        pendentes = []
        if enviado:
            pendentes = [
                CAMPOS[nome]["rotulo"]
                for nome, valor in respostas.items()
                if valor is None
            ]
            if not pendentes:
                entrada = pd.DataFrame(
                    [respostas], columns=metadados["entradas"], dtype="string"
                )
                proficiencia = float(modelo.predict(entrada)[0])

        with coluna_resultado:
            with st.container(border=True, key="resultado"):
                st.badge("SEU RESULTADO", color="blue")
                if pendentes:
                    st.error("Preencha os seguintes campos: " + "; ".join(pendentes))
                elif proficiencia is not None:
                    st.metric(
                        label="Proficiência estimada em Matemática",
                        value=f"{proficiencia:.1f} pontos",
                    )
                    st.caption("Escala Saeb - Matemática - 9º ano - Maranhão")

                     # Aplica à previsão o raio calculado anteriormente.
                    # A largura é a mesma para todos os perfis.
                    raio = float(incerteza["raio_pontos"])
                    limite_inferior = proficiencia - raio
                    limite_superior = proficiencia + raio

                    st.markdown(
                        "**Margem de erro estimada:** "
                        f"{limite_inferior:.1f} a {limite_superior:.1f} pontos."
                    )
                    st.caption(
                        "Esta faixa utiliza os erros observados na validação "
                        "cruzada por escola, tomando como referência o "
                        "percentil 90 do erro absoluto. Não representa uma "
                        "probabilidade individual de 90% nem garante que "
                        "a proficiência real estará entre esses limites."
                    )
                else:
                    st.info(
                        "Sua estimativa aparecerá aqui após o envio do formulário.",
                        icon=":material/auto_graph:",
                    )
                    st.caption("Preencha o perfil ao lado e selecione Estimar proficiência.")

                # Ponto de extensão para os níveis e grupos de referência planejados.
                contexto_resultado = st.container(key="contexto_resultado")
                with contexto_resultado:
                    st.divider()
                    st.markdown("**Como interpretar**")

                    if proficiencia is not None:
                        faixa = identificar_faixa(proficiencia)
                        st.markdown(
                            f"Faixa correspondente à estimativa: **{faixa}**."
                        )

                    st.caption(
                        "A faixa localiza a pontuação prevista na escala. "
                        "Não confirma que o estudante demonstrou as "
                        "habilidades desse nível em uma prova."
                    )

                    if proficiencia is not None:
                        st.markdown("**Referência histórica — Saeb 2023**")
                        caminho = PASTA_MODELOS / "referencias_saeb_2023_ma.csv"

                        if caminho.exists():
                            # Preserva os códigos como texto e lê o indicador
                            # como booleano, evitando tratar "False" como verdadeiro.
                            referencias = pd.read_csv(
                                caminho,
                                dtype={
                                    "tipo": "string",
                                    "faixa_idade": "string",
                                    "capital_interior": "string",
                                    "exibir": "boolean",
                                },
                            )

                            grupo = buscar_referencia(
                                referencias,
                                respostas["faixa_idade"],
                                respostas["capital_interior"],
                            )

                            if grupo is not None:
                                idade = CAMPOS["faixa_idade"]["opcoes"][
                                    respostas["faixa_idade"]
                                ]
                                area = (
                                    "escolas da capital"
                                    if respostas["capital_interior"] == "1"
                                    else "escolas do interior"
                                )

                                descricoes = {
                                    "idade_area": f"{idade}, em {area}",
                                    "idade": f"{idade}, no Maranhão",
                                    "area": f"Estudantes em {area}",
                                    "maranhao": "Estudantes do Maranhão",
                                }

                                media = float(grupo["media_ponderada"])

                                st.write(
                                    f"**Grupo:** {descricoes[grupo['tipo']]}"
                                )
                                st.write(
                                    f"**Média observada ponderada:** "
                                    f"{media:.1f} pontos."
                                )

                                # Descreve apenas a diferença numérica,
                                # sem sugerir significância estatística.
                                diferenca = proficiencia - media
                                posicao = (
                                    "acima" if diferenca >= 0 else "abaixo"
                                )
                                st.write(
                                    f"A estimativa está {abs(diferenca):.1f} "
                                    f"pontos {posicao} dessa referência."
                                )

                                st.caption(
                                    f"Referência baseada em "
                                    f"{int(grupo['alunos']):,} estudantes de "
                                    f"{int(grupo['escolas']):,} escolas."
                                )

                                if grupo["tipo"] != "idade_area":
                                    st.caption(
                                        "Foi utilizado um grupo mais amplo "
                                        "por indisponibilidade de uma referência "
                                        "com idade e área combinadas."
                                    )
                            else:
                                st.info(
                                    "Não há grupo de referência disponível."
                                )

                            st.caption(
                                "Médias calculadas nos microdados, com pesos "
                                "de Matemática. Não constituem publicação "
                                "oficial do INEP nem uma meta individual. "
                                "A referência considera escolas públicas "
                                "e privadas em conjunto."
                            )
                        else:
                            st.info(
                                "As referências históricas ainda não "
                                "estão disponíveis."
                            )

                    with st.expander("Consultar os níveis do Saeb"):
                        st.dataframe(
                            pd.DataFrame(obter_tabela()),
                            hide_index=True,
                            width="stretch",
                            alt=(
                                "Faixas de proficiência em Matemática "
                                "do 9º ano na escala Saeb."
                            ),
                        )
                        st.caption(
                            "Os níveis não representam notas de 0 a 10. "
                            "O nível 9 inclui pontuações de 400 ou mais."
                        )
                        st.markdown(
                            f"[Consultar a escala oficial do INEP]({FONTE_ESCALA})"
                        )

            with st.container(border=True):
                st.markdown("**:material/verified_user: Uso responsável**")
                st.caption(
                    "Esta ferramenta não substitui uma avaliação pedagógica "
                    "e não mede o potencial individual do estudante."
                )
                mae = metadados["metricas_teste"]["MAE"]
                st.caption(
                    f"Erro médio absoluto no teste: {mae:.2f} pontos Saeb. "
                    "Esse valor não é uma margem de erro ou intervalo de "
                    "confiança individual."
                )

        st.space("medium")
        with st.container(border=True, key="fatores"):
            st.badge("ENTENDA O MODELO", icon=":material/insights:", color="blue")
            st.subheader("Quais informações o modelo mais utiliza?")
            st.write(
                "Estas são as cinco informações cujo embaralhamento mais "
                "aumentou o erro do modelo na avaliação."
            )
            caminho_importancias = PASTA_MODELOS / "importancias_ridge.csv"
            if caminho_importancias.exists():
                importancias = pd.read_csv(caminho_importancias)
                principais = importancias.nlargest(5, "aumento_MAE").copy()
                rotulos = {
                    "faixa_idade": "Faixa etária",
                    "escolaridade_mae_responsavel": "Escolaridade da mãe/responsável",
                    "escolaridade_pai_responsavel": "Escolaridade do pai/responsável",
                    "quantidade_computadores": "Computadores",
                    "quantidade_celulares_com_internet": "Celulares com internet",
                    "moradores_casa": "Moradores do domicílio",
                    "wifi_casa": "Wi-Fi",
                    "mesa_estudo": "Mesa de estudo",
                    "escola_publica": "Escola pública/privada",
                    "localizacao_escola": "Localização urbana/rural",
                    "capital_interior": "Capital/interior",
                }
                principais["Fator"] = principais["atributo"].map(rotulos)
                principais = principais.rename(columns={"aumento_MAE": "Aumento do MAE"})
                st.bar_chart(
                    principais,
                    x="Fator",
                    y="Aumento do MAE",
                    horizontal=True,
                    sort="-Aumento do MAE",
                    color="#2563EB",
                    x_label="Informação",
                    y_label="Aumento do erro em pontos Saeb",
                    height=300,
                    alt="Cinco entradas de maior importância por permutação para o Ridge no teste.",
                )
                st.caption(
                    "Importâncias gerais no conjunto de teste. Não explicam "
                    "individualmente uma previsão e não demonstram causa e efeito."
                )
            else:
                st.info("A análise dos fatores relevantes ainda não está disponível.")

        st.divider()
        st.caption(
            "Projeto acadêmico · Microdados do Saeb 2023 / INEP · "
            "9º ano do ensino fundamental · Maranhão"
        )

from bisect import bisect_right
from math import isfinite

# Limites inferiores dos níveis 1 a 9.
# Matemática, 9º ano, matriz utilizada no Saeb 2023.
LIMITES = (200, 225, 250, 275, 300, 325, 350, 375, 400)

FONTE_ESCALA = (
    "https://download.inep.gov.br/publicacoes/institucionais/"
    "avaliacoes_e_exames_da_educacao_basica/"
    "escalas_de_proficiencia_do_saeb.pdf"
)


def identificar_faixa(pontos):
    # Localiza a estimativa na escala, sem arredondar antes
    if not isfinite(pontos):
        raise ValueError("A proficiência deve ser um número finito.")

    # O limite inferior pertence ao nível que começa nele.
    # Exemplo: 275 pertence ao nível 4.
    nivel = bisect_right(LIMITES, pontos)

    if nivel == 0:
        return "Abaixo do nível 1"

    return f"Nível {nivel}"


def obter_tabela():
    # Monta as faixas sem impor um teto artificial à escala
    linhas = [
        {"Faixa": "Abaixo do nível 1", "Pontos Saeb": "Menor que 200"}
    ]

    for nivel, inferior in enumerate(LIMITES, start=1):
        intervalo = (
            f"{inferior} a menos de {LIMITES[nivel]}"
            if nivel < len(LIMITES)
            else f"{inferior} ou mais"
        )
        linhas.append({
            "Faixa": f"Nível {nivel}",
            "Pontos Saeb": intervalo,
        })

    return linhas
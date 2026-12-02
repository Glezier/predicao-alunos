# Códigos e alternativas conferidos no dicionário do Saeb 2023.
ESCOLARIDADE = {
    "A": "Não completou o 5º ano do ensino fundamental",
    "B": "Ensino fundamental, até o 5º ano",
    "C": "Ensino fundamental completo",
    "D": "Ensino médio completo",
    "E": "Ensino superior completo",
    "F": "Não sei",
}

QUANTIDADE = {
    "A": "Nenhum",
    "B": "1",
    "C": "2",
    "D": "3 ou mais",
}

SIM_NAO = {"A": "Não", "B": "Sim"}

# Cada campo contém o nome esperado pelo modelo,
# o rótulo da interface e suas alternativas.
CAMPOS = {
    "faixa_idade": {
        "rotulo": "Idade do estudante",
        "opcoes": {
            "A": "13 anos ou menos",
            "B": "14 anos",
            "C": "15 anos",
            "D": "16 anos",
            "E": "17 anos",
            "F": "18 anos ou mais",
        },
    },
    "moradores_casa": {
        "rotulo": "Pessoas na casa, incluindo o estudante",
        "opcoes": {
            "A": "2 pessoas",
            "B": "3 pessoas",
            "C": "4 pessoas",
            "D": "5 pessoas",
            "E": "6 pessoas ou mais",
        },
    },
    "escolaridade_mae_responsavel": {
        "rotulo": "Escolaridade da mãe ou responsável",
        "opcoes": ESCOLARIDADE,
    },
    "escolaridade_pai_responsavel": {
        "rotulo": "Escolaridade do pai ou responsável",
        "opcoes": ESCOLARIDADE,
    },
    "quantidade_computadores": {
        "rotulo": "Computadores ou notebooks na casa",
        "opcoes": QUANTIDADE,
    },
    "quantidade_celulares_com_internet": {
        "rotulo": "Celulares com internet na casa",
        "opcoes": QUANTIDADE,
    },
    "wifi_casa": {
        "rotulo": "A casa possui Wi-Fi?",
        "opcoes": SIM_NAO,
    },
    "mesa_estudo": {
        "rotulo": "A casa possui mesa para estudar?",
        "opcoes": SIM_NAO,
    },
    "escola_publica": {
        "rotulo": "Tipo de escola",
        "opcoes": {"0": "Privada", "1": "Pública"},
    },
    "localizacao_escola": {
        "rotulo": "Localização da escola",
        "opcoes": {"1": "Urbana", "2": "Rural"},
    },
    "capital_interior": {
        "rotulo": "Área da escola no Maranhão",
        "opcoes": {"1": "Capital — São Luís", "2": "Interior"},
    },
}
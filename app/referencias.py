def buscar_referencia(tabela, idade, area):
    """Busca um grupo utilizável, do mais específico ao mais amplo."""

    # Usa somente grupos que passaram pelos critérios definidos.
    disponiveis = tabela.loc[
        tabela["exibir"].eq(True)
        & tabela["alunos"].ge(30)
        & tabela["escolas"].ge(5)
    ]

    candidatos = [
        (
            "idade_area",
            disponiveis["faixa_idade"].eq(idade)
            & disponiveis["capital_interior"].eq(area),
        ),
        ("idade", disponiveis["faixa_idade"].eq(idade)),
        ("area", disponiveis["capital_interior"].eq(area)),
        (
            "maranhao",
            disponiveis["tipo"].eq("maranhao"),
        ),
    ]

    for tipo, filtro in candidatos:
        grupo = disponiveis.loc[
            disponiveis["tipo"].eq(tipo) & filtro
        ]

        if not grupo.empty:
            return grupo.iloc[0]

    return None
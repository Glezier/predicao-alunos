# Predição do Desempenho Educacional — Maranhão

Aplicação para estimar a proficiência em Matemática de estudantes do
9º ano do ensino fundamental do Maranhão, utilizando características
individuais, familiares e escolares dos microdados do Saeb 2023.

O projeto utiliza Python, scikit-learn e Streamlit.

## Escopo e limitações

- Os dados utilizados são exclusivamente do Maranhão.
- A previsão utiliza a escala Saeb de Matemática do 9º ano.
- O resultado não corresponde à nota do Enem.
- A estimativa não substitui uma avaliação pedagógica individual.
- A margem de erro estimada utiliza erros de validação cruzada por escola,
  sem garantia de cobertura individual.
- Os fatores apresentados indicam importância preditiva, sem demonstrar
  relações de causa e efeito.

## Executar localmente

Requisito: Python 3.12.

Na raiz do projeto, crie e ative o ambiente virtual:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Instale as dependências e inicie a aplicação:

```bash
python -m pip install -r requirements.txt
python -m streamlit run app/app.py
```

Acesse http://localhost:8501.

Para encerrar, pressione `Ctrl+C` no terminal.

## Executar com Docker

É necessário ter Docker e Docker Compose disponíveis, com o mecanismo
do Docker em execução.

Na raiz do projeto:

```bash
docker compose up --build -d
```

Acesse http://localhost:8501.

Para encerrar e remover os containers:

```bash
docker compose down
```

A imagem utiliza os arquivos já exportados em `models/`.
Não é necessário baixar os microdados nem executar o notebook para
utilizar a aplicação.

## Testes

Com o ambiente virtual ativado:

```bash
python -m unittest discover -s tests -v
```

Ou, com o container em execução:

```bash
docker compose exec web python -m unittest discover -s tests -v
```

Os testes verificam a validação do formulário, a correspondência entre
a previsão exibida e o pipeline salvo e os limites da margem de erro
estimada.

## Dados e reprodução do treinamento

Os microdados não são versionados neste repositório.

Para reproduzir o treinamento:

1. Baixe os microdados do Saeb 2023 pelo endereço indicado na seção
   “Fonte e licença dos dados” e extraia os arquivos.
2. Organize os arquivos para que este caminho exista:

   `data/MICRODADOS_SAEB_2023/DADOS/TS_ALUNO_9EF.csv`

3. Instale as dependências no ambiente virtual.
4. Abra `notebooks/saeb_2023.ipynb` no VS Code.
5. Selecione o kernel Python da `.venv`.
6. Reinicie o kernel e execute todas as células, na ordem.

A primeira célula localiza a raiz do projeto e define o diretório de
trabalho do notebook. Execute-a antes das demais células para preservar
os caminhos de leitura dos dados e exportação dos resultados.

O notebook realiza preparação dos dados, comparação dos modelos,
avaliação e exportação dos artefatos. Sua execução pode levar tempo,
principalmente nos treinamentos e na validação cruzada.

A execução completa pode sobrescrever os arquivos exportados em
`models/` e `reports/`. Revise as alterações antes de utilizá-las na aplicação.

### Fonte e licença dos dados

Os dados utilizados são os microdados públicos do Saeb 2023,
disponibilizados pelo INEP:

https://www.gov.br/inep/pt-br/acesso-a-informacao/dados-abertos/microdados/saeb

O INEP informa que a Portaria nº 496/2021 instituiu a licença
Creative Commons Atribuição 4.0 Internacional (CC BY 4.0) como
padrão para seus dados abertos.

Referência institucional:
https://download.inep.gov.br/assuntos/noticias/institucional/fortalecimento_institucional_inep_atividades_realizadas_outubro_2021.pdf

Licença:
https://creativecommons.org/licenses/by/4.0/

Neste projeto, foram realizados recorte dos estudantes do Maranhão,
tratamento das variáveis, treinamento de modelos e produção de
estatísticas agregadas. Esses resultados são de responsabilidade
dos autores do projeto e não constituem publicação oficial do INEP.

### Escala de proficiência

A interpretação das pontuações utiliza a escala oficial de proficiência
do Saeb em Matemática para o 9º ano do ensino fundamental:

[Consultar os níveis e a descrição das habilidades — INEP](https://download.inep.gov.br/publicacoes/institucionais/avaliacoes_e_exames_da_educacao_basica/escalas_de_proficiencia_do_saeb.pdf)

## Modelagem e avaliação

Foram avaliados DummyRegressor, Ridge, Random Forest e MLP.

A separação dos dados foi realizada por escola, evitando a presença
da mesma escola em conjuntos diferentes.

O Ridge com alpha igual a 0,1 foi selecionado com base na validação
cruzada, antes da avaliação final no teste.

Resultados do Ridge no conjunto de teste:

- MAE: 35,277 pontos.
- RMSE: 44,403 pontos.
- R²: 0,124.

O Random Forest apresentou resultado ligeiramente melhor no teste,
com MAE de 35,187 pontos. A escolha previamente definida foi mantida
para preservar o papel do teste como avaliação final independente.

As métricas completas estão em `reports/`.

## Estrutura

- `app/`: interface, opções do formulário e interpretação dos resultados.
- `models/`: pipeline treinado, metadados e referências da aplicação.
- `reports/`: métricas, diagnósticos e figuras exportadas.
- `docs/`: documentação e planejamento.
- `tests/`: testes automatizados.
- `notebooks/`: notebook de exploração, treinamento e avaliação.
- `Dockerfile` e `docker-compose.yml`: execução em container.

## Demonstração

- [Aplicação publicada](https://proficienciasaeb.streamlit.app/)
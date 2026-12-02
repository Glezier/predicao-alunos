from pathlib import Path
import unittest

import joblib
import pandas as pd
from streamlit.testing.v1 import AppTest
import json

RAIZ = Path(__file__).resolve().parents[1]


class TestAplicacao(unittest.TestCase):
    def iniciar_app(self):
        # Executa a aplicação sem navegador e sem iniciar outro servidor.
        app = AppTest.from_file(
            str(RAIZ / "app" / "app.py"),
            default_timeout=30,
        ).run()

        self.assertEqual(len(app.exception), 0)
        return app

    def test_formulario_vazio(self):
        app = self.iniciar_app()

        # Tenta enviar sem selecionar as alternativas.
        app.button[0].click().run()

        self.assertEqual(len(app.exception), 0)
        self.assertGreater(len(app.error), 0)

        # Nenhuma previsão deve ser exibida com campos pendentes.
        self.assertEqual(len(app.metric), 0)

    def test_previsao_corresponde_ao_pipeline(self):
        app = self.iniciar_app()

        # Perfil fictício com códigos válidos.
        # Inclui "F" para verificar a alternativa "Não sei".
        respostas = {
            "faixa_idade": "B",
            "moradores_casa": "C",
            "escolaridade_mae_responsavel": "D",
            "escolaridade_pai_responsavel": "F",
            "quantidade_computadores": "B",
            "quantidade_celulares_com_internet": "D",
            "wifi_casa": "B",
            "mesa_estudo": "B",
            "escola_publica": "1",
            "localizacao_escola": "1",
            "capital_interior": "2",
        }

        # Preenche os campos, mas só envia após completar o formulário.
        for nome, codigo in respostas.items():
            app.selectbox(key=nome).set_value(codigo)

        app.button[0].click().run()

        self.assertEqual(len(app.exception), 0)
        self.assertEqual(len(app.error), 0)
        self.assertEqual(len(app.metric), 1)

        # Calcula a mesma previsão diretamente pelo arquivo do modelo.
        modelo = joblib.load(
            RAIZ / "models" / "ridge_saeb_2023.joblib"
        )
        entrada = pd.DataFrame(
            [respostas],
            columns=list(modelo.feature_names_in_),
            dtype="string",
        )
        esperado = float(modelo.predict(entrada)[0])

        # Confere também o arredondamento apresentado pela interface.
        self.assertEqual(
            app.metric[0].value,
            f"{esperado:.1f} pontos",
        )

                # Verifica os limites exibidos usando a previsão sem arredondamento.
        with (RAIZ / "models" / "incerteza_ridge.json").open(
            encoding="utf-8"
        ) as arquivo:
            incerteza = json.load(arquivo)

        raio = float(incerteza["raio_pontos"])
        texto_esperado = (
            "**Margem de erro estimada:** "
            f"{esperado - raio:.1f} a {esperado + raio:.1f} pontos."
        )

        self.assertIn(
            texto_esperado,
            [elemento.value for elemento in app.markdown],
        )


if __name__ == "__main__":
    unittest.main()
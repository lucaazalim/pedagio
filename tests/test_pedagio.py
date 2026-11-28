"""Testes do Pedágio. Rodam sem chave de API.

    uv run python -m unittest -v

Os testes de verificação pegam o diagnóstico real gravado em exemplos/13464-bcrypt e o
adulteram de propósito (evidência inventada, linha errada, texto que não existe, contradição)
para mostrar que o verificador barra cada caso. Precisam do clone do Trac em .cache/repos/trac
(scripts/baixar_trac.sh); sem ele, são pulados.
"""

from __future__ import annotations

import ast
import json
import tempfile
import unittest
from pathlib import Path

from pedagio.diagnostico import Diagnostico
from pedagio.evidencias import _Complexidade, _satd, construir_base
from pedagio.localizar import Candidato, Localizacao
from pedagio.rota import Rota, Trecho, tracar_rota
from pedagio.verificador import verificar

RAIZ = Path(__file__).resolve().parent.parent
TRAC = RAIZ / ".cache" / "repos" / "trac"
EXEMPLO = RAIZ / "exemplos" / "13464-bcrypt"


class Metricas(unittest.TestCase):
    def test_complexidade_mccabe(self):
        fonte = (
            "def f(x, y):\n"
            "    if x and y:\n"         # +1 if, +1 and
            "        return 1\n"
            "    for i in range(x):\n"  # +1
            "        if i % 2:\n"       # +1
            "            continue\n"
            "    try:\n"
            "        pass\n"
            "    except ValueError:\n"  # +1
            "        pass\n"
            "    return [a for a in y if a]\n"  # +1 comprehension, +1 if
        )
        c = _Complexidade()
        c.visit(ast.parse(fonte).body[0])
        self.assertEqual(c.total, 8)

    def test_satd_so_em_comentarios(self):
        fonte = 'x = "TODO isto é uma string"\n# FIXME use a logger\ny = 1  # workaround for IE\n'
        achados = _satd(fonte)
        self.assertEqual([(s.linha, s.marcador) for s in achados], [(2, "FIXME"), (3, "WORKAROUND")])


@unittest.skipUnless(TRAC.exists() and (EXEMPLO / "resultado.json").exists(), "precisa do clone do Trac")
class Verificador(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.res = json.loads((EXEMPLO / "resultado.json").read_text())
        cls.base = construir_base(TRAC, cls.res["rev"], RAIZ / ".cache" / "bases")
        cls.dossie = (EXEMPLO / "dossie.md").read_text()
        cls.rota = Rota([Trecho(t["arquivo"], t["papel"], t["motivo"], []) for t in cls.res["rota"]["trechos"]], [])

    def diag(self) -> Diagnostico:
        return Diagnostico.model_validate(json.loads(json.dumps(self.res["diagnostico"])))

    def checar(self, d: Diagnostico) -> dict:
        return verificar(self.base, self.rota, d, self.dossie)

    def test_diagnostico_original_passa(self):
        v = self.checar(self.diag())
        self.assertTrue(all(i["selo"] == "verificado" for i in v["itens"]))

    def test_evidencia_inventada(self):
        d = self.diag()
        d.itens[0].evidencias = ["CHURN:trac/web/nao_existe.py"]
        v = self.checar(d)
        self.assertEqual(v["itens"][0]["evidencias_invalidas"], ["CHURN:trac/web/nao_existe.py: ID inexistente"])
        self.assertNotEqual(v["itens"][0]["selo"], "verificado")

    def test_linha_deslocada(self):
        d = self.diag()
        c = d.itens[0].citacoes[0]
        c.linha += 2
        v = self.checar(d)
        self.assertIn("texto confere, mas está na linha", " ".join(v["itens"][0]["citacoes_problemas"]))
        self.assertEqual(v["itens"][0]["selo"], "parcial")

    def test_codigo_inventado(self):
        d = self.diag()
        for c in d.itens[0].citacoes:
            c.texto = "if bcrypt_supported and not legacy_mode:"
        d.itens[0].evidencias = []
        v = self.checar(d)
        self.assertEqual(v["itens"][0]["selo"], "sem lastro")

    def test_linha_fora_do_dossie(self):
        d = self.diag()
        c = d.itens[0].citacoes[0]
        c.arquivo, c.linha, c.texto = "trac/web/auth.py", 1, "# -*- coding: utf-8 -*-"
        v = self.checar(d)
        self.assertIn("não estava no dossiê", " ".join(v["itens"][0]["alertas"]))

    def test_contradicao_com_descartados(self):
        d = self.diag()
        d.descartados[0].evidencia = d.itens[0].evidencias[0]
        v = self.checar(d)
        self.assertIn("contradição", " ".join(v["itens"][0]["alertas"]))
        self.assertEqual(v["itens"][0]["selo"], "parcial")

    def test_rota_barra_arquivo_e_simbolo_inventados(self):
        loc = Localizacao(
            resumo_do_pedido="x", tipo_de_manutencao="aditiva", incertezas=[],
            candidatos=[
                Candidato(arquivo="trac/web/bcrypt_auth.py", papel="ponto de mudança", simbolos=[], justificativa="", confianca="alta"),
                Candidato(arquivo="trac/web/auth.py", papel="ponto de mudança", simbolos=["BasicAuthentication", "BcryptChecker"],
                          justificativa="", confianca="alta"),
            ],
        )
        rota = tracar_rota(self.base, loc)
        motivos = [d["motivo"] for d in rota.descartados_pela_validacao]
        self.assertIn("arquivo não existe nesta revisão (alucinação)", motivos)
        self.assertIn("símbolo 'BcryptChecker' não existe no arquivo", motivos)
        self.assertIn("trac/util/compat.py", [t.arquivo for t in rota.trechos])  # dependência usada


@unittest.skipUnless(TRAC.exists() and (EXEMPLO / "ia").exists(), "precisa do clone do Trac")
class ReproducaoOffline(unittest.TestCase):
    def test_demo_reproduz_sem_api(self):
        from pedagio.cli import analisar
        from pedagio.ia import IA

        res = json.loads((EXEMPLO / "resultado.json").read_text())
        with tempfile.TemporaryDirectory() as tmp:
            ia = IA(EXEMPLO / "ia", modelo=res["ia"]["modelo"], offline=True)
            novo = analisar(TRAC, res["rev"], res["pedido"], Path(tmp), ia, res["titulo"], res["referencia"])
        self.assertEqual(novo["diagnostico"], res["diagnostico"])
        self.assertEqual(novo["rota"], res["rota"])
        self.assertEqual(novo["ia"]["reproduzidas_do_cache"], 2)


if __name__ == "__main__":
    unittest.main()

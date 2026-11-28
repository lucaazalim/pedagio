"""Chamada ao modelo de IA, com gravação e reprodução das respostas.

Toda resposta fica gravada em ``<cache>/<etapa>-<hash>.json``. O hash cobre modelo, prompt e
esquema, então a mesma pergunta nunca é paga duas vezes, e quem for avaliar consegue refazer
a demonstração sem chave de API (``--offline`` reproduz só o que está gravado).

Modelo: Claude (Anthropic), via SDK oficial. A saída é estruturada (JSON validado por
um esquema Pydantic), o que deixa o resto da ferramenta tratar a IA como uma função.
"""

from __future__ import annotations

import hashlib
import json
import os
import time
from pathlib import Path
from typing import TypeVar

from pydantic import BaseModel

M = TypeVar("M", bound=BaseModel)

MODELO_PADRAO = os.environ.get("PEDAGIO_MODELO", "claude-opus-5-5")
# US$ por milhão de tokens (entrada, saída), tabela pública de nov/2026.
PRECOS = {
    "claude-opus-5-5": (4.0, 20.0),
    "claude-sonnet-5-5": (2.0, 10.0),
    "claude-haiku-5-5": (0.10, 0.50),
}


class SemRespostaGravada(RuntimeError):
    pass


class IA:
    def __init__(self, cache: Path, modelo: str = MODELO_PADRAO, offline: bool = False, esforco: str = "medium"):
        self.cache = cache
        self.modelo = modelo
        self.offline = offline
        self.esforco = esforco
        self.chamadas: list[dict] = []
        self._cliente = None
        cache.mkdir(parents=True, exist_ok=True)

    def _cliente_anthropic(self):
        if self._cliente is None:
            import anthropic

            self._cliente = anthropic.Anthropic(max_retries=4, timeout=600)
        return self._cliente

    def perguntar(self, etapa: str, sistema: str, usuario: str, esquema: type[M]) -> M:
        chave = hashlib.sha256(
            json.dumps(
                [self.modelo, self.esforco, sistema, usuario, esquema.model_json_schema()],
                ensure_ascii=False, sort_keys=True,
            ).encode()
        ).hexdigest()[:16]
        arquivo = self.cache / f"{etapa}-{chave}.json"
        if arquivo.exists():
            gravado = json.loads(arquivo.read_text())
            self.chamadas.append({**gravado["meta"], "reproduzida": True})
            return esquema.model_validate(gravado["resposta"])
        if self.offline:
            raise SemRespostaGravada(
                f"Modo offline e não há resposta gravada para a etapa '{etapa}' ({arquivo.name}). "
                "Rode sem --offline (precisa de credencial da Anthropic) ou use um exemplo de exemplos/."
            )

        import anthropic

        t0 = time.time()
        try:
            resp = self._cliente_anthropic().messages.parse(
                model=self.modelo,
                max_tokens=16000,
                system=sistema,
                messages=[{"role": "user", "content": usuario}],
                output_format=esquema,
                output_config={"effort": self.esforco},
            )
        except anthropic.APIStatusError as e:
            raise RuntimeError(f"A API da Anthropic recusou a chamada da etapa '{etapa}': {e}") from e
        if resp.stop_reason == "refusal":
            raise RuntimeError(f"O modelo recusou a etapa '{etapa}'.")
        if resp.stop_reason == "max_tokens" or resp.parsed_output is None:
            raise RuntimeError(f"Resposta incompleta na etapa '{etapa}' (stop_reason={resp.stop_reason}).")

        entrada, saida = PRECOS.get(self.modelo, (0.0, 0.0))
        u = resp.usage
        meta = {
            "etapa": etapa,
            "modelo": self.modelo,
            "esforco": self.esforco,
            "tokens_entrada": u.input_tokens,
            "tokens_saida": u.output_tokens,
            "custo_usd": round((u.input_tokens * entrada + u.output_tokens * saida) / 1e6, 4),
            "segundos": round(time.time() - t0, 1),
            "quando": time.strftime("%Y-%m-%d %H:%M:%S"),
        }
        arquivo.write_text(
            json.dumps(
                {"meta": meta, "sistema": sistema, "usuario": usuario, "resposta": resp.parsed_output.model_dump()},
                ensure_ascii=False, indent=1,
            )
        )
        self.chamadas.append({**meta, "reproduzida": False})
        return resp.parsed_output

    def resumo(self) -> dict:
        return {
            "modelo": self.modelo,
            "chamadas": len(self.chamadas),
            "reproduzidas_do_cache": sum(1 for c in self.chamadas if c["reproduzida"]),
            "tokens_entrada": sum(c["tokens_entrada"] for c in self.chamadas),
            "tokens_saida": sum(c["tokens_saida"] for c in self.chamadas),
            "custo_usd": round(sum(c["custo_usd"] for c in self.chamadas), 4),
        }

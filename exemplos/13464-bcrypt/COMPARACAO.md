# O que o Pedágio disse × o que os mantenedores fizeram

Ticket [#13464](https://trac.edgewall.org/ticket/13464), "Allow bcrypt authentication". O Pedágio analisou o código como ele estava antes da correção (revisão `e6925096fc`, 20/12/2022) e recebeu só o texto do ticket. A correção real veio em três commits do Trac, de 20 a 27/12/2022:

| Commit | O que fez |
|---|---|
| `3161f54ea` | Aceita hashes bcrypt, sha-256 e sha-512 no `.htpasswd`; opção `-t` no `contrib/htpasswd.py`. Alterou `trac/util/compat.py`, `trac/web/auth.py`, `trac/web/tests/auth.py` (+60 linhas e −10 nos testes) e `contrib/htpasswd.py`. |
| `46c53072e` | "prefer `passlib` over `crypt` and fix test failures on macos": troca a ordem das fontes em `compat.py` e ajusta os testes. |
| `0d7bcc6e8` | Corrige os testes, que não rodavam no Python 3.6. |

Para conferir: `git -C .cache/repos/trac show 3161f54ea 46c53072e 0d7bcc6e8`.

| O Pedágio apontou | Na correção real |
|---|---|
| Ponto de mudança: `trac/web/auth.py`, `BasicAuthentication` | Alterado (`test` e `load`). |
| Dependência usada: `trac/util/compat.py`, de onde vem `crypt` (a IA não tinha apontado; a rota acrescentou sem IA) | Alterado: ganhou `verify_hash`, com `passlib.CryptContext` (bcrypt, sha256, sha512, des). |
| TDI-1: despacho implícito do formato do hash ("todo `$` vira md5crypt"). Refatoração preparatória: despacho explícito por prefixo. | O `if '$' not in the_hash` virou `if the_hash.startswith('$apr1$')`, com um comentário por formato (`# SHA-1`, `# MD5`, `# crypt compatible`). |
| TDI-2: `crypt` depende da plataforma e o fallback só cobre DES; usar `passlib` ou `bcrypt` como dependência opcional. Juros médio. | Feito com `passlib`. Os juros apareceram uma semana depois: o segundo commit existe para corrigir falhas no macOS e passa a preferir `passlib` a `crypt`. |
| TDI-3: falta de testes por formato de hash; escrever testes de caracterização antes. | `trac/web/tests/auth.py` ganhou 60 linhas (e perdeu 10) na primeira correção e mais ajustes nas duas seguintes. |
| TDI-4: avisos com `print` em vez de logger. Aceitar, não tratar agora. | Não foi tratado: o novo aviso também usa `print(..., file=sys.stderr)`, e o `# FIXME pass a logger` continua lá. |
| Pergunta: "o utilitário de geração de `.htpasswd` em contrib também deve gerar hashes bcrypt?" | Sim: `contrib/htpasswd.py` ganhou a opção `-t method`. |
| Prováveis impactos: `standalone.py`, `setup.py`, `env.py` | Não foram alterados (falsos positivos da rota). |

Ressalva: o Trac é open source e a correção é de 2022, então o modelo pode ter visto esse código no treino. A avaliação com os 15 tickets corrigidos depois do corte de conhecimento do modelo (junho de 2026) está em `avaliacao/RESULTADOS-POS-CORTE.md`.

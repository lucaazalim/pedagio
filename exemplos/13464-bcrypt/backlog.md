# Itens de dívida técnica encontrados na rota de: Permitir autenticação com bcrypt

Gerado pelo Pedágio a partir de https://trac.edgewall.org/ticket/13464 (trac @ e6925096fc). Revise antes de registrar.

## TDI-1: Despacho implícito de formato de hash: todo '$' vira md5crypt

- **Escopo:** `trac/web/auth.py`
- **Tipo:** dívida de implementação
- **Descrição:** BasicAuthentication.test escolhe o algoritmo por if encadeado e assume que qualquer hash com '$' é MD5-crypt, usando o prefixo como 'magic'. load também aceita qualquer linha com '$' sem validar o esquema.
- **Consequência:** Isso é uma dívida porque, quando precisamos suportar um novo esquema de hash (bcrypt $2a$/$2b$/$2y$), somos obrigados a gastar esforço adicional com entender e reordenar a cadeia de ifs e garantir que $1$/$apr1$ continuem caindo em md5crypt, sem que hashes desconhecidos falhem silenciosamente.
- **Evidências:**
  - `CHURN:trac/web/auth.py`: 10 commits nos últimos 3 anos (132 no total); mais alterado que 94% dos módulos
  - `trac/web/auth.py:361`: `magic, salt = the_hash[1:].split('$')[:2]`
  - `trac/web/auth.py:363`: `return hmac.compare_digest(md5crypt(password, salt, magic), the_hash)`
  - `trac/web/auth.py:335`: `if '$' in h or h.startswith('{SHA}') or self.crypt:`
- **Contexto/origem:** apontado na análise de impacto do pedido (https://trac.edgewall.org/ticket/13464); juros nesta mudança: alto
- **Decisão proposta:** Reduzir (refatoração preparatória (antes da mudança)). Antes de adicionar bcrypt, extraia em test() um despacho explícito por prefixo: {SHA}, $1$/$apr1$ → md5crypt, $2a$/$2b$/$2y$ → bcrypt, sem '$' → crypt. Prefixo desconhecido deve retornar False com aviso. Em load, avise quando um esquema não for suportado no ambiente, por exemplo bcrypt sem a biblioteca instalada. Não reescreva o módulo.
- **Como verificar:** Gere com htpasswd -B uma linha $2y$ e chame BasicAuthentication.test. Hoje deve retornar False porque o hash passa por md5crypt. Depois da refatoração, os testes de {SHA}, $apr1$ e crypt devem continuar passando.
- **Owner:** a definir
- **Estado:** proposto
- **Verificação automática:** verificado
- **Próxima revisão:** junto com a revisão de código da mudança

## TDI-2: Fonte de crypt dependente de plataforma, com fallback só para DES

- **Escopo:** `trac/util/compat.py`
- **Tipo:** dívida de implementação
- **Descrição:** crypt vem do módulo crypt do sistema ou, na falta dele, do des_crypt do passlib. O suporte a bcrypt varia por plataforma e não existe no fallback. O módulo crypt do Python está depreciado em versões recentes, fato que o dossiê não mostra.
- **Consequência:** Isso é uma dívida porque, quando precisamos verificar bcrypt de forma portável, somos obrigados a gastar esforço adicional com decidir e encapsular uma nova dependência (bcrypt ou passlib.hash.bcrypt), declará-la como opcional em setup.py e tratar sua ausência.
- **Evidências:**
  - `SATD:trac/util/compat.py:32`: comentário DEPRECATED na linha 32: "encrypt method deprecated in favor of hash in passlib 1.7"
  - `AUT:trac/util/compat.py`: 1 autor(es) nos últimos 5 anos; rjollos fez 100% dos commits
  - `trac/util/compat.py:24`: `from crypt import crypt`
  - `trac/util/compat.py:27`: `from passlib.hash import des_crypt`
- **Contexto/origem:** apontado na análise de impacto do pedido (https://trac.edgewall.org/ticket/13464); juros nesta mudança: médio
- **Decisão proposta:** Mitigar (oportunística (durante a mudança)). Não dependa do crypt do sistema para bcrypt. Adicione em compat um ponto único e opcional de verificação bcrypt (biblioteca bcrypt ou passlib.hash.bcrypt), com None quando ausente. Declare essa dependência em extras_require no setup.py.
- **Como verificar:** Rode os testes com e sem a biblioteca escolhida e no Windows, onde não há módulo crypt. Confirme que bcrypt verifica quando a lib existe e que, sem ela, o sistema emite aviso claro em vez de negar acesso em silêncio.
- **Owner:** a definir
- **Estado:** proposto
- **Verificação automática:** verificado
- **Próxima revisão:** junto com a revisão de código da mudança

## TDI-3: Cobertura de testes por formato de hash não evidenciada; tracd sem testes

- **Escopo:** `trac/web/auth.py`
- **Tipo:** dívida de testes
- **Descrição:** auth.py é importado por trac/web/tests/auth.py, mas o dossiê não mostra se BasicAuthentication.test é exercitado para cada formato. standalone.py, que usa BasicAuthentication via --basic-auth, não tem testes.
- **Consequência:** Isso é uma dívida porque, quando precisamos mexer no despacho de formatos, somos obrigados a gastar esforço adicional com verificação manual para não quebrar logins existentes em MD5, SHA e crypt.
- **Evidências:**
  - `TESTE:trac/web/auth.py`: 2 arquivo(s) de teste importam este módulo: trac/web/tests/auth.py, trac/web/tests/main.py
  - `TESTE:trac/web/standalone.py`: nenhum arquivo de teste importa este módulo diretamente
  - `trac/web/auth.py:357`: `if '$' not in the_hash:`
- **Contexto/origem:** apontado na análise de impacto do pedido (https://trac.edgewall.org/ticket/13464); juros nesta mudança: médio
- **Decisão proposta:** Reduzir (refatoração preparatória (antes da mudança)). Escreva testes de caracterização de BasicAuthentication sobre um .htpasswd temporário com um usuário por formato. Para o tracd, basta não alterá-lo além do texto de ajuda.
- **Como verificar:** Leia trac/web/tests/auth.py e procure testes de BasicAuthentication com $apr1$, {SHA} e crypt. Se existirem, baixe este item para juro baixo.
- **Owner:** a definir
- **Estado:** proposto
- **Verificação automática:** verificado
- **Próxima revisão:** junto com a revisão de código da mudança

## TDI-4: Diagnóstico via print em stderr em vez de logger

- **Escopo:** `trac/web/auth.py`
- **Tipo:** dívida de implementação
- **Descrição:** BasicAuthentication não recebe logger, e load reporta problemas com print em stderr. A mensagem existente fala apenas do módulo crypt e do passlib.
- **Consequência:** Isso é uma dívida porque, quando precisamos avisar que bcrypt não é suportado no ambiente, somos obrigados a gastar esforço adicional com mais mensagens ad hoc em stderr, difíceis de ver e de testar.
- **Evidências:**
  - `SATD:trac/web/auth.py:315`: comentário FIXME na linha 315: "FIXME pass a logger"
  - `SATD:trac/web/auth.py:322`: comentário FIXME na linha 322: "FIXME use a logger"
  - `trac/web/auth.py:322`: `# FIXME use a logger`
- **Contexto/origem:** apontado na análise de impacto do pedido (https://trac.edgewall.org/ticket/13464); juros nesta mudança: baixo
- **Decisão proposta:** Aceitar (não tratar agora). Siga o padrão existente de print em stderr, mas atualize o texto do aviso para citar a biblioteca de bcrypt. Introduzir um logger fica fora do escopo do ticket.
- **Como verificar:** Carregue um .htpasswd com bcrypt sem a biblioteca instalada e confira se o aviso aparece no stderr do tracd.
- **Owner:** a definir
- **Estado:** proposto
- **Verificação automática:** verificado
- **Próxima revisão:** junto com a revisão de código da mudança

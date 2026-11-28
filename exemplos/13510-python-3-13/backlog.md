# Itens de dívida técnica encontrados na rota de: Sair dos módulos cgi, crypt e smtpd, removidos no Python 3.13

Gerado pelo Pedágio a partir de https://trac.edgewall.org/ticket/13510 (trac @ 9dc929443e). Revise antes de registrar.

## TDI-1: Parsing de requisição acoplado à herança de cgi.FieldStorage

- **Escopo:** `trac/web/api.py`
- **Tipo:** dívida de arquitetura
- **Descrição:** O parsing de form/multipart é uma subclasse de cgi.FieldStorage, com overrides (read_multi, make_file) e um workaround de comportamento pré-Python 2.6. _RequestArgs e os consumidores de upload dependem por duck typing da forma dos objetos do FieldStorage (.filename, .file).
- **Consequência:** Isso é uma dívida porque, quando precisamos remover o módulo cgi, somos obrigados a gastar esforço adicional reimplementando e validando semânticas implícitas do FieldStorage: blank values, decodificação estrita, fallback de boundary inválido, QUERY_STRING ignorada em POST, arquivos temporários binários e o formato dos objetos de upload.
- **Evidências:**
  - `CC:trac/web/api.py::Request._parse_arg_list`: Request._parse_arg_list (linhas 922-971, 50 linhas) tem complexidade ciclomática 13
  - `SATD:trac/web/api.py:939`: comentário FOR NOW na linha 939: "requests. We'll keep the pre 2.6 behaviour for now..."
  - `DEP:trac/web/api.py`: importado por 25 módulo(s) do sistema: trac/about.py, trac/admin/web_ui.py, trac/mimeview/api.py, trac/mimeview/pygments.py, trac/prefs/web_ui.py
  - `AUT:trac/web/api.py`: 1 autor(es) nos últimos 5 anos; rjollos fez 100% dos commits
  - `CHURN:trac/web/api.py`: 9 commits nos últimos 3 anos (226 no total); mais alterado que 86% dos módulos
  - `trac/web/api.py:272`: `cgi.FieldStorage.read_multi(self, *args, **kwargs)`
  - `trac/web/api.py:939`: `# requests. We'll keep the pre 2.6 behaviour for now...`
  - `trac/web/api.py:943`: `fs = _FieldStorage(fp, environ=self.environ,`
- **Contexto/origem:** apontado na análise de impacto do pedido (https://trac.edgewall.org/ticket/13510); juros nesta mudança: alto
- **Decisão proposta:** Reduzir (refatoração preparatória (antes da mudança)). Antes de trocar a implementação, isolar o parsing atrás de uma função interna que devolva a lista de (nome, valor/upload) e definir um objeto de upload mínimo com filename e file. Fixar o comportamento atual com testes de caracterização. Depois trocar o miolo pelo parser de email.message/multipart (ou pela cópia de cgi recomendada no PEP 594) sem mudar a interface.
- **Como verificar:** Rodar trac/web/tests/api.py e os testes de anexos antes e depois da troca. Conferir com grep se algum código fora de api.py acessa atributos de FieldStorage além de filename/file/value.
- **Owner:** a definir
- **Estado:** proposto
- **Verificação automática:** verificado
- **Próxima revisão:** junto com a revisão de código da mudança

## TDI-2: cgi.parse_header duplicado entre api.py e main.py

- **Escopo:** `trac/web/main.py`
- **Tipo:** dívida de implementação
- **Descrição:** A análise do Content-Type é feita com cgi.parse_header em dois lugares: no parsing de argumentos (api.py) e na validação do form token CSRF (main.py). Os dois arquivos mudam juntos com frequência.
- **Consequência:** Isso é uma dívida porque, quando precisamos trocar cgi.parse_header, somos obrigados a gastar esforço adicional para alterar e manter consistentes dois pontos cuja divergência quebraria a proteção CSRF ou o parsing de formulários.
- **Evidências:**
  - `COCH:trac/web/api.py<->trac/web/main.py`: trac/web/api.py e trac/web/main.py mudaram juntos em 65 commits
  - `CHURN:trac/web/main.py`: 11 commits nos últimos 3 anos (384 no total); mais alterado que 96% dos módulos
  - `trac/web/main.py:235`: `ctype, options = cgi.parse_header(ctype)`
  - `trac/web/api.py:932`: `ctype, options = cgi.parse_header(ctype)`
- **Contexto/origem:** apontado na análise de impacto do pedido (https://trac.edgewall.org/ticket/13510); juros nesta mudança: médio
- **Decisão proposta:** Eliminar (oportunística (durante a mudança)). Criar um único helper de parse de header (por exemplo em trac/web/api.py ou trac/util, baseado em email.message.Message) e usá-lo nos dois lugares, removendo 'import cgi' de main.py.
- **Como verificar:** Comparar o helper com cgi.parse_header para valores com charset, aspas e maiúsculas. Rodar trac/web/tests/main.py, que cobre o caminho de form token.
- **Owner:** a definir
- **Estado:** proposto
- **Verificação automática:** verificado
- **Próxima revisão:** junto com a revisão de código da mudança

## TDI-3: Fallback silencioso para crypt e dependência opcional de passlib

- **Escopo:** `trac/util/compat.py`
- **Tipo:** dívida de implantação
- **Descrição:** Sem passlib, compat.py cai para o módulo crypt. Quando crypt não existe (Windows hoje, todas as plataformas no 3.13), verify_hash vira None e hashes crypt são ignorados com apenas um aviso em stderr. A mensagem de auth.py ainda cita o módulo 'crypt'.
- **Consequência:** Isso é uma dívida porque, quando precisamos remover o crypt, somos obrigados a gastar esforço adicional decidindo e testando o comportamento sem passlib, que hoje degrada sem erro claro e depende de configuração do ambiente de implantação.
- **Evidências:**
  - `DEP:trac/util/compat.py`: importado por 7 módulo(s) do sistema: trac/config.py, trac/db/mysql_backend.py, trac/db/postgres_backend.py, trac/env.py, trac/notification/mail.py
  - `IDADE:trac/util/compat.py`: última alteração há 1 dias
  - `AUT:trac/util/compat.py`: 2 autor(es) nos últimos 5 anos; rjollos fez 88% dos commits
  - `trac/util/compat.py:28`: `from crypt import crypt`
  - `trac/util/compat.py:30`: `verify_hash = None`
  - `trac/web/auth.py:336`: `if h.startswith(('$apr1$', '{SHA}')) or self.verify:`
- **Contexto/origem:** apontado na análise de impacto do pedido (https://trac.edgewall.org/ticket/13510); juros nesta mudança: médio
- **Decisão proposta:** Mitigar (oportunística (durante a mudança)). Importar crypt apenas em Python < 3.13, ou abandoná-lo de vez. Documentar passlib como extra opcional (setup/extras) para htpasswd com hashes crypt. Atualizar a mensagem de aviso em BasicAuthentication.load.
- **Como verificar:** Rodar trac/web/tests/auth.py em três ambientes: sem passlib, com passlib e em Python 3.13. Confirmar que hashes $apr1$ e {SHA} continuam funcionando sem passlib.
- **Owner:** a definir
- **Estado:** proposto
- **Verificação automática:** verificado
- **Próxima revisão:** junto com a revisão de código da mudança

## TDI-4: Código flup vendorizado, grande e sem testes, com import cgi local

- **Escopo:** `trac/web/_fcgi.py`
- **Tipo:** dívida de testes
- **Descrição:** _fcgi.py tem 1018 linhas de código de terceiros vendorizado e nenhum teste o importa. O 'import cgi' local não aparece no trecho do dossiê, então não se sabe o que ele usa.
- **Consequência:** Isso é uma dívida porque, quando precisamos remover o import de cgi, somos obrigados a gastar esforço adicional verificando manualmente um módulo sem testes para garantir que o trecho alterado não está no caminho de produção.
- **Evidências:**
  - `TAM:trac/web/_fcgi.py`: 1018 linhas de código (sem comentários e linhas em branco)
  - `TESTE:trac/web/_fcgi.py`: nenhum arquivo de teste importa este módulo diretamente
  - `trac/web/_fcgi.py:1166`: `# Mostly taken from example CGI gateway.`
- **Contexto/origem:** apontado na análise de impacto do pedido (https://trac.edgewall.org/ticket/13510); juros nesta mudança: baixo
- **Decisão proposta:** Aceitar (não tratar agora). Localizar o 'import cgi' (provavelmente em uma app de teste/demo do flup usando cgi.escape) e trocá-lo por html.escape ou remover o trecho morto. Não vale a pena testar o módulo inteiro por causa deste ticket.
- **Como verificar:** Usar grep de 'cgi' em trac/web/_fcgi.py e ver se a função que o usa é alcançável a partir de fcgi_frontend.py.
- **Owner:** a definir
- **Estado:** proposto
- **Verificação automática:** verificado
- **Próxima revisão:** junto com a revisão de código da mudança

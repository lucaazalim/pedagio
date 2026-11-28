<pedido_de_mudanca>
Ticket #13464 do Trac (enhancement, componente web frontend)

Resumo: Allow bcrypt authentication

.htpasswd file format used for Trac authentication allows for bcrypt password digest but the current Trac implementation doesn't reflect this (the user is not authenticated). I propose to add this functionality.
</pedido_de_mudanca>

<leitura_da_etapa_1>
Resumo: Permitir que a autenticação do Trac aceite senhas com hash bcrypt em arquivos .htpasswd, hoje rejeitadas.
Tipo de manutenção: aditiva
Incertezas: Não se sabe se a solução usará o módulo crypt do sistema (suporte a bcrypt depende da plataforma) ou uma biblioteca externa como bcrypt/passlib.; Não está claro se o utilitário de geração de .htpasswd (contrib) também deve gerar hashes bcrypt; ele não aparece no mapa.
</leitura_da_etapa_1>

## trac/web/auth.py
papel na rota: ponto de mudança (apontado pela IA: BasicAuthentication lê o .htpasswd e verifica os hashes (crypt, MD5, SHA); é ali que a verificação bcrypt ($2y$/$2b$) precisa ser adicionada.)
símbolos que serão tocados: BasicAuthentication, PasswordFileAuthentication, HTTPAuthentication
tarifa: 61.3/100 (alta); indicadores 0-1: exposicao=0.94, complexidade=0.52, testes=0.0, conhecimento=0.61, satd=1.0, acoplamento=0.82, impacto=0.53; quadrante: Forte candidato à ação
evidências:
- [AUT:trac/web/auth.py] 2 autor(es) nos últimos 5 anos; rjollos fez 88% dos commits
- [CC:trac/web/auth.py::LoginModule._do_login] LoginModule._do_login (linhas 145-204, 60 linhas) tem complexidade ciclomática 12
- [CHURN:trac/web/auth.py] 10 commits nos últimos 3 anos (132 no total); mais alterado que 94% dos módulos
- [COCH:trac/web/auth.py<->trac/web/main.py] trac/web/auth.py e trac/web/main.py mudaram juntos em 31 commits
- [DEP:trac/web/auth.py] importado por 1 módulo(s) do sistema: trac/web/standalone.py
- [IDADE:trac/web/auth.py] última alteração há 0 dias
- [SATD:trac/web/auth.py:315] comentário FIXME na linha 315: "FIXME pass a logger"
- [SATD:trac/web/auth.py:322] comentário FIXME na linha 322: "FIXME use a logger"
- [SATD:trac/web/auth.py:387] comentário FIXME na linha 387: "FIXME pass a logger"
- [SATD:trac/web/auth.py:397] comentário FIXME na linha 397: "FIXME use a logger"
- [TESTE:trac/web/auth.py] 2 arquivo(s) de teste importam este módulo: trac/web/tests/auth.py, trac/web/tests/main.py
contexto de SATD:trac/web/auth.py:315 (escrito há 4313 dias por cboos):
312| class BasicAuthentication(PasswordFileAuthentication):
313| 
314|     def __init__(self, htpasswd, realm):
315|         # FIXME pass a logger
316|         self.realm = realm
317|         self.crypt = crypt
318|         self.hash = {}
contexto de SATD:trac/web/auth.py:322 (escrito há 4313 dias por cboos):
319|         PasswordFileAuthentication.__init__(self, htpasswd)
320| 
321|     def load(self, filename):
322|         # FIXME use a logger
323|         self.hash = {}
324|         with open(filename, encoding='utf-8') as fd:
325|             for line in fd:
contexto de SATD:trac/web/auth.py:387 (escrito há 4313 dias por cboos):
384|     MAX_NONCES = 100
385| 
386|     def __init__(self, htdigest, realm):
387|         # FIXME pass a logger
388|         self.active_nonces = []
389|         self.realm = realm
390|         self.hash = {}
contexto de SATD:trac/web/auth.py:397 (escrito há 4313 dias por cboos):
394|         """Load account information from apache style htdigest files,
395|         only users from the specified realm are used
396|         """
397|         # FIXME use a logger
398|         self.hash = {}
399|         with open(filename, encoding='utf-8') as fd:
400|             for line in fd:
imports do módulo:
17| from abc import ABCMeta, abstractmethod
18| from base64 import b64decode, b64encode
19| from hashlib import md5, sha1
20| import hmac
21| import os
22| import re
23| import sys
24| import urllib.parse
25| import urllib.request
26| 
27| from trac.config import BoolOption, IntOption, Option
28| from trac.core import *
29| from trac.web.api import IAuthenticator, IRequestHandler
30| from trac.web.chrome import Chrome, INavigationContributor
31| from trac.util import hex_entropy, md5crypt
32| from trac.util.compat import crypt
33| from trac.util.concurrency import threading
34| from trac.util.datefmt import time_now
35| from trac.util.html import tag
36| from trac.util.translation import _, tag_

## trac/web/standalone.py
papel na rota: provável impacto (apontado pela IA: O tracd usa BasicAuthentication via --basic-auth; pode ser preciso ajustar mensagens ou a ajuda sobre os formatos suportados.)
símbolos que serão tocados: AuthenticationMiddleware, parse_args
tarifa: 80.7/100 (muito alta); indicadores 0-1: exposicao=0.88, complexidade=0.82, testes=1.0, conhecimento=0.72, satd=0.33, acoplamento=0.82, impacto=0.72; quadrante: Forte candidato à ação
evidências:
- [AUT:trac/web/standalone.py] 2 autor(es) nos últimos 5 anos; rjollos fez 95% dos commits
- [CC:trac/web/standalone.py::main] main (linhas 304-385, 82 linhas) tem complexidade ciclomática 20
- [CC:trac/web/standalone.py::parse_args] parse_args (linhas 120-301, 182 linhas) tem complexidade ciclomática 21
- [CHURN:trac/web/standalone.py] 9 commits nos últimos 3 anos (121 no total); mais alterado que 88% dos módulos
- [DEP:trac/web/standalone.py] importado por 0 módulo(s) do sistema
- [IDADE:trac/web/standalone.py] última alteração há 252 dias
- [SATD:trac/web/standalone.py:206] comentário XXX na linha 206: "XXX call this url_base_path?"
- [TESTE:trac/web/standalone.py] nenhum arquivo de teste importa este módulo diretamente
contexto de SATD:trac/web/standalone.py:206 (escrito há 2314 dias por rjollos):
203|     parser.add_argument('-q', '--unquote', action='store_true',
204|                         help="unquote PATH_INFO (may be needed when using "
205|                              "the ajp protocol)")
206|     parser.add_argument('--base-path', default='',  # XXX call this url_base_path?
207|                         help="the initial portion of the request URL's "
208|                              "\"path\"")
209| 

## setup.py
papel na rota: provável impacto (apontado pela IA: Se a solução usar a biblioteca externa bcrypt (ou passlib), ela teria de ser declarada como dependência opcional (extras_require).)
tarifa: 70.5/100 (muito alta); indicadores 0-1: exposicao=1.0, complexidade=0.12, testes=1.0, conhecimento=0.9, satd=0.0, acoplamento=0.96, impacto=0.51; quadrante: Forte candidato à ação
evidências:
- [AUT:setup.py] 1 autor(es) nos últimos 5 anos; rjollos fez 100% dos commits
- [CHURN:setup.py] 18 commits nos últimos 3 anos (245 no total); mais alterado que 100% dos módulos
- [DEP:setup.py] importado por 0 módulo(s) do sistema
- [IDADE:setup.py] última alteração há 252 dias
- [TESTE:setup.py] nenhum arquivo de teste importa este módulo diretamente

## trac/env.py
papel na rota: provável impacto (apontado pela IA: Pode ser necessário reportar a versão da biblioteca bcrypt nas informações do sistema, caso ela seja uma dependência opcional.)
símbolos que serão tocados: Environment
tarifa: 53.2/100 (alta); indicadores 0-1: exposicao=0.98, complexidade=0.56, testes=0.0, conhecimento=0.62, satd=0.0, acoplamento=0.82, impacto=0.3; quadrante: Reduzir oportunisticamente
evidências:
- [AUT:trac/env.py] 2 autor(es) nos últimos 5 anos; rjollos fez 89% dos commits
- [CC:trac/env.py::EnvironmentAdmin._do_deploy] EnvironmentAdmin._do_deploy (linhas 946-999, 54 linhas) tem complexidade ciclomática 15
- [CC:trac/env.py::EnvironmentAdmin._do_hotcopy] EnvironmentAdmin._do_hotcopy (linhas 1001-1051, 51 linhas) tem complexidade ciclomática 10
- [CC:trac/env.py::open_environment] open_environment (linhas 831-883, 53 linhas) tem complexidade ciclomática 10
- [CHURN:trac/env.py] 12 commits nos últimos 3 anos (360 no total); mais alterado que 98% dos módulos
- [DEP:trac/env.py] importado por 3 módulo(s) do sistema: trac/admin/console.py, trac/test.py, trac/web/main.py
- [IDADE:trac/env.py] última alteração há 252 dias
- [TESTE:trac/env.py] 5 arquivo(s) de teste importam este módulo: trac/db/tests/sqlite_test.py, trac/tests/env.py, trac/tests/functional/testenv.py, trac/tests/loader.py

## trac/util/concurrency.py
papel na rota: dependência usada (o código que será tocado em trac/web/auth.py usa threading, que vem daqui)
nomes usados pela mudança: threading
tarifa: 39.0/100 (moderada); indicadores 0-1: exposicao=0.54, complexidade=0.19, testes=0.0, conhecimento=0.9, satd=0.0, acoplamento=0.82, impacto=0.27; quadrante: Observar
evidências:
- [AUT:trac/util/concurrency.py] 1 autor(es) nos últimos 5 anos; rjollos fez 100% dos commits
- [CHURN:trac/util/concurrency.py] 6 commits nos últimos 3 anos (15 no total); mais alterado que 54% dos módulos
- [COCH:trac/util/concurrency.py<->trac/versioncontrol/api.py] trac/util/concurrency.py e trac/versioncontrol/api.py mudaram juntos em 3 commits
- [DEP:trac/util/concurrency.py] importado por 9 módulo(s) do sistema: trac/cache.py, trac/db/api.py, trac/db/pool.py, trac/env.py, trac/util/translation.py
- [IDADE:trac/util/concurrency.py] última alteração há 252 dias
- [TESTE:trac/util/concurrency.py] 2 arquivo(s) de teste importam este módulo: trac/util/tests/concurrency.py, tracopt/versioncontrol/svn/tests/svn_fs.py
onde threading é definido:
 9| #
10| # This software consists of voluntary contributions made by many
11| # individuals. For the exact contribution history, see the revision
12| # history and logs, available at https://trac.edgewall.org/log/.
13| 
14| try:
15|     import threading
16| except ImportError:
17|     import dummy_threading as threading
18|     threading._get_ident = lambda: 0
19| 
20| 
21| class ThreadLocal(threading.local):

## trac/util/compat.py
papel na rota: dependência usada (o código que será tocado em trac/web/auth.py usa crypt, que vem daqui)
nomes usados pela mudança: crypt
tarifa: 49.8/100 (moderada); indicadores 0-1: exposicao=0.68, complexidade=0.39, testes=0.0, conhecimento=0.9, satd=0.33, acoplamento=0.82, impacto=0.41; quadrante: Reduzir oportunisticamente
evidências:
- [AUT:trac/util/compat.py] 1 autor(es) nos últimos 5 anos; rjollos fez 100% dos commits
- [CHURN:trac/util/compat.py] 7 commits nos últimos 3 anos (76 no total); mais alterado que 68% dos módulos
- [DEP:trac/util/compat.py] importado por 7 módulo(s) do sistema: trac/config.py, trac/db/mysql_backend.py, trac/db/postgres_backend.py, trac/env.py, trac/notification/mail.py
- [IDADE:trac/util/compat.py] última alteração há 252 dias
- [SATD:trac/util/compat.py:32] comentário DEPRECATED na linha 32: "encrypt method deprecated in favor of hash in passlib 1.7"
- [TESTE:trac/util/compat.py] 8 arquivo(s) de teste importam este módulo: trac/tests/config.py, trac/tests/env.py, trac/tests/functional/compat.py, trac/tests/functional/svntestenv.py
contexto de SATD:trac/util/compat.py:32 (escrito há 2149 dias por rjollos):
29|         crypt = None
30|     else:
31|         def crypt(secret, salt):
32|             # encrypt method deprecated in favor of hash in passlib 1.7
33|             if hasattr(des_crypt, 'hash'):
34|                 return des_crypt.using(salt=salt).hash(secret)
35|             else:
onde crypt é definido:
18| import subprocess
19| import time
20| 
21| 
22| # Windows doesn't have a crypt module by default.
23| try:
24|     from crypt import crypt
25| except ImportError:
26|     try:
27|         from passlib.hash import des_crypt
28|     except ImportError:
29|         crypt = None
30|     else:

## trac/util/__init__.py
papel na rota: dependência usada (o código que será tocado em trac/web/auth.py usa md5crypt, que vem daqui)
nomes usados pela mudança: md5crypt
tarifa: 55.8/100 (alta); indicadores 0-1: exposicao=0.81, complexidade=0.66, testes=0.0, conhecimento=0.72, satd=0.33, acoplamento=0.82, impacto=0.43; quadrante: Reduzir oportunisticamente
evidências:
- [AUT:trac/util/__init__.py] 2 autor(es) nos últimos 5 anos; rjollos fez 95% dos commits
- [CC:trac/util/__init__.py::copytree] copytree (linhas 516-567, 52 linhas) tem complexidade ciclomática 16
- [CC:trac/util/__init__.py::get_pkginfo] get_pkginfo (linhas 816-901, 86 linhas) tem complexidade ciclomática 26
- [CC:trac/util/__init__.py::get_sources] get_sources (linhas 791-813, 23 linhas) tem complexidade ciclomática 12
- [CC:trac/util/__init__.py::md5crypt] md5crypt (linhas 969-1044, 76 linhas) tem complexidade ciclomática 12
- [CC:trac/util/__init__.py::native_path] native_path (linhas 100-124, 25 linhas) tem complexidade ciclomática 12
- [CHURN:trac/util/__init__.py] 8 commits nos últimos 3 anos (231 no total); mais alterado que 81% dos módulos
- [DEP:trac/util/__init__.py] importado por 62 módulo(s) do sistema: sample-plugins/workflow/CodeReview.py, sample-plugins/workflow/MilestoneOperation.py, trac/attachment.py, trac/config.py, trac/db/mysql_backend.py
- [IDADE:trac/util/__init__.py] última alteração há 252 dias
- [SATD:trac/util/__init__.py:552] comentário XXX na linha 552: "XXX What about devices, sockets etc.?"
- [TAM:trac/util/__init__.py] 1137 linhas de código (sem comentários e linhas em branco)
- [TESTE:trac/util/__init__.py] 21 arquivo(s) de teste importam este módulo: trac/admin/tests/web_ui.py, trac/mimeview/tests/pygments.py, trac/prefs/tests/web_ui.py, trac/tests/config.py
contexto de SATD:trac/util/__init__.py:552 (escrito há 5150 dias por rblank):
549|                 else:
550|                     remove_if_overwriting(dstname)
551|                     shutil.copy2(srcname, dstname)
552|                 # XXX What about devices, sockets etc.?
553|             except (IOError, OSError) as why:
554|                 errors.append((srcname, dstname, str(why)))
555|             # catch the Error from the recursive copytree so that we can
definição de md5crypt:
 969| def md5crypt(password, salt, magic='$1$'):
 970|     """Based on FreeBSD src/lib/libcrypt/crypt.c 1.2
 971| 
 972|     :param password: the plain text password to crypt
 973|     :param salt: the raw salt
 974|     :param magic: our magic string
 975|     """
 976|     magic_arg = magic
 977|     salt_arg = salt
 978|     password = to_utf8(password)
 979|     magic = to_utf8(magic)
 980|     salt = to_utf8(salt)
 981| 
 982|     # /* The password first, since that is what is most unknown */
 983|     # /* Then our magic string */
 984|     # /* Then the raw salt */
 985|     m = hashlib.md5(password + magic + salt)
 986| 
 987|     # /* Then just as many characters of the MD5(pw,salt,pw) */
 988|     mixin = hashlib.md5(password + salt + password).digest()
 989|     m.update(bytes(mixin[i % 16] for i in range(len(password))))
 990| 
 991|     # /* Then something really weird... */
 992|     # Also really broken, as far as I can tell.  -m
 993|     def iter_password_or_zero():
 994|         i = len(password)
 995|         while i:
 996|             if i & 1:
 997|                 yield 0
 998|             else:
 999|                 yield password[0]
1000|             i >>= 1
1001|     m.update(bytes(iter_password_or_zero()))
1002| 
1003|     final = m.digest()
1004| 
1005|     # /* and now, just to make sure things don't run too fast */
1006|     for i in range(1000):
1007|         m2 = hashlib.md5()
1008|         if i & 1:
1009|             m2.update(password)

<codigo_dos_pontos_de_mudanca>
### trac/web/auth.py :: BasicAuthentication.load (complexidade 8)
321|     def load(self, filename):
322|         # FIXME use a logger
323|         self.hash = {}
324|         with open(filename, encoding='utf-8') as fd:
325|             for line in fd:
326|                 line = line.split('#')[0].strip()
327|                 if not line:
328|                     continue
329|                 try:
330|                     u, h = line.split(':')[:2]
331|                 except ValueError:
332|                     print("Warning: invalid password line in %s: %s"
333|                           % (filename, line), file=sys.stderr)
334|                     continue
335|                 if '$' in h or h.startswith('{SHA}') or self.crypt:
336|                     self.hash[u] = h
337|                 else:
338|                     print('Warning: cannot parse password for user "%s" '
339|                           'without the "crypt" module. Install the passlib '
340|                           'package from PyPI' % u, file=sys.stderr)
341| 
342|         if self.hash == {}:
343|             print("Warning: found no users in file:", filename,
344|                   file=sys.stderr)

### trac/web/auth.py :: BasicAuthentication.do_auth (complexidade 5)
365|     def do_auth(self, environ, start_response):
366|         header = environ.get('HTTP_AUTHORIZATION')
367|         if header and header.startswith('Basic'):
368|             auth = str(b64decode(header[6:]), 'utf-8').split(':', 1)
369|             if len(auth) == 2:
370|                 user, password = auth
371|                 if self.test(user, password):
372|                     return user
373| 
374|         headers = [('WWW-Authenticate', 'Basic realm="%s"' % self.realm),
375|                    ('Content-Length', '0')]
376|         write = start_response('401 Unauthorized', headers)
377|         write(b'')

### trac/web/auth.py :: BasicAuthentication.test (complexidade 4)
346|     def test(self, user, password):
347|         self.check_reload()
348|         the_hash = self.hash.get(user)
349|         if the_hash is None:
350|             return False
351| 
352|         if the_hash.startswith('{SHA}'):
353|             hash_ = str(b64encode(sha1(password.encode('utf-8')).digest()),
354|                         'ascii')
355|             return hmac.compare_digest(hash_, the_hash[5:])
356| 
357|         if '$' not in the_hash:
358|             return hmac.compare_digest(self.crypt(password, the_hash[:2]),
359|                                        the_hash)
360| 
361|         magic, salt = the_hash[1:].split('$')[:2]
362|         magic = '$' + magic + '$'
363|         return hmac.compare_digest(md5crypt(password, salt, magic), the_hash)

### trac/web/auth.py :: PasswordFileAuthentication.check_reload (complexidade 2)
304|     def check_reload(self):
305|         with self._lock:
306|             mtime = os.stat(self.filename).st_mtime
307|             if mtime != self.mtime:
308|                 self.mtime = mtime
309|                 self.load(self.filename)

### trac/web/auth.py :: PasswordFileAuthentication.__init__ (complexidade 1)
298|     def __init__(self, filename):
299|         self.filename = filename
300|         self.mtime = os.stat(filename).st_mtime
301|         self.load(self.filename)
302|         self._lock = threading.Lock()

### trac/web/auth.py :: HTTPAuthentication.do_auth (complexidade 1)
293|     def do_auth(self, environ, start_response):
294|         pass
</codigo_dos_pontos_de_mudanca>
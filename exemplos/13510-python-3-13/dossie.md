<pedido_de_mudanca>
Ticket #13510 do Trac (defect, componente general)

Resumo: cgi, crypt and smtpd modules are deprecated since Python 3.11 and will be removed in Python 3.13

* [https://docs.python.org/3/whatsnew/3.11.html What’s New In Python 3.11 — Python 3.11.1 documentation]
 * [https://peps.python.org/pep-0594/ PEP 594 – Removing dead batteries from the standard library | peps.python.org]

{{{
trac/util/compat.py:25: DeprecationWarning: 'crypt' is deprecated and slated for removal in Python 3.13
  from crypt import crypt
trac/web/api.py:20: DeprecationWarning: 'cgi' is deprecated and slated for removal in Python 3.13
  import cgi
trac/tests/notification.py:22: DeprecationWarning: The asyncore module is deprecated and will be removed in Python 3.12. The recommended replacement is asyncio
  import asyncore
trac/tests/notification.py:27: DeprecationWarning: The smtpd module is deprecated and unmaintained and will be removed in Python 3.12.  Please see aiosmtpd (https://aiosmtpd.readthedocs.io/) for the recommended replacement.
  import smtpd
/usr/lib/python3.11/smtpd.py:97: DeprecationWarning: The asynchat module is deprecated and will be removed in Python 3.12. The recommended replacement is asyncio
  import asynchat
trac/tests/attachment.py:770: DeprecationWarning: unittest.makeSuite() is deprecated and will be removed in Python 3.13. Please use unittest.TestLoader.loadTestsFromTestCase() instead.
  suite.addTest(unittest.makeSuite(AttachmentTestCase))
...
}}}

{{{
$ git grep '\(import\|from\) *\<\(audioop\|cgi\|cgitb\|chunk\|crypt\|imghdr\|mailcap\|msilib\|nntplib\|nis\|ossaudiodev\|pipes\|smtpd\|sndhdr\|spwd\|sunau\|telnetlib\|uu\|xdrlib\)\>'
contrib/htpasswd.py:from trac.util.compat import crypt, wait_for_file_mtime_change
trac/tests/notification.py:import smtpd
trac/util/compat.py:    from crypt import crypt
trac/web/_fcgi.py:        import cgi
trac/web/api.py:import cgi
trac/web/auth.py:from trac.util.compat import crypt
trac/web/main.py:import cgi
trac/web/tests/auth.py:from trac.util.compat import crypt
}}}
</pedido_de_mudanca>

<leitura_da_etapa_1>
Resumo: Remover a dependência dos módulos cgi, crypt e smtpd da biblioteca padrão, obsoletos desde o Python 3.11 e removidos no 3.13, substituindo seus usos no código do Trac.
Tipo de manutenção: adaptativa
Incertezas: contrib/htpasswd.py também importa crypt, mas não aparece no mapa, então não foi listado.; As correções de testes (trac/tests/notification.py com smtpd/asyncore e unittest.makeSuite) ficam para a etapa de testes.; Pelo mapa não dá para saber se cgi é usado em trac/web/main.py só para escape ou também para parsing.; O substituto de crypt (passlib, bcrypt ou degradação controlada) não está definido no ticket.
</leitura_da_etapa_1>

## trac/web/api.py
papel na rota: ponto de mudança (apontado pela IA: Importa cgi e provavelmente usa cgi.FieldStorage (via _FieldStorage) para interpretar os argumentos e uploads da requisição. Esse parsing terá de ser reimplementado, por exemplo com email/multipart.)
símbolos que serão tocados: _FieldStorage, Request, _RequestArgs
tarifa: 68.6/100 (muito alta); indicadores 0-1: exposicao=0.86, complexidade=0.7, testes=0.0, conhecimento=0.9, satd=1.0, acoplamento=0.96, impacto=0.65; quadrante: Forte candidato à ação
evidências:
- [AUT:trac/web/api.py] 1 autor(es) nos últimos 5 anos; rjollos fez 100% dos commits
- [CC:trac/web/api.py::Request._parse_arg_list] Request._parse_arg_list (linhas 922-971, 50 linhas) tem complexidade ciclomática 13
- [CC:trac/web/api.py::Request.redirect] Request.redirect (linhas 742-780, 39 linhas) tem complexidade ciclomática 10
- [CC:trac/web/api.py::Request.write] Request.write (linhas 855-893, 39 linhas) tem complexidade ciclomática 10
- [CHURN:trac/web/api.py] 9 commits nos últimos 3 anos (226 no total); mais alterado que 86% dos módulos
- [COCH:trac/web/api.py<->trac/web/main.py] trac/web/api.py e trac/web/main.py mudaram juntos em 65 commits
- [DEP:trac/web/api.py] importado por 25 módulo(s) do sistema: trac/about.py, trac/admin/web_ui.py, trac/mimeview/api.py, trac/mimeview/pygments.py, trac/prefs/web_ui.py
- [IDADE:trac/web/api.py] última alteração há 261 dias
- [SATD:trac/web/api.py:756] comentário TEMPORARY na linha 756: "'Found' -- normal temporary redirect"
- [SATD:trac/web/api.py:765] comentário WORKAROUND na linha 765: "Workaround #10382, IE6-IE9 bug when post and redirect with hash"
- [SATD:trac/web/api.py:939] comentário FOR NOW na linha 939: "requests. We'll keep the pre 2.6 behaviour for now..."
- [TESTE:trac/web/api.py] 22 arquivo(s) de teste importam este módulo: trac/admin/tests/web_ui.py, trac/mimeview/tests/api.py, trac/notification/tests/prefs.py, trac/prefs/tests/web_ui.py
contexto de SATD:trac/web/api.py:756 (escrito há 6141 dias por cmlenz):
753|         elif self.method == 'POST':
754|             status = 303 # 'See Other' -- safe to use in response to a POST
755|         else:
756|             status = 302 # 'Found' -- normal temporary redirect
757| 
758|         self.send_response(status)
759|         if not url.startswith(('http://', 'https://')):
contexto de SATD:trac/web/api.py:765 (escrito há 3424 dias por jomae):
762|             url = urllib.parse.urlunparse((scheme, host, url, None, None,
763|                                            None))
764| 
765|         # Workaround #10382, IE6-IE9 bug when post and redirect with hash
766|         if status == 303 and '#' in url:
767|             user_agent = self.environ.get('HTTP_USER_AGENT', '')
768|             match_trident = self._trident_re.search(user_agent)
contexto de SATD:trac/web/api.py:939 (escrito há 5109 dias por jonas):
936| 
937|         # Python 2.6 introduced a backwards incompatible change for
938|         # FieldStorage where QUERY_STRING is no longer ignored for POST
939|         # requests. We'll keep the pre 2.6 behaviour for now...
940|         if self.method == 'POST':
941|             qs_on_post = self.environ.pop('QUERY_STRING', '')
942|         try:
imports do módulo:
17| from abc import ABCMeta
18| from http.cookies import CookieError, BaseCookie, SimpleCookie
19| from http.server import BaseHTTPRequestHandler
20| import cgi
21| from datetime import datetime
22| import hashlib
23| import io
24| import mimetypes
25| import os
26| import re
27| import sys
28| import tempfile
29| import urllib.parse
30| 
31| from trac.core import Interface, TracBaseError, TracError
32| from trac.util import as_bool, as_int, get_last_traceback, lazy, \
33|                       normalize_filename
34| from trac.util.datefmt import http_date, localtz
35| from trac.util.html import Fragment, tag
36| from trac.util.text import empty, exception_to_unicode, to_unicode
37| from trac.util.translation import _, N_, tag_
38| from trac.web.href import Href
39| from trac.web.wsgi import _FileWrapper, is_client_disconnect_exception

## trac/util/compat.py
papel na rota: ponto de mudança (apontado pela IA: Faz 'from crypt import crypt' e reexporta crypt para o resto do sistema. A importação precisa ficar condicional ou ser trocada por outra implementação, como passlib.)
símbolos que serão tocados: wait_for_file_mtime_change
tarifa: 46.5/100 (moderada); indicadores 0-1: exposicao=0.86, complexidade=0.39, testes=0.0, conhecimento=0.6, satd=0.0, acoplamento=0.82, impacto=0.25; quadrante: Reduzir oportunisticamente
evidências:
- [AUT:trac/util/compat.py] 2 autor(es) nos últimos 5 anos; rjollos fez 88% dos commits
- [CHURN:trac/util/compat.py] 9 commits nos últimos 3 anos (78 no total); mais alterado que 86% dos módulos
- [DEP:trac/util/compat.py] importado por 7 módulo(s) do sistema: trac/config.py, trac/db/mysql_backend.py, trac/db/postgres_backend.py, trac/env.py, trac/notification/mail.py
- [IDADE:trac/util/compat.py] última alteração há 1 dias
- [TESTE:trac/util/compat.py] 8 arquivo(s) de teste importam este módulo: trac/tests/config.py, trac/tests/env.py, trac/tests/functional/compat.py, trac/tests/functional/svntestenv.py
imports do módulo:
16| import errno
17| import hmac
18| import os
19| import subprocess
20| import time
21| 
22| 
23| try:
24|     from passlib.context import CryptContext
25| except ImportError:
26|     # Windows doesn't have a crypt module by default.
27|     try:
28|         from crypt import crypt
29|     except ImportError:
30|         verify_hash = None
31|     else:
32|         def verify_hash(secret, the_hash):
33|             return hmac.compare_digest(crypt(secret, the_hash), the_hash)
34| else:
35|     def verify_hash(secret, the_hash):
36|         ctx = CryptContext(schemes=['bcrypt', 'sha256_crypt',
37|                                     'sha512_crypt', 'des_crypt'])
38|         try:
39|             return ctx.verify(secret, the_hash)
40|         except ValueError:
41|             return False
42| 
43| 
44| def rpartition(s, sep):
45|     return s.rpartition(sep)
46| 
47| # An error is raised by subprocess if we ever pass close_fds=True on Windows.
48| # We want it to be True on all other platforms to not leak file descriptors.
49| close_fds = os.name != 'nt'
50| 
51| 
52| def wait_for_file_mtime_change(filename):
53|     """This function is typically called before a file save operation,
54|     waiting if necessary for the file modification time to change. The
55|     purpose is to avoid successive file updates going undetected by the
56|     caching mechanism that depends on a change in the file modification

## trac/web/main.py
papel na rota: ponto de mudança (apontado pela IA: Importa cgi diretamente. Provavelmente usa cgi.escape ou funções de parsing, que precisam ser substituídas.)
símbolos que serão tocados: RequestDispatcher, dispatch_request, send_internal_error
tarifa: 62.2/100 (alta); indicadores 0-1: exposicao=0.96, complexidade=0.93, testes=0.0, conhecimento=0.76, satd=0.0, acoplamento=0.82, impacto=0.42; quadrante: Reduzir oportunisticamente
evidências:
- [AUT:trac/web/main.py] 2 autor(es) nos últimos 5 anos; rjollos fez 97% dos commits
- [CC:trac/web/main.py::RequestDispatcher.dispatch] RequestDispatcher.dispatch (linhas 193-302, 110 linhas) tem complexidade ciclomática 29
- [CC:trac/web/main.py::dispatch_request] dispatch_request (linhas 478-639, 162 linhas) tem complexidade ciclomática 35
- [CC:trac/web/main.py::get_environments] get_environments (linhas 867-898, 32 linhas) tem complexidade ciclomática 11
- [CC:trac/web/main.py::send_internal_error] send_internal_error (linhas 690-801, 112 linhas) tem complexidade ciclomática 25
- [CHURN:trac/web/main.py] 11 commits nos últimos 3 anos (384 no total); mais alterado que 96% dos módulos
- [DEP:trac/web/main.py] importado por 4 módulo(s) do sistema: trac/web/cgi_frontend.py, trac/web/fcgi_frontend.py, trac/web/modpython_frontend.py, trac/web/standalone.py
- [IDADE:trac/web/main.py] última alteração há 261 dias
- [TESTE:trac/web/main.py] 2 arquivo(s) de teste importam este módulo: trac/web/tests/api.py, trac/web/tests/main.py
imports do módulo:
19| import cgi
20| import fnmatch
21| from functools import partial
22| import gc
23| import io
24| import locale
25| import os
26| import pkg_resources
27| from pprint import pformat, pprint
28| import re
29| import sys
30| import traceback
31| from urllib.parse import urlparse
32| 
33| from jinja2 import FileSystemLoader
34| 
35| from trac import __version__ as TRAC_VERSION
36| from trac.config import BoolOption, ChoiceOption, ConfigSection, \
37|                         ConfigurationError, ExtensionOption, Option, \
38|                         OrderedExtensionsOption
39| from trac.core import *
40| from trac.env import open_environment
41| from trac.loader import get_plugin_info, match_plugins_to_frames
42| from trac.perm import PermissionCache, PermissionError
43| from trac.resource import ResourceNotFound
44| from trac.util import arity, get_frame_info, get_last_traceback, hex_entropy, \
45|                       lazy, read_file, safe_repr, translation
46| from trac.util.concurrency import get_thread_id
47| from trac.util.datefmt import format_datetime, localtz, timezone, user_time
48| from trac.util.html import tag, valid_html_bytes
49| from trac.util.text import (exception_to_unicode, jinja2env, shorten_line,
50|                             to_unicode, to_utf8, unicode_quote)
51| from trac.util.translation import _, get_negotiated_locale, has_babel, \
52|                                   safefmt, tag_
53| from trac.web.api import HTTPBadRequest, HTTPException, HTTPForbidden, \
54|                          HTTPInternalServerError, HTTPNotFound, IAuthenticator, \
55|                          IRequestFilter, IRequestHandler, Request, \
56|                          RequestDone, TracNotImplementedError, \
57|                          is_valid_default_handler
58| from trac.web.chrome import Chrome, ITemplateProvider, add_notice, \
59|                             add_stylesheet, add_warning

## trac/web/_fcgi.py
papel na rota: ponto de mudança (apontado pela IA: Faz um 'import cgi' local, provavelmente para uma página de teste ou depuração. Essa importação precisa ser removida ou substituída.)
símbolos que serão tocados: Request, CGIRequest, WSGIServer
tarifa: 53.3/100 (alta); indicadores 0-1: exposicao=0.07, complexidade=0.91, testes=1.0, conhecimento=0.34, satd=0.0, acoplamento=0.82, impacto=0.56; quadrante: Analisar contexto
evidências:
- [AUT:trac/web/_fcgi.py] 2 autor(es) nos últimos 5 anos; rjollos fez 71% dos commits
- [CC:trac/web/_fcgi.py::Connection.process_input] Connection.process_input (linhas 670-705, 36 linhas) tem complexidade ciclomática 12
- [CC:trac/web/_fcgi.py::Server._setupSocket] Server._setupSocket (linhas 972-1022, 51 linhas) tem complexidade ciclomática 13
- [CC:trac/web/_fcgi.py::Server.run] Server.run (linhas 1046-1097, 52 linhas) tem complexidade ciclomática 11
- [CC:trac/web/_fcgi.py::WSGIServer.handler] WSGIServer.handler (linhas 1161-1261, 101 linhas) tem complexidade ciclomática 30
- [CHURN:trac/web/_fcgi.py] 4 commits nos últimos 3 anos (37 no total); mais alterado que 7% dos módulos
- [DEP:trac/web/_fcgi.py] importado por 1 módulo(s) do sistema: trac/web/fcgi_frontend.py
- [IDADE:trac/web/_fcgi.py] última alteração há 122 dias
- [TAM:trac/web/_fcgi.py] 1018 linhas de código (sem comentários e linhas em branco)
- [TESTE:trac/web/_fcgi.py] nenhum arquivo de teste importa este módulo diretamente
imports do módulo:
42| import _thread
43| import codecs
44| import errno
45| import io
46| import os
47| import select
48| import signal
49| import socket
50| import struct
51| import sys
52| import threading
53| import traceback

## trac/web/auth.py
papel na rota: ponto de mudança (apontado pela IA: Importa crypt de trac.util.compat para validar senhas htpasswd. Deve tratar a ausência de crypt quando o módulo for removido.)
símbolos que serão tocados: HTTPAuthentication, PasswordFileAuthentication, BasicAuthentication
tarifa: 60.2/100 (alta); indicadores 0-1: exposicao=0.96, complexidade=0.5, testes=0.0, conhecimento=0.53, satd=1.0, acoplamento=0.82, impacto=0.51; quadrante: Forte candidato à ação
evidências:
- [AUT:trac/web/auth.py] 2 autor(es) nos últimos 5 anos; rjollos fez 83% dos commits
- [CC:trac/web/auth.py::LoginModule._do_login] LoginModule._do_login (linhas 146-205, 60 linhas) tem complexidade ciclomática 12
- [CHURN:trac/web/auth.py] 11 commits nos últimos 3 anos (133 no total); mais alterado que 96% dos módulos
- [COCH:trac/web/auth.py<->trac/web/main.py] trac/web/auth.py e trac/web/main.py mudaram juntos em 31 commits
- [DEP:trac/web/auth.py] importado por 1 módulo(s) do sistema: trac/web/standalone.py
- [IDADE:trac/web/auth.py] última alteração há 8 dias
- [SATD:trac/web/auth.py:316] comentário FIXME na linha 316: "FIXME pass a logger"
- [SATD:trac/web/auth.py:323] comentário FIXME na linha 323: "FIXME use a logger"
- [SATD:trac/web/auth.py:396] comentário FIXME na linha 396: "FIXME pass a logger"
- [SATD:trac/web/auth.py:406] comentário FIXME na linha 406: "FIXME use a logger"
- [TESTE:trac/web/auth.py] 2 arquivo(s) de teste importam este módulo: trac/web/tests/auth.py, trac/web/tests/main.py
contexto de SATD:trac/web/auth.py:316 (escrito há 4322 dias por cboos):
313| class BasicAuthentication(PasswordFileAuthentication):
314| 
315|     def __init__(self, htpasswd, realm):
316|         # FIXME pass a logger
317|         self.realm = realm
318|         self.verify = verify_hash
319|         self.hash = {}
contexto de SATD:trac/web/auth.py:323 (escrito há 4322 dias por cboos):
320|         PasswordFileAuthentication.__init__(self, htpasswd)
321| 
322|     def load(self, filename):
323|         # FIXME use a logger
324|         self.hash = {}
325|         with open(filename, encoding='utf-8') as fd:
326|             for line in fd:
contexto de SATD:trac/web/auth.py:396 (escrito há 4322 dias por cboos):
393|     MAX_NONCES = 100
394| 
395|     def __init__(self, htdigest, realm):
396|         # FIXME pass a logger
397|         self.active_nonces = []
398|         self.realm = realm
399|         self.hash = {}
contexto de SATD:trac/web/auth.py:406 (escrito há 4322 dias por cboos):
403|         """Load account information from apache style htdigest files,
404|         only users from the specified realm are used
405|         """
406|         # FIXME use a logger
407|         self.hash = {}
408|         with open(filename, encoding='utf-8') as fd:
409|             for line in fd:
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
32| from trac.util.compat import verify_hash
33| from trac.util.concurrency import threading
34| from trac.util.datefmt import time_now
35| from trac.util.html import tag
36| from trac.util.text import exception_to_unicode
37| from trac.util.translation import _, tag_

## trac/web/standalone.py
papel na rota: provável impacto (apontado pela IA: Configura a autenticação Basic e Digest do servidor standalone usando as classes de trac/web/auth.py, que dependem de crypt. Pode precisar acompanhar a mudança.)
símbolos que serão tocados: AuthenticationMiddleware, main
tarifa: 80.0/100 (muito alta); indicadores 0-1: exposicao=0.86, complexidade=0.81, testes=1.0, conhecimento=0.72, satd=0.33, acoplamento=0.82, impacto=0.72; quadrante: Forte candidato à ação
evidências:
- [AUT:trac/web/standalone.py] 2 autor(es) nos últimos 5 anos; rjollos fez 95% dos commits
- [CC:trac/web/standalone.py::main] main (linhas 304-385, 82 linhas) tem complexidade ciclomática 20
- [CC:trac/web/standalone.py::parse_args] parse_args (linhas 120-301, 182 linhas) tem complexidade ciclomática 21
- [CHURN:trac/web/standalone.py] 9 commits nos últimos 3 anos (121 no total); mais alterado que 86% dos módulos
- [DEP:trac/web/standalone.py] importado por 0 módulo(s) do sistema
- [IDADE:trac/web/standalone.py] última alteração há 261 dias
- [SATD:trac/web/standalone.py:206] comentário XXX na linha 206: "XXX call this url_base_path?"
- [TESTE:trac/web/standalone.py] nenhum arquivo de teste importa este módulo diretamente
contexto de SATD:trac/web/standalone.py:206 (escrito há 2322 dias por rjollos):
203|     parser.add_argument('-q', '--unquote', action='store_true',
204|                         help="unquote PATH_INFO (may be needed when using "
205|                              "the ajp protocol)")
206|     parser.add_argument('--base-path', default='',  # XXX call this url_base_path?
207|                         help="the initial portion of the request URL's "
208|                              "\"path\"")
209| 

## trac/util/__init__.py
papel na rota: dependência usada (o código que será tocado em trac/web/api.py usa as_bool, as_int, lazy, normalize_filename, que vem daqui)
nomes usados pela mudança: as_bool, as_int, lazy, normalize_filename
tarifa: 52.3/100 (alta); indicadores 0-1: exposicao=0.86, complexidade=0.48, testes=0.0, conhecimento=0.65, satd=0.33, acoplamento=0.82, impacto=0.37; quadrante: Reduzir oportunisticamente
evidências:
- [AUT:trac/util/__init__.py] 3 autor(es) nos últimos 5 anos; rjollos fez 91% dos commits
- [CC:trac/util/__init__.py::copytree] copytree (linhas 516-567, 52 linhas) tem complexidade ciclomática 16
- [CC:trac/util/__init__.py::get_pkginfo] get_pkginfo (linhas 816-901, 86 linhas) tem complexidade ciclomática 26
- [CC:trac/util/__init__.py::get_sources] get_sources (linhas 791-813, 23 linhas) tem complexidade ciclomática 12
- [CC:trac/util/__init__.py::md5crypt] md5crypt (linhas 969-1044, 76 linhas) tem complexidade ciclomática 12
- [CC:trac/util/__init__.py::native_path] native_path (linhas 100-124, 25 linhas) tem complexidade ciclomática 12
- [CHURN:trac/util/__init__.py] 9 commits nos últimos 3 anos (232 no total); mais alterado que 86% dos módulos
- [DEP:trac/util/__init__.py] importado por 62 módulo(s) do sistema: sample-plugins/workflow/CodeReview.py, sample-plugins/workflow/MilestoneOperation.py, trac/attachment.py, trac/config.py, trac/db/mysql_backend.py
- [IDADE:trac/util/__init__.py] última alteração há 6 dias
- [SATD:trac/util/__init__.py:552] comentário XXX na linha 552: "XXX What about devices, sockets etc.?"
- [TAM:trac/util/__init__.py] 1137 linhas de código (sem comentários e linhas em branco)
- [TESTE:trac/util/__init__.py] 21 arquivo(s) de teste importam este módulo: trac/admin/tests/web_ui.py, trac/mimeview/tests/pygments.py, trac/prefs/tests/web_ui.py, trac/tests/config.py
contexto de SATD:trac/util/__init__.py:552 (escrito há 5159 dias por rblank):
549|                 else:
550|                     remove_if_overwriting(dstname)
551|                     shutil.copy2(srcname, dstname)
552|                 # XXX What about devices, sockets etc.?
553|             except (IOError, OSError) as why:
554|                 errors.append((srcname, dstname, str(why)))
555|             # catch the Error from the recursive copytree so that we can
definição de normalize_filename:
133| def normalize_filename(filepath):
134|     # We try to normalize the filename to unicode NFC if we can.
135|     # Files from OS X might be in NFD.
136|     if not isinstance(filepath, str):
137|         filepath = str(filepath, 'utf-8')
138|     filepath = unicodedata.normalize('NFC', filepath)
139|     # Replace control codes with spaces, e.g. NUL, LF, DEL, U+009F
140|     filepath = _control_codes_re.sub(' ', filepath)
141|     # Replace backslashes with slashes if filename is Windows full path
142|     if filepath.startswith('\\') or re.match(r'[A-Za-z]:\\', filepath):
143|         filepath = filepath.replace('\\', '/')
144|     # We want basename to be delimited by only slashes on all platforms
145|     filename = posixpath.basename(filepath)
146|     filename = stripws(filename)
147|     return filename
definição de as_int:
1359| def as_int(s, default=None, min=None, max=None):
1360|     """Convert s to an int and limit it to the given range, or return default
1361|     if unsuccessful.
1362| 
1363|     :since 1.3.6: the default value of the `default` argument is `None`
1364|     """
1365|     return _as_numeric(int, s, default, min, max)
definição de as_bool:
1377| def as_bool(value, default=False):
1378|     """Convert the given value to a `bool`.
1379| 
1380|     If `value` is a string, return `True` for any of "yes", "true",
1381|     "enabled", "on" or non-zero numbers, ignoring case. For non-string
1382|     arguments, return the argument converted to a `bool`, or `default`
1383|     if the conversion fails.
1384| 
1385|     :since 1.2: the `default` argument can be specified.
1386|     """
1387|     if isinstance(value, str):
1388|         try:
1389|             return bool(float(value))
1390|         except ValueError:
1391|             value = value.strip().lower()
1392|             if value in ('yes', 'true', 'enabled', 'on'):
1393|                 return True
1394|             elif value in ('no', 'false', 'disabled', 'off'):
1395|                 return False
1396|             else:
1397|                 return default
1398|     try:
1399|         return bool(value)
1400|     except (TypeError, ValueError):
1401|         return default
onde lazy é definido:
1284|             begin = end = rev
1285|     if begin is not None:
1286|         store()
1287|     return ','.join(ranges)
1288| 
1289| 
1290| class lazy(object):
1291|     """A lazily-evaluated attribute.
1292| 
1293|     :since: 1.0
1294|     """
1295| 
1296|     def __init__(self, fn):

## trac/util/translation.py
papel na rota: dependência usada (o código que será tocado em trac/web/api.py usa _, tag_, que vem daqui)
nomes usados pela mudança: _, tag_
tarifa: 53.0/100 (alta); indicadores 0-1: exposicao=0.79, complexidade=0.39, testes=0.0, conhecimento=0.7, satd=0.67, acoplamento=0.82, impacto=0.44; quadrante: Reduzir oportunisticamente
evidências:
- [AUT:trac/util/translation.py] 2 autor(es) nos últimos 5 anos; rjollos fez 94% dos commits
- [CHURN:trac/util/translation.py] 8 commits nos últimos 3 anos (95 no total); mais alterado que 79% dos módulos
- [DEP:trac/util/translation.py] importado por 71 módulo(s) do sistema: sample-plugins/HelloWorld.py, sample-plugins/workflow/DeleteTicket.py, sample-plugins/workflow/MilestoneOperation.py, trac/about.py, trac/admin/api.py
- [IDADE:trac/util/translation.py] última alteração há 261 dias
- [SATD:trac/util/translation.py:181] comentário FIXME na linha 181: "FIXME: The following always returns True: either a translation is"
- [SATD:trac/util/translation.py:449] comentário TODO na linha 449: "TODO (1.3.2) do the same for pluralize (ngettext/dngettext_noop)"
- [TESTE:trac/util/translation.py] 8 arquivo(s) de teste importam este módulo: trac/admin/tests/console.py, trac/admin/tests/functional.py, trac/db/tests/sqlite_test.py, trac/prefs/tests/functional.py
contexto de SATD:trac/util/translation.py:181 (escrito há 4383 dias por rblank):
178|                 get_locale, env_path = self._current.args
179|                 self._current.args = None
180|                 self.activate(get_locale(), env_path)
181|             # FIXME: The following always returns True: either a translation is
182|             # active, or activation has failed.
183|             return self._current.translations is not None \
184|                    or self._activate_failed
contexto de SATD:trac/util/translation.py:449 (escrito há 2156 dias por cboos):
446|     msgid = ' '.join(msgid.split())  # avoid to extract ' '
447|     return gettext(msgid, **kwargs)
448| 
449| # TODO (1.3.2) do the same for pluralize (ngettext/dngettext_noop)
450| 
451| functions = {
452|     '_': gettext,
onde _ é definido:
293|             if symbol == 'N_':
294|                 return _noop
295|             return lambda *args, **kw: _functions[symbol](domain, *args, **kw)
296|         return [wrapdomain(s) for s in symbols]
297| 
298|     gettext = translations.gettext
299|     _ = gettext
300|     dgettext = translations.dgettext
301|     ngettext = translations.ngettext
302|     dngettext = translations.dngettext
303|     tgettext = translations.tgettext
304|     tag_ = tgettext
305|     dtgettext = translations.dtgettext
onde tag_ é definido:
298|     gettext = translations.gettext
299|     _ = gettext
300|     dgettext = translations.dgettext
301|     ngettext = translations.ngettext
302|     dngettext = translations.dngettext
303|     tgettext = translations.tgettext
304|     tag_ = tgettext
305|     dtgettext = translations.dtgettext
306|     tngettext = translations.tngettext
307|     tagn_ = tngettext
308|     dtngettext = translations.dtngettext
309| 
310|     def add_domain(domain, env_path, locale_dir):

## trac/util/datefmt.py
papel na rota: dependência usada (o código que será tocado em trac/web/api.py usa http_date, localtz, que vem daqui)
nomes usados pela mudança: http_date, localtz
tarifa: 50.3/100 (alta); indicadores 0-1: exposicao=0.86, complexidade=0.19, testes=0.0, conhecimento=0.9, satd=0.33, acoplamento=0.82, impacto=0.36; quadrante: Reduzir oportunisticamente
evidências:
- [AUT:trac/util/datefmt.py] 1 autor(es) nos últimos 5 anos; rjollos fez 100% dos commits
- [CC:trac/util/datefmt.py::LocalTimezone._tzinfo] LocalTimezone._tzinfo (linhas 1009-1061, 53 linhas) tem complexidade ciclomática 20
- [CC:trac/util/datefmt.py::_format_datetime] _format_datetime (linhas 271-303, 33 linhas) tem complexidade ciclomática 16
- [CC:trac/util/datefmt.py::_i18n_parse_date_0] _i18n_parse_date_0 (linhas 756-807, 52 linhas) tem complexidade ciclomática 23
- [CC:trac/util/datefmt.py::_i18n_parse_date_pattern] _i18n_parse_date_pattern (linhas 653-724, 72 linhas) tem complexidade ciclomática 21
- [CC:trac/util/datefmt.py::_parse_relative_time] _parse_relative_time (linhas 844-897, 54 linhas) tem complexidade ciclomática 22
- [CHURN:trac/util/datefmt.py] 9 commits nos últimos 3 anos (142 no total); mais alterado que 86% dos módulos
- [DEP:trac/util/datefmt.py] importado por 44 módulo(s) do sistema: sample-plugins/Timestamp.py, trac/admin/web_ui.py, trac/attachment.py, trac/db/pool.py, trac/env.py
- [IDADE:trac/util/datefmt.py] última alteração há 261 dias
- [SATD:trac/util/datefmt.py:168] comentário WORK AROUND na linha 168: "Work around negative fractional times bug in Python 2.4"
- [TAM:trac/util/datefmt.py] 1001 linhas de código (sem comentários e linhas em branco)
- [TESTE:trac/util/datefmt.py] 39 arquivo(s) de teste importam este módulo: trac/admin/tests/console.py, trac/admin/tests/functional.py, trac/notification/tests/mail.py, trac/notification/tests/model.py
contexto de SATD:trac/util/datefmt.py:168 (escrito há 4583 dias por rblank):
165|             # Handle microsecond timestamps for 0.11 compatibility
166|             t *= 0.000001
167|         if t < 0 and isinstance(t, float):
168|             # Work around negative fractional times bug in Python 2.4
169|             # http://bugs.python.org/issue1646728
170|             frac, integer = math.modf(t)
171|             dt = datetime.fromtimestamp(integer - 1, tz) + \
definição de http_date:
535| def http_date(t=None):
536|     """Format `datetime` object `t` as a rfc822 timestamp"""
537|     t = to_datetime(t, utc)
538|     weekdays = ('Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun')
539|     months = ('Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep',
540|               'Oct', 'Nov', 'Dec')
541|     return '%s, %02d %s %04d %02d:%02d:%02d GMT' % (
542|         weekdays[t.weekday()], t.day, months[t.month - 1], t.year,
543|         t.hour, t.minute, t.second)
onde localtz é definido:
1123| _epoc = datetime(1970, 1, 1, tzinfo=utc)
1124| _zero = timedelta(0)
1125| _min_ts = -(1 << 31)
1126| _max_ts = (1 << 31) - 1
1127| 
1128| LocalTimezone._initialize()
1129| localtz = LocalTimezone()
1130| 
1131| STDOFFSET = LocalTimezone._std_offset
1132| DSTOFFSET = LocalTimezone._dst_offset
1133| DSTDIFF = LocalTimezone._dst_diff
1134| 
1135| 

## trac/test.py
papel na rota: dependente (importa Request, _RequestArgs de trac/web/api.py)
tarifa: 54.8/100 (alta); indicadores 0-1: exposicao=0.79, complexidade=0.71, testes=0.0, conhecimento=0.62, satd=0.33, acoplamento=0.82, impacto=0.42; quadrante: Reduzir oportunisticamente
evidências:
- [AUT:trac/test.py] 2 autor(es) nos últimos 5 anos; rjollos fez 89% dos commits
- [CC:trac/test.py::EnvironmentStub.__init__] EnvironmentStub.__init__ (linhas 318-390, 73 linhas) tem complexidade ciclomática 14
- [CC:trac/test.py::MockRequest] MockRequest (linhas 149-246, 98 linhas) tem complexidade ciclomática 13
- [CHURN:trac/test.py] 8 commits nos últimos 3 anos (266 no total); mais alterado que 79% dos módulos
- [DEP:trac/test.py] importado por 1 módulo(s) do sistema: trac/wiki/test.py
- [IDADE:trac/test.py] última alteração há 0 dias
- [SATD:trac/test.py:605] comentário FIXME na linha 605: "FIXME: this is a bit inelegant"
- [TESTE:trac/test.py] 81 arquivo(s) de teste importam este módulo: trac/admin/tests/console.py, trac/admin/tests/web_ui.py, trac/db/tests/api.py, trac/db/tests/mysql_test.py
contexto de SATD:trac/test.py:605 (escrito há 2922 dias por rjollos):
602| 
603| 
604| if __name__ == '__main__':
605|     # FIXME: this is a bit inelegant
606|     if '--skip-functional-tests' in sys.argv:
607|         sys.argv.remove('--skip-functional-tests')
608|         INCLUDE_FUNCTIONAL_TESTS = False

## trac/config.py
papel na rota: dependente (importa wait_for_file_mtime_change de trac/util/compat.py)
tarifa: 56.9/100 (alta); indicadores 0-1: exposicao=0.96, complexidade=0.7, testes=0.0, conhecimento=0.71, satd=0.0, acoplamento=0.82, impacto=0.35; quadrante: Reduzir oportunisticamente
evidências:
- [AUT:trac/config.py] 2 autor(es) nos últimos 5 anos; rjollos fez 94% dos commits
- [CC:trac/config.py::Configuration.parse_if_needed] Configuration.parse_if_needed (linhas 348-374, 27 linhas) tem complexidade ciclomática 10
- [CC:trac/config.py::Configuration.save] Configuration.save (linhas 303-346, 44 linhas) tem complexidade ciclomática 13
- [CC:trac/config.py::Section.iterate] Section.iterate (linhas 455-475, 21 linhas) tem complexidade ciclomática 10
- [CHURN:trac/config.py] 11 commits nos últimos 3 anos (170 no total); mais alterado que 96% dos módulos
- [DEP:trac/config.py] importado por 45 módulo(s) do sistema: sample-plugins/milestone_to_version.py, sample-plugins/permissions/public_wiki_policy.py, trac/about.py, trac/admin/console.py, trac/attachment.py
- [IDADE:trac/config.py] última alteração há 261 dias
- [TESTE:trac/config.py] 13 arquivo(s) de teste importam este módulo: trac/db/tests/api.py, trac/db/tests/sqlite_test.py, trac/tests/config.py, trac/tests/env.py

## trac/web/modpython_frontend.py
papel na rota: dependente (importa dispatch_request de trac/web/main.py)
tarifa: 69.5/100 (muito alta); indicadores 0-1: exposicao=0.79, complexidade=0.56, testes=1.0, conhecimento=0.69, satd=0.0, acoplamento=0.82, impacto=0.56; quadrante: Forte candidato à ação
evidências:
- [AUT:trac/web/modpython_frontend.py] 2 autor(es) nos últimos 5 anos; rjollos fez 93% dos commits
- [CHURN:trac/web/modpython_frontend.py] 8 commits nos últimos 3 anos (77 no total); mais alterado que 79% dos módulos
- [COCH:trac/web/main.py<->trac/web/modpython_frontend.py] trac/web/main.py e trac/web/modpython_frontend.py mudaram juntos em 16 commits
- [DEP:trac/web/modpython_frontend.py] importado por 0 módulo(s) do sistema
- [IDADE:trac/web/modpython_frontend.py] última alteração há 261 dias
- [TESTE:trac/web/modpython_frontend.py] nenhum arquivo de teste importa este módulo diretamente

## trac/web/fcgi_frontend.py
papel na rota: dependente (importa dispatch_request de trac/web/main.py)
tarifa: 62.1/100 (alta); indicadores 0-1: exposicao=0.79, complexidade=0.19, testes=1.0, conhecimento=0.69, satd=0.0, acoplamento=0.82, impacto=0.47; quadrante: Forte candidato à ação
evidências:
- [AUT:trac/web/fcgi_frontend.py] 2 autor(es) nos últimos 5 anos; rjollos fez 93% dos commits
- [CHURN:trac/web/fcgi_frontend.py] 8 commits nos últimos 3 anos (36 no total); mais alterado que 79% dos módulos
- [COCH:trac/web/cgi_frontend.py<->trac/web/fcgi_frontend.py] trac/web/cgi_frontend.py e trac/web/fcgi_frontend.py mudaram juntos em 8 commits
- [DEP:trac/web/fcgi_frontend.py] importado por 1 módulo(s) do sistema: trac/web/standalone.py
- [IDADE:trac/web/fcgi_frontend.py] última alteração há 261 dias
- [TESTE:trac/web/fcgi_frontend.py] nenhum arquivo de teste importa este módulo diretamente

## trac/web/cgi_frontend.py
papel na rota: dependente (importa dispatch_request de trac/web/main.py)
tarifa: 64.4/100 (alta); indicadores 0-1: exposicao=0.54, complexidade=0.39, testes=1.0, conhecimento=0.9, satd=0.0, acoplamento=0.96, impacto=0.57; quadrante: Analisar contexto
evidências:
- [AUT:trac/web/cgi_frontend.py] 1 autor(es) nos últimos 5 anos; rjollos fez 100% dos commits
- [CHURN:trac/web/cgi_frontend.py] 6 commits nos últimos 3 anos (34 no total); mais alterado que 54% dos módulos
- [COCH:trac/web/cgi_frontend.py<->trac/web/main.py] trac/web/cgi_frontend.py e trac/web/main.py mudaram juntos em 7 commits
- [COCH:trac/web/cgi_frontend.py<->trac/web/modpython_frontend.py] trac/web/cgi_frontend.py e trac/web/modpython_frontend.py mudaram juntos em 9 commits
- [DEP:trac/web/cgi_frontend.py] importado por 0 módulo(s) do sistema
- [IDADE:trac/web/cgi_frontend.py] última alteração há 261 dias
- [TESTE:trac/web/cgi_frontend.py] nenhum arquivo de teste importa este módulo diretamente

<codigo_dos_pontos_de_mudanca>
### trac/web/api.py :: _FieldStorage.read_multi (complexidade 2)
270|     def read_multi(self, *args, **kwargs):
271|         try:
272|             cgi.FieldStorage.read_multi(self, *args, **kwargs)
273|         except ValueError:
274|             # Most likely "Invalid boundary in multipart form",
275|             # possibly an upload of a .mht file? See #9880.
276|             self.read_single()

### trac/web/api.py :: _FieldStorage.make_file (complexidade 1)
266|     def make_file(self):
267|         # We always use binary mode even if filename parameter is missing
268|         return tempfile.TemporaryFile('wb+')

### trac/web/api.py :: Request._parse_arg_list (complexidade 13)
922|     def _parse_arg_list(self):
923|         """Parse the supplied request parameters into a list of
924|         `(name, value)` tuples.
925|         """
926|         fp = self.environ['wsgi.input']
927| 
928|         # Avoid letting cgi.FieldStorage consume the input stream when the
929|         # request does not contain form data
930|         ctype = self.get_header('Content-Type')
931|         if ctype:
932|             ctype, options = cgi.parse_header(ctype)
933|         if ctype not in ('application/x-www-form-urlencoded',
934|                          'multipart/form-data'):
935|             fp = io.BytesIO()
936| 
937|         # Python 2.6 introduced a backwards incompatible change for
938|         # FieldStorage where QUERY_STRING is no longer ignored for POST
939|         # requests. We'll keep the pre 2.6 behaviour for now...
940|         if self.method == 'POST':
941|             qs_on_post = self.environ.pop('QUERY_STRING', '')
942|         try:
943|             fs = _FieldStorage(fp, environ=self.environ,
944|                                keep_blank_values=True, errors='strict')
945|         except UnicodeDecodeError as e:
946|             raise HTTPBadRequest(_("Invalid encoding in form data: %(msg)s",
947|                                    msg=exception_to_unicode(e)))
948|         except IOError as e:
949|             if is_client_disconnect_exception(e):
950|                 raise HTTPBadRequest(
951|                     _("Exception caught while reading request: %(msg)s",
952|                       msg=exception_to_unicode(e)))
953|             raise
954|         if self.method == 'POST':
955|             self.environ['QUERY_STRING'] = qs_on_post
956| 
957|         def raise_if_null_bytes(value):
958|             if value and '\x00' in value:
959|                 raise HTTPBadRequest(_("Invalid request arguments."))
960| 
961|         args = []
962|         for value in fs.list or ():
963|             name = value.name
964|             raise_if_null_bytes(name)
965|             if value.filename:
966|                 raise_if_null_bytes(value.filename)
967|             else:
968|                 value = value.value
969|                 raise_if_null_bytes(value)
970|             args.append((name, value))
971|         return args

### trac/web/api.py :: Request.redirect (complexidade 10)
742|     def redirect(self, url, permanent=False):
743|         """Send a redirect to the client, forwarding to the specified URL.
744| 
745|         The `url` may be relative or absolute, relative URLs will be translated
746|         appropriately.
747|         """
748|         for listener in self.redirect_listeners:
749|             listener(self, url, permanent)
750| 
751|         if permanent:
752|             status = 301 # 'Moved Permanently'
753|         elif self.method == 'POST':
754|             status = 303 # 'See Other' -- safe to use in response to a POST
755|         else:
756|             status = 302 # 'Found' -- normal temporary redirect
757| 
758|         self.send_response(status)
759|         if not url.startswith(('http://', 'https://')):
760|             # Make sure the URL is absolute
761|             scheme, host = urllib.parse.urlparse(self.base_url)[:2]
762|             url = urllib.parse.urlunparse((scheme, host, url, None, None,
763|                                            None))
764| 
765|         # Workaround #10382, IE6-IE9 bug when post and redirect with hash
766|         if status == 303 and '#' in url:
767|             user_agent = self.environ.get('HTTP_USER_AGENT', '')
768|             match_trident = self._trident_re.search(user_agent)
769|             if ' MSIE ' in user_agent and \
770|                     (not match_trident or int(match_trident.group(1)) < 6):
771|                 url = url.replace('#', '#__msie303:')
772| 
773|         self.send_header('Location', url)
774|         self.send_header('Content-Type', 'text/plain')
775|         self.send_header('Content-Length', 0)
776|         self.send_header('Pragma', 'no-cache')
777|         self.send_header('Cache-Control', 'no-cache')
778|         self.send_header('Expires', 'Fri, 01 Jan 1999 00:00:00 GMT')
779|         self.end_headers()
780|         raise RequestDone

### trac/web/api.py :: Request.write (complexidade 10)
855|     def write(self, data):
856|         """Write the given data to the response body.
857| 
858|         *data* **must** be a `bytes` string or an iterable instance
859|         which iterates `bytes` strings, encoded with the charset which
860|         has been specified in the ``'Content-Type'`` header or UTF-8
861|         otherwise.
862| 
863|         Note that when the ``'Content-Length'`` header is specified,
864|         its value either corresponds to the length of *data*, or, if
865|         there are multiple calls to `write`, to the cumulative length
866|         of the *data* arguments.
867|         """
868|         if not self._write:
869|             self.end_headers()
870|         try:
871|             chunk_size = self.CHUNK_SIZE
872|             bufsize = 0
873|             buf = []
874|             buf_append = buf.append
875|             if isinstance(data, bytes):
876|                 data = [data]
877|             for chunk in data:
878|                 if isinstance(chunk, str):
879|                     raise ValueError("Can't send str content")
880|                 if not chunk:
881|                     continue
882|                 bufsize += len(chunk)
883|                 buf_append(chunk)
884|                 if bufsize >= chunk_size:
885|                     self._write(b''.join(buf))
886|                     bufsize = 0
887|                     buf[:] = ()
888|             if bufsize > 0:
889|                 self._write(b''.join(buf))
890|         except IOError as e:
891|             if is_client_disconnect_exception(e):
892|                 raise RequestDone
893|             raise

### trac/web/api.py :: _RequestArgs._getfile (complexidade 6)
427|     def _getfile(self, upload):
428|         filename = fileobj = size = None
429|         if hasattr(upload, 'filename'):
430|             filename = normalize_filename(upload.filename)
431|         if hasattr(upload, 'file'):
432|             fileobj = upload.file
433|             if hasattr(fileobj, 'fileno'):
434|                 try:
435|                     size = os.fstat(fileobj.fileno())[6]
436|                 except io.UnsupportedOperation:
437|                     size = None
438|             if size is None:
439|                 fileobj.seek(0, 2)  # seek to end of file
440|                 size = fileobj.tell()
441|                 fileobj.seek(0)
442| 
443|         return filename, fileobj, size

### trac/web/api.py :: _RequestArgs.getbool (complexidade 4)
326|     def getbool(self, name, default=None):
327|         """Return the value as a boolean. Raise an `HTTPBadRequest`
328|         exception if an exception occurs while converting the value to
329|         a boolean.
330| 
331|         :param name: the name of the request parameter
332|         :keyword default: the value to return if the parameter is not
333|                           specified.
334| 
335|         :since: 1.2
336|         """
337|         if name not in self:
338|             return default
339|         value = self[name]
340|         if isinstance(value, list):
341|             raise HTTPBadRequest(tag_("Invalid value for request argument "
342|                                       "%(name)s.", name=tag.em(name)))
343|         value = as_bool(value, None)
344|         if value is None:
345|             raise HTTPBadRequest(tag_("Invalid value for request argument "
346|                                       "%(name)s.", name=tag.em(name)))
347|         return value

### trac/web/api.py :: _RequestArgs.getint (complexidade 3)
349|     def getint(self, name, default=None, min=None, max=None):
350|         """Return the value as an integer. Raise an `HTTPBadRequest`
351|         exception if an exception occurs while converting the value
352|         to an integer.
353| 
354|         :param name: the name of the request parameter
355|         :keyword default: the value to return if the parameter is not
356|                           specified
357|         :keyword min: lower bound to which the value is limited
358|         :keyword max: upper bound to which the value is limited
359| 
360|         :since: 1.2
361|         """
362|         if name not in self:
363|             return default
364|         value = as_int(self[name], None, min, max)
365|         if value is None:
366|             raise HTTPBadRequest(tag_("Invalid value for request argument "
367|                                       "%(name)s.", name=tag.em(name)))
368|         return value

### trac/util/compat.py :: wait_for_file_mtime_change (complexidade 4)
52| def wait_for_file_mtime_change(filename):
53|     """This function is typically called before a file save operation,
54|     waiting if necessary for the file modification time to change. The
55|     purpose is to avoid successive file updates going undetected by the
56|     caching mechanism that depends on a change in the file modification
57|     time to know when the file should be reparsed."""
58| 
59|     from trac.util import touch_file
60|     try:
61|         mtime = os.stat(filename).st_mtime
62|         touch_file(filename)
63|         while mtime == os.stat(filename).st_mtime:
64|             time.sleep(1e-3)
65|             touch_file(filename)
66|     except OSError as e:
67|         if e.errno == errno.ENOENT:
68|             pass
69|         else:
70|             raise

### trac/web/main.py :: RequestDispatcher.dispatch (complexidade 29)
193|     def dispatch(self, req):
194|         """Find a registered handler that matches the request and let
195|         it process it.
196| 
197|         In addition, this method initializes the data dictionary
198|         passed to the the template and adds the web site chrome.
199|         """
200|         self.log.debug('Dispatching %r', req)
201|         chrome = Chrome(self.env)
202| 
203|         try:
204|             # Select the component that should handle the request
205|             chosen_handler = None
206|             for handler in self._request_handlers.values():
207|                 if handler.match_request(req):
208|                     chosen_handler = handler
209|                     break
210|             if not chosen_handler and req.path_info in ('', '/'):
211|                 chosen_handler = self._get_valid_default_handler(req)
212|             # pre-process any incoming request, whether a handler
213|             # was found or not
214|             self.log.debug("Chosen handler is %s", chosen_handler)
215|             chosen_handler = self._pre_process_request(req, chosen_handler)
216|             if not chosen_handler:
217|                 if req.path_info.endswith('/'):
218|                     # Strip trailing / and redirect
219|                     target = unicode_quote(req.path_info.rstrip('/'))
220|                     if req.query_string:
221|                         target += '?' + req.query_string
222|                     req.redirect(req.href + target, permanent=True)
223|                 raise HTTPNotFound('No handler matched request to %s',
224|                                    req.path_info)
225| 
226|             req.callbacks['chrome'] = partial(chrome.prepare_request,
227|                                               handler=chosen_handler)
228| 
229|             # Protect against CSRF attacks: we validate the form token
230|             # for all POST requests with a content-type corresponding
231|             # to form submissions
232|             if req.method == 'POST':
233|                 ctype = req.get_header('Content-Type')
234|                 if ctype:
235|                     ctype, options = cgi.parse_header(ctype)
236|                 if ctype in ('application/x-www-form-urlencoded',
237|                              'multipart/form-data') and \
238|                         req.args.get('__FORM_TOKEN') != req.form_token:
239|                     if self.env.secure_cookies and req.scheme == 'http':
240|                         msg = _('Secure cookies are enabled, you must '
241|                                 'use https to submit forms.')
242|                     else:
243|                         msg = _('Do you have cookies enabled?')
244|                     raise HTTPBadRequest(_('Missing or invalid form token.'
245|                                            ' %(msg)s', msg=msg))
246| 
247|             # Process the request and render the template
248|             resp = chosen_handler.process_request(req)
249|             if resp:
250|                 template, data, metadata = \
251|                     self._post_process_request(req, *resp)
252|                 if 'hdfdump' in req.args:
253|                     req.perm.require('TRAC_ADMIN')
254|                     # debugging helper - no need to render first
255|                     with io.TextIOWrapper(io.BytesIO(), encoding='utf-8',
256|                                           newline='\n',
257|                                           write_through=True) as out:
258|                         pprint({'template': template,
259|                                 'metadata': metadata,
260|                                 'data': data}, out)
261|                         out = out.buffer.getvalue()
262|                     req.send(out, 'text/plain')
263|                 self.log.debug("Rendering response with template %s", template)
264|                 metadata.setdefault('iterable', chrome.use_chunked_encoding)
265|                 content_type = metadata.get('content_type')
266|                 output = chrome.render_template(req, template, data, metadata)
267|                 req.send(output, content_type or 'text/html')
268|             else:
269|                 self.log.debug("Empty or no response from handler. "
270|                                "Entering post_process_request.")
271|                 self._post_process_request(req)
272|         except RequestDone:
273|             raise
274|         except Exception as e:
275|             # post-process the request in case of errors
276|             err = sys.exc_info()
277|             try:
278|                 self._post_process_request(req)
279|             except RequestDone:
280|                 raise
281|             except TracError as e2:
282|                 self.log.warning("Exception caught while post-processing"
283|                                  " request: %s", exception_to_unicode(e2))
284|             except Exception as e2:
285|                 if not (type(e) is type(e2) and e.args == e2.args):
286|                     self.log.error("Exception caught while post-processing"
287|                                    " request: %s",
288|                                    exception_to_unicode(e2, traceback=True))
289|             if isinstance(e, PermissionError):
290|                 raise HTTPForbidden(e) from e
291|             if isinstance(e, ResourceNotFound):
292|                 raise HTTPNotFound(e) from e
293|             if isinstance(e, NotImplementedError):
294|                 tb = traceback.extract_tb(err[2])[-1]
295|                 self.log.warning("%s caught from %s:%d in %s: %s",
296|                                  e.__class__.__name__, tb[0], tb[1], tb[2],
297|                                  to_unicode(e) or "(no message)")
298|                 raise HTTPInternalServerError(TracNotImplementedError(e)) \
299|                       from e
300|             if isinstance(e, TracError):
301|                 raise HTTPInternalServerError(e) from e
302|             raise e

### trac/web/main.py :: RequestDispatcher._post_process_request (complexidade 6)
460|     def _post_process_request(self, req, *args):
461|         metadata = {}
462|         resp = args
463|         if len(args) == 3:
464|             metadata = args[2]
465|         elif len(args) == 2:
466|             resp += (metadata,)
467|         elif len(args) == 0:
468|             resp = (None,) * 3
469|         for f in reversed(self.filters):
470|             resp = f.post_process_request(req, *resp)
471|             if len(resp) == 2:
472|                 resp += (metadata,)
473|         return resp

### trac/web/main.py :: RequestDispatcher._get_valid_default_handler (complexidade 5)
336|     def _get_valid_default_handler(self, req):
337|         # Use default_handler from the Session if it is a valid value.
338|         name = req.session.get('default_handler')
339|         handler = self._request_handlers.get(name)
340|         if handler and not is_valid_default_handler(handler):
341|             handler = None
342| 
343|         if not handler:
344|             # Use default_handler from project configuration.
345|             handler = self.default_handler
346|             if not is_valid_default_handler(handler):
347|                 raise ConfigurationError(
348|                     tag_("%(handler)s is not a valid default handler. Please "
349|                          "update %(option)s through the %(page)s page or by "
350|                          "directly editing trac.ini.",
351|                          handler=tag.code(handler.__class__.__name__),
352|                          option=tag.code("[trac] default_handler"),
353|                          page=tag.a(_("Basic Settings"),
354|                                     href=req.href.admin('general/basics'))))
355|         return handler

### trac/web/main.py :: dispatch_request (complexidade 35) (cortado: a função vai até a linha 639)
478| def dispatch_request(environ, start_response):
479|     """Main entry point for the Trac web interface.
480| 
481|     :param environ: the WSGI environment dict
482|     :param start_response: the WSGI callback for starting the response
483|     """
484| 
485|     # SCRIPT_URL is an Apache var containing the URL before URL rewriting
486|     # has been applied, so we can use it to reconstruct logical SCRIPT_NAME
487|     script_url = environ.get('SCRIPT_URL')
488|     if script_url is not None:
489|         path_info = environ.get('PATH_INFO')
490|         if not path_info:
491|             environ['SCRIPT_NAME'] = script_url
492|         else:
493|             # mod_wsgi squashes slashes in PATH_INFO (!)
494|             script_url = _slashes_re.sub('/', script_url)
495|             path_info = _slashes_re.sub('/', path_info)
496|             if script_url.endswith(path_info):
497|                 environ['SCRIPT_NAME'] = script_url[:-len(path_info)]
498| 
499|     # If the expected configuration keys aren't found in the WSGI environment,
500|     # try looking them up in the process environment variables
501|     environ.setdefault('trac.env_path', os.getenv('TRAC_ENV'))
502|     environ.setdefault('trac.env_parent_dir',
503|                        os.getenv('TRAC_ENV_PARENT_DIR'))
504|     environ.setdefault('trac.env_index_template',
505|                        os.getenv('TRAC_ENV_INDEX_TEMPLATE'))
506|     environ.setdefault('trac.template_vars',
507|                        os.getenv('TRAC_TEMPLATE_VARS'))
508|     environ.setdefault('trac.locale', '')
509|     environ.setdefault('trac.base_url',
510|                        os.getenv('TRAC_BASE_URL'))
511| 
512|     locale.setlocale(locale.LC_ALL, environ['trac.locale'])
513| 
514|     # Determine the environment
515|     env_path = environ.get('trac.env_path')
516|     if not env_path:
517|         env_parent_dir = environ.get('trac.env_parent_dir')
518|         env_paths = environ.get('trac.env_paths')
519|         if env_parent_dir or env_paths:
520|             # The first component of the path is the base name of the
521|             # environment
522|             path_info = environ.get('PATH_INFO', '').lstrip('/').split('/')
523|             env_name = path_info.pop(0)
524| 
525|             if not env_name:
526|                 # No specific environment requested, so render an environment
527|                 # index page
528|                 send_project_index(environ, start_response, env_parent_dir,
529|                                    env_paths)
530|                 return []
531| 
532|             errmsg = None
533| 
534|             # To make the matching patterns of request handlers work, we append
535|             # the environment name to the `SCRIPT_NAME` variable, and keep only
536|             # the remaining path in the `PATH_INFO` variable.
537|             script_name = environ.get('SCRIPT_NAME', '')
538|             try:
539|                 if isinstance(script_name, str):
540|                     script_name = script_name.encode('iso-8859-1')  # PEP 3333
541|                 script_name = str(script_name, 'utf-8')
542|             except UnicodeDecodeError:
543|                 errmsg = 'Invalid URL encoding (was %r)' % script_name
544|             else:
545|                 # (as Href expects unicode parameters)
546|                 environ['SCRIPT_NAME'] = Href(script_name)(env_name)
547|                 environ['PATH_INFO'] = '/' + '/'.join(path_info)
548| 
549|                 if env_parent_dir:
550|                     env_path = os.path.join(env_parent_dir, env_name)
551|                 else:
552|                     env_path = get_environments(environ).get(env_name)
553| 
554|                 if not env_path or not os.path.isdir(env_path):
555|                     errmsg = 'Environment not found'
556| 
557|             if errmsg:
558|                 errmsg = errmsg.encode('utf-8')
559|                 start_response('404 Not Found',
560|                                [('Content-Type', 'text/plain'),
561|                                 ('Content-Length', str(len(errmsg)))])
562|                 return [errmsg]
563| 
564|     if not env_path:
565|         raise EnvironmentError('The environment options "TRAC_ENV" or '
566|                                '"TRAC_ENV_PARENT_DIR" or the mod_python '
567|                                'options "TracEnv" or "TracEnvParentDir" are '
568|                                'missing. Trac requires one of these options '
569|                                'to locate the Trac environment(s).')
570|     run_once = environ['wsgi.run_once']
571| 
572|     env = env_error = None
573|     try:
574|         env = open_environment(env_path, use_cache=not run_once)
575|     except Exception as e:
576|         env_error = e
577|     else:
578|         if env.base_url_for_redirect:
579|             environ['trac.base_url'] = env.base_url
580| 
581|         # Web front-end type and version information
582|         if not hasattr(env, 'webfrontend'):
583|             mod_wsgi_version = environ.get('mod_wsgi.version')
584|             if mod_wsgi_version:
585|                 mod_wsgi_version = (
586|                         "%s (WSGIProcessGroup %s WSGIApplicationGroup %s)" %
587|                         ('.'.join(str(x) for x in mod_wsgi_version),
588|                          environ.get('mod_wsgi.process_group'),
589|                          environ.get('mod_wsgi.application_group') or
590|                          '%{GLOBAL}'))
591|                 environ.update({
592|                     'trac.web.frontend': 'mod_wsgi',
593|                     'trac.web.version': mod_wsgi_version})
594|             env.webfrontend = environ.get('trac.web.frontend')
595|             if env.webfrontend:
596|                 env.webfrontend_version = environ['trac.web.version']
597| 

### trac/web/main.py :: send_internal_error (complexidade 25)
690| def send_internal_error(env, req, exc_info):
691|     if env:
692|         env.log.error("[%s] Internal Server Error: %r, referrer %r%s",
693|                       req.remote_addr, req, req.environ.get('HTTP_REFERER'),
694|                       exception_to_unicode(exc_info[1], traceback=True))
695|     message = exception_to_unicode(exc_info[1])
696|     traceback = get_last_traceback()
697| 
698|     frames, plugins, faulty_plugins, interface_custom = [], [], [], []
699|     th = 'http://trac-hacks.org'
700|     try:
701|         has_admin = 'TRAC_ADMIN' in req.perm
702|     except Exception:
703|         has_admin = False
704| 
705|     tracker = default_tracker
706|     tracker_args = {}
707|     if has_admin and not isinstance(exc_info[1], MemoryError):
708|         # Collect frame and plugin information
709|         frames = get_frame_info(exc_info[2])
710|         if env:
711|             plugins = [p for p in get_plugin_info(env)
712|                        if any(c['enabled']
713|                               for m in p['modules'].values()
714|                               for c in m['components'].values())]
715|             match_plugins_to_frames(plugins, frames)
716| 
717|             # Identify the tracker where the bug should be reported
718|             faulty_plugins = [p for p in plugins if 'frame_idx' in p]
719|             faulty_plugins.sort(key=lambda p: p['frame_idx'])
720|             if faulty_plugins:
721|                 info = faulty_plugins[0]['info']
722|                 home_page = info.get('home_page', '')
723|                 if 'trac' in info:
724|                     tracker = info['trac']
725|                 elif urlparse(home_page).netloc == urlparse(th).netloc:
726|                     tracker = th
727|                     plugin_name = info.get('home_page', '').rstrip('/') \
728|                                                            .split('/')[-1]
729|                     tracker_args = {'component': plugin_name}
730|             interface_custom = Chrome(env).get_interface_customization_files()
731| 
732|     def get_description(_):
733|         if env and has_admin:
734|             sys_info = "".join("|| '''`%s`''' || `%s` ||\n"
735|                                % (k, (v.replace('\n', '` [[br]] `') if v
736|                                       else _('N/A')))
737|                                for k, v in env.system_info)
738|             sys_info += "|| '''`jQuery`''' || `#JQUERY#` ||\n" \
739|                         "|| '''`jQuery UI`''' || `#JQUERYUI#` ||\n" \
740|                         "|| '''`jQuery Timepicker`''' || `#JQUERYTP#` ||\n"
741|             enabled_plugins = "".join("|| '''`%s`''' || `%s` ||\n"
742|                                       % (p['name'], p['version'] or _('N/A'))
743|                                       for p in plugins)
744|             files = Chrome(env).get_interface_customization_files()
745|             interface_files = "".join("|| **%s** || %s ||\n"
746|                                       % (k, ", ".join("`%s`" % f for f in v))
747|                                       for k, v in sorted(files.items()))
748|         else:
749|             sys_info = _("''System information not available''\n")
750|             enabled_plugins = _("''Plugin information not available''\n")
751|             interface_files = _("''Interface customization information not "
752|                                  "available''\n")
753|         return _("""\
754| ==== How to Reproduce
755| 
756| While doing a %(method)s operation on `%(path_info)s`, \
757| Trac issued an internal error.
758| 
759| ''(please provide additional details here)''
760| 
761| Request parameters:
762| {{{
763| %(req_args)s
764| }}}
765| 
766| User agent: `#USER_AGENT#`
767| 
768| ==== System Information
769| %(sys_info)s
770| ==== Enabled Plugins
771| %(enabled_plugins)s
772| ==== Interface Customization
773| %(interface_customization)s
774| ==== Python Traceback
775| {{{
776| %(traceback)s}}}""",
777|             method=req.method, path_info=req.path_info,
778|             req_args=pformat(req.args), sys_info=sys_info,
779|             enabled_plugins=enabled_plugins,
780|             interface_customization=interface_files,
781|             traceback=to_unicode(traceback))
782| 
783|     # Generate the description once in English, once in the current locale
784|     description_en = get_description(lambda s, **kw: safefmt(s, kw))
785|     try:
786|         description = get_description(_)
787|     except Exception:
788|         description = description_en
789| 
790|     data = {'title': 'Internal Error',
791|             'type': 'internal', 'message': message,
792|             'traceback': traceback, 'frames': frames,
793|             'shorten_line': shorten_line, 'repr': safe_repr,
794|             'plugins': plugins, 'faulty_plugins': faulty_plugins,
795|             'interface': interface_custom,
796|             'tracker': tracker, 'tracker_args': tracker_args,
797|             'description': description, 'description_en': description_en}
798| 
799|     if env:
800|         Chrome(env).add_jquery_ui(req)
801|     _send_error(req, sys.exc_info(), status=500, env=env, data=data)

### trac/web/_fcgi.py :: Request.run (complexidade 6)
569|     def run(self):
570|         """Runs the handler, flushes the streams, and ends the request."""
571|         try:
572|             protocolStatus, appStatus = self.server.handler(self)
573|         except:
574|             traceback.print_exc(file=self.stderr)
575|             self.stderr.flush()
576|             if not self.stdout.dataWritten:
577|                 self.server.error(self)
578| 
579|             protocolStatus, appStatus = FCGI_REQUEST_COMPLETE, 0
580| 
581|         if __debug__: _debug(1, 'protocolStatus = %d, appStatus = %d' %
582|                              (protocolStatus, appStatus))
583| 
584|         try:
585|             self._flush()
586|             self._end(appStatus, protocolStatus)
587|         except socket.error as e:
588|             if e.errno != errno.EPIPE:
589|                 raise

### trac/web/_fcgi.py :: Request.__init__ (complexidade 1)
558|     def __init__(self, conn, inputStreamClass):
559|         self._conn = conn
560| 
561|         self.server = conn.server
562|         self.params = {}
563|         self.stdin = inputStreamClass(conn)
564|         self.stdout = OutputStream(conn, self, FCGI_STDOUT)
565|         self.stderr = _utf8_writer(OutputStream(conn, self, FCGI_STDERR,
566|                                                 buffered=True))
567|         self.data = inputStreamClass(conn)

### trac/web/_fcgi.py :: Request._end (complexidade 1)
591|     def _end(self, appStatus=0, protocolStatus=FCGI_REQUEST_COMPLETE):
592|         self._conn.end_request(self, appStatus, protocolStatus)

### trac/web/_fcgi.py :: CGIRequest.__init__ (complexidade 1)
600|     def __init__(self, server):
601|         # These are normally filled in by Connection.
602|         self.requestId = 1
603|         self.role = FCGI_RESPONDER
604|         self.flags = 0
605|         self.aborted = False
606| 
607|         self.server = server
608|         self.params = dict(os.environ)
609|         self.stdin = sys.stdin
610|         self.stdout = StdoutWrapper(sys.stdout) # Oh, the humanity!
611|         self.stderr = sys.stderr
612|         self.data = io.BytesIO()

### trac/web/_fcgi.py :: CGIRequest._end (complexidade 1)
614|     def _end(self, appStatus=0, protocolStatus=FCGI_REQUEST_COMPLETE):
615|         sys.exit(appStatus)

### trac/web/_fcgi.py :: CGIRequest._flush (complexidade 1)
617|     def _flush(self):
618|         # Not buffered, do nothing.
619|         pass

### trac/web/_fcgi.py :: WSGIServer.handler (complexidade 30)
1161|     def handler(self, req):
1162|         """Special handler for WSGI."""
1163|         if req.role != FCGI_RESPONDER:
1164|             return FCGI_UNKNOWN_ROLE, 0
1165| 
1166|         # Mostly taken from example CGI gateway.
1167|         environ = req.params
1168|         environ.update(self.environ)
1169| 
1170|         environ['wsgi.version'] = (1, 0)
1171|         environ['wsgi.input'] = req.stdin
1172|         if self._bindAddress is None:
1173|             stderr = req.stderr
1174|         else:
1175|             stderr = TeeOutputStream((sys.stderr, req.stderr))
1176|         environ['wsgi.errors'] = stderr
1177|         environ['wsgi.multithread'] = not isinstance(req, CGIRequest) and \
1178|                                       self.multithreaded
1179|         # Rationale for the following: If started by the web server
1180|         # (self._bindAddress is None) in either FastCGI or CGI mode, the
1181|         # possibility of being spawned multiple times simultaneously is quite
1182|         # real. And, if started as an external server, multiple copies may be
1183|         # spawned for load-balancing/redundancy. (Though I don't think
1184|         # mod_fastcgi supports this?)
1185|         environ['wsgi.multiprocess'] = True
1186|         environ['wsgi.run_once'] = isinstance(req, CGIRequest)
1187| 
1188|         if environ.get('HTTPS', '').lower() in ('yes', 'on', '1'):
1189|             environ['wsgi.url_scheme'] = 'https'
1190|         elif environ.get('HTTP_X_FORWARDED_PROTO', '').lower() == 'https':
1191|             environ['wsgi.url_scheme'] = 'https'
1192|         else:
1193|             environ['wsgi.url_scheme'] = 'http'
1194| 
1195|         self._sanitizeEnv(environ)
1196| 
1197|         headers_set = []
1198|         headers_sent = []
1199|         result = None
1200| 
1201|         def write(data):
1202|             assert type(data) is bytes, 'write() argument must be bytes'
1203|             assert headers_set, 'write() before start_response()'
1204| 
1205|             if not headers_sent:
1206|                 status, headers = headers_sent[:] = headers_set
1207|                 def generator():
1208|                     yield 'Status: %s\r\n' % status
1209|                     for header in headers:
1210|                         yield '%s: %s\r\n' % header
1211|                     yield '\r\n'
1212|                 req.stdout.write(_str_join(generator()).encode('iso-8859-1'))
1213| 
1214|             req.stdout.write(data)
1215|             req.stdout.flush()
1216| 
1217|         def start_response(status, response_headers, exc_info=None):
1218|             if exc_info:
1219|                 try:
1220|                     if headers_sent:
1221|                         raise exc_info[1]  # Re-raise if too late
1222|                 finally:
1223|                     exc_info = None # avoid dangling circular ref
1224|             else:
1225|                 assert not headers_set, 'Headers already set!'
1226| 
1227|             assert type(status) is str, 'Status must be a string'
1228|             assert len(status) >= 4, 'Status must be at least 4 characters'
1229|             assert int(status[:3]), 'Status must begin with 3-digit code'
1230|             assert status[3] == ' ', 'Status must have a space after code'
1231|             assert type(response_headers) is list, 'Headers must be a list'
1232|             if __debug__:
1233|                 for name,val in response_headers:
1234|                     assert type(name) is str, 'Header names must be strings'
1235|                     assert type(val) is str, 'Header values must be strings'
1236| 
1237|             headers_set[:] = [status, response_headers]
1238|             return write
1239| 
1240|         if not self.multithreaded:
1241|             self._app_lock.acquire()
1242|         try:
1243|             try:
1244|                 result = self.application(environ, start_response)
1245|                 try:
1246|                     for data in result:
1247|                         if data:
1248|                             write(data)
1249|                     if not headers_sent:
1250|                         write(b'') # in case body was empty
1251|                 finally:
1252|                     if hasattr(result, 'close'):
1253|                         result.close()
1254|             except socket.error as e:
1255|                 if e.errno != errno.EPIPE:
1256|                     raise  # Don't let EPIPE propagate beyond server
1257|         finally:
1258|             if not self.multithreaded:
1259|                 self._app_lock.release()
1260| 
1261|         return FCGI_REQUEST_COMPLETE, 0

### trac/web/_fcgi.py :: WSGIServer._sanitizeEnv (complexidade 5)
1263|     def _sanitizeEnv(self, environ):
1264|         """Ensure certain values are present, if required by WSGI."""
1265|         if 'SCRIPT_NAME' not in environ:
1266|             environ['SCRIPT_NAME'] = ''
1267|         if 'PATH_INFO' not in environ:
1268|             environ['PATH_INFO'] = ''
1269| 
1270|         # If any of these are missing, it probably signifies a broken
1271|         # server...
1272|         for name,default in [('REQUEST_METHOD', 'GET'),
1273|                              ('SERVER_NAME', 'localhost'),
1274|                              ('SERVER_PORT', '80'),
1275|                              ('SERVER_PROTOCOL', 'HTTP/1.0')]:
1276|             if name not in environ:
1277|                 environ['wsgi.errors'].write('%s: missing FastCGI param %s '
1278|                                              'required by WSGI!\n' %
1279|                                              (self.__class__.__name__, name))
1280|                 environ[name] = default

### trac/web/_fcgi.py :: WSGIServer.__init__ (complexidade 3)
1138|     def __init__(self, application, environ=None,
1139|                  multithreaded=True, **kw):
1140|         """
1141|         environ, if present, must be a dictionary-like object. Its
1142|         contents will be copied into application's environ. Useful
1143|         for passing application-specific variables.
1144| 
1145|         Set multithreaded to False if your application is not MT-safe.
1146|         """
1147|         if 'handler' in kw:
1148|             del kw['handler'] # Doesn't make sense to let this through
1149|         super().__init__(**kw)
1150| 
1151|         if environ is None:
1152|             environ = {}
1153| 
1154|         self.application = application
1155|         self.environ = environ
1156|         self.multithreaded = multithreaded
1157| 
1158|         # Used to force single-threadedness
1159|         self._app_lock = _thread.allocate_lock()

### trac/web/auth.py :: HTTPAuthentication.do_auth (complexidade 1)
294|     def do_auth(self, environ, start_response):
295|         pass

### trac/web/auth.py :: PasswordFileAuthentication.check_reload (complexidade 2)
305|     def check_reload(self):
306|         with self._lock:
307|             mtime = os.stat(self.filename).st_mtime
308|             if mtime != self.mtime:
309|                 self.mtime = mtime
310|                 self.load(self.filename)

### trac/web/auth.py :: PasswordFileAuthentication.__init__ (complexidade 1)
299|     def __init__(self, filename):
300|         self.filename = filename
301|         self.mtime = os.stat(filename).st_mtime
302|         self.load(self.filename)
303|         self._lock = threading.Lock()

### trac/web/auth.py :: BasicAuthentication.load (complexidade 7)
322|     def load(self, filename):
323|         # FIXME use a logger
324|         self.hash = {}
325|         with open(filename, encoding='utf-8') as fd:
326|             for line in fd:
327|                 line = line.split('#')[0].strip()
328|                 if not line:
329|                     continue
330|                 try:
331|                     u, h = line.split(':')[:2]
332|                 except ValueError:
333|                     print("Warning: invalid password line in %s: %s"
334|                           % (filename, line), file=sys.stderr)
335|                     continue
336|                 if h.startswith(('$apr1$', '{SHA}')) or self.verify:
337|                     self.hash[u] = h
338|                 else:
339|                     print('Warning: cannot parse password for user "%s" '
340|                           'without the "crypt" module. Install the passlib '
341|                           'package from PyPI' % u, file=sys.stderr)
342| 
343|         if self.hash == {}:
344|             print("Warning: found no users in file:", filename,
345|                   file=sys.stderr)

### trac/web/auth.py :: BasicAuthentication.test (complexidade 5)
347|     def test(self, user, password):
348|         self.check_reload()
349|         the_hash = self.hash.get(user)
350|         if the_hash is None:
351|             return False
352| 
353|         # SHA-1
354|         if the_hash.startswith('{SHA}'):
355|             hash_ = str(b64encode(sha1(password.encode('utf-8')).digest()),
356|                         'ascii')
357|             return hmac.compare_digest(hash_, the_hash[5:])
358| 
359|         # MD5
360|         if the_hash.startswith('$apr1$'):
361|             magic, salt = the_hash[1:].split('$')[:2]
362|             magic = '$' + magic + '$'
363|             return hmac.compare_digest(md5crypt(password, salt, magic),
364|                                        the_hash)
365| 
366|         # crypt compatible
367|         try:
368|             return self.verify(password, the_hash)
369|         except RuntimeError as e:
370|             print('Warning: cannot verify password for user "%s" (%s)' %
371|                   (user, exception_to_unicode(e)), file=sys.stderr)
372|             return False

### trac/web/auth.py :: BasicAuthentication.do_auth (complexidade 5)
374|     def do_auth(self, environ, start_response):
375|         header = environ.get('HTTP_AUTHORIZATION')
376|         if header and header.startswith('Basic'):
377|             auth = str(b64decode(header[6:]), 'utf-8').split(':', 1)
378|             if len(auth) == 2:
379|                 user, password = auth
380|                 if self.test(user, password):
381|                     return user
382| 
383|         headers = [('WWW-Authenticate', 'Basic realm="%s"' % self.realm),
384|                    ('Content-Length', '0')]
385|         write = start_response('401 Unauthorized', headers)
386|         write(b'')
</codigo_dos_pontos_de_mudanca>
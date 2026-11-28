#!/bin/sh
# Baixa o repositório do Trac (espelho oficial no GitHub, ~60 MB) para .cache/repos/trac.
# A análise roda sobre revisões fixas do histórico, então qualquer clone completo serve.
set -e
cd "$(dirname "$0")/.."
mkdir -p .cache/repos
if [ -d .cache/repos/trac/.git ]; then
  git -C .cache/repos/trac fetch --quiet origin
else
  git clone --quiet https://github.com/edgewall/trac.git .cache/repos/trac
fi
git -C .cache/repos/trac cat-file -e e6925096fca91362a388fd098cec1648d23b9845 && echo "Trac pronto em .cache/repos/trac"

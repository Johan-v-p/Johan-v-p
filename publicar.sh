#!/usr/bin/env bash
# Publica tu perfil de GitHub (el repo especial Johan-v-p/Johan-v-p) y ajusta tu cuenta.
# Uso, desde esta carpeta:  bash publicar.sh
# Pide confirmación antes de cada cambio en tu cuenta. Se puede correr varias veces.
set -euo pipefail
cd "$(dirname "$0")"

USUARIO="Johan-v-p"
REPO="$USUARIO/$USUARIO"
NOMBRE="Johan Vallecilla"
BIO="Backend + DevOps en formación · Python, FastAPI, PostgreSQL, Docker y Linux · construyendo Vigía y mi homelab"
UBICACION="Colombia"
CORREO="pradojohan805@gmail.com"

caja() { printf '\n\033[1;7m %s \033[0m\n' "$*"; }   # caja de narración, como en el manga
ok()   { printf '  \033[1m✓\033[0m %s\n' "$*"; }
aviso(){ printf '  \033[1m!\033[0m %s\n' "$*"; }
si()   { local r; read -r -p "  $1 [S/n] " r; [[ -z "$r" || "$r" =~ ^[sS] ]]; }

caja "0 · Revisando gh"
command -v gh >/dev/null || { aviso "Falta gh (GitHub CLI)."; exit 1; }
gh auth status -h github.com >/dev/null 2>&1 || { aviso "Inicia sesión primero con: gh auth login"; exit 1; }
yo=$(gh api user -q .login)
[[ "${yo,,}" == "${USUARIO,,}" ]] || { aviso "Estás conectado como $yo, no como $USUARIO."; exit 1; }
ok "conectado como $yo"
if [[ "$(gh config get git_protocol -h github.com 2>/dev/null)" != "ssh" ]] && ! gh auth status -h github.com 2>&1 | grep -q "'workflow'"; then
  aviso "gh necesita el permiso «workflow» para subir el workflow. Se abre el navegador para aprobarlo."
  gh auth refresh -h github.com -s workflow
fi

caja "1 · Workflow de las tarjetas"
mkdir -p .github/workflows
[[ -f workflow-perfil.yml ]] && mv workflow-perfil.yml .github/workflows/perfil.yml
[[ -f .github/workflows/perfil.yml ]] && ok ".github/workflows/perfil.yml" || { aviso "No encuentro el workflow."; exit 1; }

caja "2 · Repositorio $REPO"
[[ -d .git ]] || git init -q -b main
git add -A
if git diff --cached --quiet; then ok "sin cambios nuevos"; else git commit -q -m "Perfil estilo manga en blanco y negro"; ok "commit listo"; fi
proto=$(gh config get git_protocol -h github.com 2>/dev/null || echo https)
if gh repo view "$REPO" >/dev/null 2>&1; then
  url=$(gh repo view "$REPO" --json sshUrl,url -q "if \"$proto\" == \"ssh\" then .sshUrl else .url + \".git\" end")
  git remote get-url origin >/dev/null 2>&1 || git remote add origin "$url"
  if ! git push -q -u origin main 2>/dev/null; then
    aviso "El repo ya existe y tiene otro contenido (quizá el README que crea GitHub)."
    if si "¿Lo reemplazo con el perfil nuevo?"; then git push -q -f -u origin main; else aviso "No subí nada."; exit 1; fi
  fi
else
  gh repo create "$REPO" --public --source . --remote origin --push \
    --description "Mi perfil de GitHub: manga en blanco y negro, con tarjetas que se actualizan solas"
fi
ok "subido: https://github.com/$REPO"

caja "3 · Primera corrida del workflow"
sleep 6
run=$(gh run list -R "$REPO" -w perfil.yml -L 1 --json databaseId -q '.[0].databaseId' 2>/dev/null || true)
if [[ -z "$run" ]]; then gh workflow run perfil.yml -R "$REPO" && sleep 6 && run=$(gh run list -R "$REPO" -w perfil.yml -L 1 --json databaseId -q '.[0].databaseId'); fi
if gh run watch "$run" -R "$REPO" --exit-status >/dev/null; then ok "tablero y serpiente publicados en la rama output"
else aviso "El workflow falló. Mira el detalle con: gh run view $run -R $REPO --log-failed"; fi

caja "4 · Nombre, bio y ubicación de tu cuenta"
printf '  nombre:    %s\n  bio:       %s\n  ubicación: %s\n  correo:    %s\n' "$NOMBRE" "$BIO" "$UBICACION" "$CORREO"
if si "¿Los pongo en tu perfil?"; then
  if ! gh auth status -h github.com 2>&1 | grep -q "'user'"; then
    aviso "gh necesita el permiso «user». Se abre el navegador para aprobarlo."
    gh auth refresh -h github.com -s user
  fi
  gh api -X PATCH user -f name="$NOMBRE" -f bio="$BIO" -f location="$UBICACION" >/dev/null && ok "perfil actualizado"
  gh api -X PATCH user -f email="$CORREO" >/dev/null 2>&1 && ok "correo público: $CORREO" \
    || aviso "No pude mostrar el correo: verifícalo en github.com/settings/emails y elígelo en Public email."
fi

caja "5 · Descripción y temas de Vigía y devlog"
if si "¿Les pongo descripción y temas para que se encuentren mejor?"; then
  gh repo edit "$USUARIO/vigia-api" \
    --description "Monitor de salud de servicios web: revisa URLs, guarda el historial y avisa cuando algo cae · FastAPI + PostgreSQL" \
    --add-topic fastapi,python,postgresql,monitoring,uptime-monitor,docker,devops >/dev/null && ok "vigia-api"
  gh repo edit "$USUARIO/devlog-api" \
    --add-topic fastapi,python,postgresql,sqlalchemy,alembic,jwt,docker,rest-api >/dev/null && ok "devlog-api"
fi

caja "Listo"
echo "  Tu perfil: https://github.com/$USUARIO"
echo "  Falta un paso a mano: en tu perfil, «Customize your pins» y fija vigia-api y devlog-api."
echo "  Para redibujar el banner o los títulos: python3 scripts/arte.py, y luego git commit + push."

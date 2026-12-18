#!/usr/bin/env bash
# Segunda tanda del perfil: corrige el tablero, publica el portafolio y pone banners a Vigía y devlog.
# Uso, desde esta carpeta:  bash extras.sh
# Pide confirmación antes de cada cambio en GitHub. Se puede correr varias veces.
set -euo pipefail
cd "$(dirname "$0")"

USUARIO="Johan-v-p"
PROYECTOS="${PROYECTOS:-$HOME/proyectos}"
PERFIL="$PWD"
SITIO="$PROYECTOS/$USUARIO.github.io"
RAMA="docs/banner-manga"

caja() { printf '\n\033[1;7m %s \033[0m\n' "$*"; }
ok()   { printf '  \033[1m✓\033[0m %s\n' "$*"; }
aviso(){ printf '  \033[1m!\033[0m %s\n' "$*"; }
si()   { local r; read -r -p "  $1 [S/n] " r; [[ -z "$r" || "$r" =~ ^[sS] ]]; }
url_de() { # URL para git según el protocolo que usa gh
  local proto; proto=$(gh config get git_protocol -h github.com 2>/dev/null || echo https)
  gh repo view "$1" --json sshUrl,url -q "if \"$proto\" == \"ssh\" then .sshUrl else .url + \".git\" end"
}

caja "0 · Revisando gh"
command -v gh >/dev/null || { aviso "Falta gh (GitHub CLI)."; exit 1; }
gh auth status -h github.com >/dev/null 2>&1 || { aviso "Inicia sesión primero con: gh auth login"; exit 1; }
yo=$(gh api user -q .login)
[[ "${yo,,}" == "${USUARIO,,}" ]] || { aviso "Estás conectado como $yo, no como $USUARIO."; exit 1; }
ok "conectado como $yo"

caja "1 · Perfil: tablero corregido y link al portafolio"
git -C "$PERFIL" add -A
if git -C "$PERFIL" diff --cached --quiet; then ok "sin cambios nuevos"
else
  git -C "$PERFIL" commit -q -m "Corrige el singular de día y agrega el link al portafolio"
  git -C "$PERFIL" push -q origin main && ok "subido; el workflow redibuja el tablero en un minuto"
fi

caja "2 · Portafolio en https://johan-v-p.github.io"
[[ -f "$SITIO/index.html" ]] || { aviso "No encuentro $SITIO/index.html"; exit 1; }
if si "¿Publico el portafolio?"; then
  cd "$SITIO"
  [[ -d .git ]] || git init -q -b main
  git add -A
  git diff --cached --quiet || git commit -q -m "Portafolio en blanco y negro"
  if gh repo view "$USUARIO/$USUARIO.github.io" >/dev/null 2>&1; then
    git remote get-url origin >/dev/null 2>&1 || git remote add origin "$(url_de "$USUARIO/$USUARIO.github.io")"
    if ! git push -q -u origin main 2>/dev/null; then
      aviso "El repo del portafolio ya existe con otro contenido."
      if si "¿Lo reemplazo?"; then git push -q -f -u origin main; else aviso "No subí el portafolio."; fi
    fi
  else
    gh repo create "$USUARIO/$USUARIO.github.io" --public --source . --remote origin --push \
      --description "Mi portafolio: backend + DevOps, en blanco y negro"
  fi
  gh api -X POST "repos/$USUARIO/$USUARIO.github.io/pages" -f "source[branch]=main" -f "source[path]=/" >/dev/null 2>&1 \
    && ok "GitHub Pages activado" || ok "GitHub Pages ya estaba activo"
  ok "en uno o dos minutos queda en https://johan-v-p.github.io"
  if si "¿Pongo el portafolio como sitio web de tu cuenta?"; then
    if ! gh auth status -h github.com 2>&1 | grep -q "'user'"; then gh auth refresh -h github.com -s user; fi
    gh api -X PATCH user -f blog="https://johan-v-p.github.io" >/dev/null && ok "sitio web de tu cuenta actualizado"
  fi
  cd "$PERFIL"
fi

caja "3 · Banners para Vigía y devlog"
declare -A NOMBRE=([vigia-api]="Vigía" [devlog-api]="devlog")
declare -A LEMA=([vigia-api]="Monitor de salud de servicios web" [devlog-api]="Registro diario de estudio: sesiones, rachas y metas")
abiertos=()
if si "¿Abro un PR en cada repo con su banner arriba del README?"; then
  for repo in vigia-api devlog-api; do
    dir="$PROYECTOS/$repo"
    [[ -d "$dir/.git" ]] || { aviso "No encuentro $dir; lo salto."; continue; }
    git -C "$dir" fetch -q origin
    wt=$(mktemp -d)
    git -C "$dir" worktree add -q -B "$RAMA" "$wt" origin/main
    mkdir -p "$wt/docs"
    cp "$PERFIL/extras/$repo/banner-tinta.svg" "$PERFIL/extras/$repo/banner-papel.svg" "$wt/docs/"
    python3 - "$wt/README.md" "$repo" "${NOMBRE[$repo]}" "${LEMA[$repo]}" <<'PY'
import sys, pathlib
ruta, repo, nombre, lema = sys.argv[1:]
p = pathlib.Path(ruta)
texto = p.read_text(encoding="utf-8") if p.exists() else f"# {nombre}\n"
if "docs/banner-tinta.svg" not in texto:
    base = f"https://raw.githubusercontent.com/Johan-v-p/{repo}/main/docs"
    bloque = (f'<picture>\n'
              f'  <source media="(prefers-color-scheme: dark)" srcset="{base}/banner-tinta.svg">\n'
              f'  <source media="(prefers-color-scheme: light)" srcset="{base}/banner-papel.svg">\n'
              f'  <img alt="{nombre}: {lema}." src="{base}/banner-tinta.svg" width="100%">\n'
              f'</picture>\n\n')
    p.write_text(bloque + texto, encoding="utf-8")
PY
    git -C "$wt" add docs README.md
    if git -C "$wt" diff --cached --quiet; then ok "$repo ya tenía el banner"
    else
      git -C "$wt" commit -q -m "Agrega banner en blanco y negro al README"
      git -C "$wt" push -q -f -u origin "$RAMA"
      gh pr create -R "$USUARIO/$repo" --base main --head "$RAMA" \
        --title "Banner en blanco y negro para el README" \
        --body "Agrega un banner estilo manga arriba del README, en versión Tinta (modo oscuro) y Papel (modo claro). Las imágenes quedan en docs/." >/dev/null 2>&1 \
        && ok "PR abierto en $repo" || ok "el PR de $repo ya estaba abierto (actualizado)"
      abiertos+=("$repo")
    fi
    git -C "$dir" worktree remove --force "$wt"
  done
  if ((${#abiertos[@]})) && si "¿Fusiono esos PR ahora?"; then
    for repo in "${abiertos[@]}"; do
      (cd "$HOME" && gh pr merge "$RAMA" -R "$USUARIO/$repo" --squash --delete-branch >/dev/null) && ok "fusionado en $repo"
      git -C "$PROYECTOS/$repo" branch -D "$RAMA" >/dev/null 2>&1 || true
    done
    aviso "Para traer el cambio a tu copia local: git pull en cada repo."
  fi
fi

caja "Listo"
echo "  Quedan dos cosas que GitHub solo deja hacer desde la web (las imágenes están en ~/Imágenes/GitHub):"
echo "  · Foto de perfil: github.com/settings/profile → Profile picture → Edit → Upload a photo → avatar-tinta.png"
echo "  · Imagen para compartir cada repo: en el repo, Settings → General → Social preview → Edit → Upload an image"
echo "    (vigia-social.png en vigia-api y devlog-social.png en devlog-api)"

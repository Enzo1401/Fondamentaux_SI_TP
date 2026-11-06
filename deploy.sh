#!/usr/bin/env bash
# Deploiement de l'application sur la VM de preproduction.
# Usage : deploy.sh IMAGE_REF VERSION_ATTENDUE [PORT_HOTE] [PORT_INTERNE]
#   IMAGE_REF        image par digest, ex. ghcr.io/org/app@sha256:...
#   VERSION_ATTENDUE commit court que /version doit renvoyer
set -euo pipefail

IMAGE_REF="$1"
EXPECTED_VERSION="$2"
HOST_PORT="${3:-8080}"
INTERNAL_PORT="${4:-8000}"

CONTAINER="app-tp"
STATE_DIR="$HOME/app-tp"
CURRENT_FILE="$STATE_DIR/current_image"    # derniere version fonctionnelle
PREVIOUS_FILE="$STATE_DIR/previous_image"  # version d'avant
TIMEOUT=30

mkdir -p "$STATE_DIR"
log() { echo "[deploy] $*"; }

start_container() {
  docker rm -f "$CONTAINER" >/dev/null 2>&1 || true
  docker run -d --name "$CONTAINER" --restart unless-stopped \
    -p "$HOST_PORT:$INTERNAL_PORT" "$1" >/dev/null
}

# Attend que /health reponde ; si une version est donnee, verifie aussi /version.
check_service() {
  local expected="$1"
  for _ in $(seq 1 "$TIMEOUT"); do
    if curl -fsS "http://localhost:$HOST_PORT/health" >/dev/null 2>&1; then
      if [ -z "$expected" ] || curl -fsS "http://localhost:$HOST_PORT/version" | grep -q "$expected"; then
        return 0
      fi
    fi
    sleep 1
  done
  return 1
}

PREVIOUS_IMAGE=""
if [ -f "$CURRENT_FILE" ]; then
  PREVIOUS_IMAGE="$(cat "$CURRENT_FILE")"
fi

log "Version en place : ${PREVIOUS_IMAGE:-aucune}"
log "Nouvelle image   : $IMAGE_REF"

docker pull "$IMAGE_REF"
start_container "$IMAGE_REF"

if check_service "$EXPECTED_VERSION"; then
  log "SUCCES : /health repond et /version correspond a $EXPECTED_VERSION"
  curl -fsS "http://localhost:$HOST_PORT/version"; echo
  if [ -n "$PREVIOUS_IMAGE" ]; then
    echo "$PREVIOUS_IMAGE" > "$PREVIOUS_FILE"
  fi
  echo "$IMAGE_REF" > "$CURRENT_FILE"
  exit 0
fi

log "ECHEC : service indisponible ou mauvaise version apres ${TIMEOUT}s"
log "Journaux du conteneur :"
docker logs --tail 50 "$CONTAINER" || true

if [ -n "$PREVIOUS_IMAGE" ]; then
  log "ROLLBACK vers $PREVIOUS_IMAGE"
  start_container "$PREVIOUS_IMAGE"
  if check_service ""; then
    log "Rollback reussi : service retabli sur la version precedente"
    curl -fsS "http://localhost:$HOST_PORT/version"; echo
  else
    log "Rollback ECHOUE : intervention manuelle necessaire"
  fi
else
  log "Aucune version precedente enregistree : rollback impossible"
fi

exit 1

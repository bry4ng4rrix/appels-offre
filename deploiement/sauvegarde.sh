#!/usr/bin/env bash
# Sauvegarde de la base. Sans argument (cron du VPS, chaque nuit) : ~/sauvegardes/veille-AAAAMMJJ-HHMM.sql.gz,
# gardees 14 jours. Avec --sortie : le dump compresse sur la sortie standard (copie hors du VPS par
# .github/workflows/sauvegarde.yml).
# Restaurer : gunzip -c fichier.sql.gz | docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB"'
set -euo pipefail
cd "$(dirname "$0")/.."
dump() { docker compose exec -T db sh -c 'pg_dump --no-owner -U "$POSTGRES_USER" "$POSTGRES_DB"' | gzip -9; }

if [ "${1:-}" = "--sortie" ]; then
  dump
  exit
fi
umask 077
dossier="$HOME/sauvegardes"
mkdir -p "$dossier"
fichier="$dossier/veille-$(date +%Y%m%d-%H%M).sql.gz"
dump > "$fichier.partiel"
gzip -t "$fichier.partiel"
mv "$fichier.partiel" "$fichier"
find "$dossier" -name 'veille-*.sql.gz' -mtime +14 -delete
echo "$(date '+%F %T') $(du -h "$fichier" | cut -f1) $fichier"

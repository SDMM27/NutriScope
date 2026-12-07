#!/usr/bin/env bash
# Reconstruit le corpus et l'index RAG depuis zéro sur un poste neuf (après un clone).
#
# Prérequis : pip install -r requirements.txt ; ollama serve avec qwen3-embedding:0.6b
# et qwen3:8b ; data/extracts/products.parquet présent (chaîne data des TP 9-12).
#
# Usage : bash outils/reconstruire_rag.sh
set -euo pipefail
cd "$(dirname "$0")/.."

if [ ! -f data/extracts/products.parquet ]; then
  echo "ERREUR : data/extracts/products.parquet absent."
  echo "Rejouez d'abord la chaîne data des TP 9-12 (CSV -> nettoyage -> Parquet),"
  echo "ou récupérez data/extracts/ auprès de l'équipe."
  exit 1
fi

python -m src.corpus.fiches                 # data/corpus/fiches/ depuis products.parquet
python -m src.corpus.telecharger            # data/corpus/documents/ depuis les URLs de SOURCES
python -m src.rag.indexer --reconstruire    # index Chroma : 5 012 fiches
python -m src.rag.indexer_documents         # + extraits des documents autorisés par la licence
python -m pytest tests/test_rag.py tests/test_decoupage.py tests/test_indexer_documents.py \
    tests/test_metriques.py tests/test_comparaison.py tests/test_repondre.py -q
python -m src.eval.mesure --moteur comparaison --sortie resultats/retrieval_complet.csv
echo "OK : corpus + index prêts, tests au vert, mesures dans resultats/retrieval_complet.csv"

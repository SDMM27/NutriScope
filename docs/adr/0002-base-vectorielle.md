# ADR 0002 — Base vectorielle du RAG

- Les fiches produits doivent être recherchées par similarité cosinus dans un index local et persistant.
- Chroma fournit une collection persistante avec filtres sur les métadonnées et accepte les vecteurs calculés par Ollama.
- Qdrant est une option si l’index doit être servi séparément. Avec FAISS, l’application gérerait les métadonnées et leurs filtres.
- Nous retenons Chroma avec une collection `fiches` et un index sous `data/index/`.
- L’index reste local au poste. Son partage entre plusieurs postes demanderait une configuration supplémentaire.

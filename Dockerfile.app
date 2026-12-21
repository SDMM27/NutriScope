# Application Streamlit (TP 24) : elle n'appelle que l'API en HTTP, d'où une image légère.
FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

WORKDIR /app
# Mêmes versions que pyproject.toml : l'appli n'a besoin que de streamlit et requests.
RUN pip install --no-cache-dir streamlit==1.59.1 requests==2.34.2 \
    && useradd --system --create-home nutriscope

COPY src/app/app.py ./app.py

USER nutriscope
EXPOSE 8501
CMD ["streamlit", "run", "app.py", "--server.address=0.0.0.0", "--server.port=8501", "--server.headless=true"]

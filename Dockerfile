FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

# Instala as mesmas versões declaradas para o projeto.
# Esta camada é reutilizada enquanto requirements.txt não mudar.
COPY requirements.txt .
RUN python -m pip install -r requirements.txt

# A aplicação utiliza os artefatos prontos, sem treinar modelos.
COPY app/ ./app/
COPY models/ ./models/
COPY .streamlit/config.toml ./.streamlit/config.toml

# Permite executar os testes também dentro do container.
COPY tests/ ./tests/

EXPOSE 8501

# Verifica se o servidor está respondendo.
HEALTHCHECK --interval=30s --timeout=5s --start-period=30s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8501/_stcore/health', timeout=3)"

CMD ["python", "-m", "streamlit", "run", "app/app.py", \
     "--server.address=0.0.0.0", "--server.port=8501", \
     "--server.headless=true", "--browser.gatherUsageStats=false"]
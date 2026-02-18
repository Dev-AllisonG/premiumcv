FROM python:3.12-slim

WORKDIR /app

# Copia e instala dependências
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copia o código da aplicação
COPY . .

# Variáveis de ambiente para o Flask
ENV FLASK_APP=run:app
ENV FLASK_ENV=development

# Expõe a porta padrão do Flask
EXPOSE 5000

# Roda a aplicação (host 0.0.0.0 para aceitar conexões externas no container)
CMD ["flask", "run", "--host=0.0.0.0"]

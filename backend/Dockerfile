FROM python:3.12
WORKDIR /app
RUN pip install pdm
COPY pdm.lock pyproject.toml README.md ./
COPY src ./src
RUN pdm install --prod
ENTRYPOINT ["pdm", "run", "python", "-m", "user_backend"]

# Image for running qst itself (the sandbox for guide runs is a separate container started by DockerSandbox).
FROM python:3.12-slim
WORKDIR /app
COPY pyproject.toml ./
COPY src ./src
RUN pip install --no-cache-dir .
RUN useradd -m qst
USER qst
ENTRYPOINT ["qst"]

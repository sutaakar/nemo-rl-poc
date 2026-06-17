FROM python:3.12-slim
RUN mkdir -p /workspace /logs/verifier /logs/agent
COPY tests/test.sh /tests/test.sh
RUN chmod +x /tests/test.sh
WORKDIR /workspace

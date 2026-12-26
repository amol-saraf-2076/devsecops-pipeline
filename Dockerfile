FROM python:3.13-slim
WORKDIR /app
COPY gate.py .
USER 10001:10001
ENTRYPOINT ["python","-B","gate.py"]

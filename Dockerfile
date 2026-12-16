FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY arl ./arl
COPY suites ./suites
COPY prompts ./prompts
COPY validation ./validation
CMD ["python", "-m", "arl.benchmark"]

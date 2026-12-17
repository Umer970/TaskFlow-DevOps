FROM python:3.12-slim-bookworm

WORKDIR /tests

RUN apt-get update && \
    apt-get install -y --no-install-recommends \
    firefox-esr curl ca-certificates && \
    rm -rf /var/lib/apt/lists/*

RUN curl -fL --retry 3 \
    https://github.com/mozilla/geckodriver/releases/download/v0.37.1/geckodriver-v0.37.1-linux64.tar.gz \
    -o /tmp/geckodriver.tar.gz && \
    tar -xzf /tmp/geckodriver.tar.gz -C /usr/local/bin && \
    chmod +x /usr/local/bin/geckodriver && \
    rm /tmp/geckodriver.tar.gz

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY test_taskflow.py .

ENV PYTHONDONTWRITEBYTECODE=1

CMD ["pytest", "-v", "-p", "no:cacheprovider", "--junitxml=/reports/report.xml"]

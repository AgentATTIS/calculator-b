FROM python:3.14-slim-bookworm
WORKDIR /src
COPY requirements.lock .
RUN python3 -m pip install --no-cache-dir -r requirements.lock
COPY . .
RUN sh build.sh
CMD ["sh", "test.sh"]

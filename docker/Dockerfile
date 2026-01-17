FROM python:3.10-slim

WORKDIR /app

COPY ./test_cloud_scripts/ .

RUN pip install --no-cache-dir argparse

ENTRYPOINT ["python"]

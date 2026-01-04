FROM docker.io/library/spark:4.0.0

USER root

RUN apt-get update && \
    apt-get install -y python3-pip curl && \
    apt-get clean && \
    rm -rf /var/lib/apt/lists/*

COPY requirements.txt /tmp/requirements.txt

RUN pip3 install --no-cache-dir \
    -r /tmp/requirements.txt 

COPY packages.txt /tmp/packages.txt
COPY fetch_packages.py /tmp/fetch_packages.py
    
RUN python3 /tmp/fetch_packages.py

RUN rm /tmp/requirements.txt /tmp/packages.txt /tmp/fetch_packages.py

USER 185
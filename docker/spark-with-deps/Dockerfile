FROM docker.io/library/spark:4.0.0

USER root

RUN apt-get update && \
    apt-get install -y python3-pip curl && \
    apt-get clean && \
    rm -rf /var/lib/apt/lists/*

RUN curl -fLo cs https://git.io/coursier-cli-linux && \
    chmod +x cs && \
    mv cs /usr/local/bin/

COPY requirements.txt /tmp/requirements.txt

RUN pip3 install --upgrade pip
RUN pip3 install --no-cache-dir torch --index-url https://download.pytorch.org/whl/cpu
RUN pip3 install --no-cache-dir -r /tmp/requirements.txt 

ENV HF_HOME=/app/model_cache

RUN mkdir -p ${HF_HOME} && \
    chmod -R 777 ${HF_HOME}

RUN python3 -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('all-MiniLM-L6-v2')"

RUN chmod -R 777 ${HF_HOME}

WORKDIR /opt/spark/jars

COPY packages.txt /tmp/packages.txt

RUN packages=$(grep -v '^#' /tmp/packages.txt | tr '\n' ' ') && \
    echo "Resolving dependencies: $packages" && \
    /usr/local/bin/cs fetch --cache /tmp/coursier-cache $packages > /tmp/jars_list.txt && \
    xargs -a /tmp/jars_list.txt cp -n -t /opt/spark/jars/ || true

RUN rm -rf /tmp/requirements.txt /tmp/packages.txt /tmp/coursier-cache /tmp/jars_list.txt

USER 185
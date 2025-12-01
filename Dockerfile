FROM python:3.8-slim-bullseye AS python-builder

LABEL author="Le Truong Thong"
LABEL contact.gmail="thong.letruong2004@hcmut.edu.vn"

ARG DEBIAN_FRONTEND=noninteractive
ENV TZ=Asia/Ho_Chi_Minh

RUN apt-get update && apt-get install -y --no-install-recommends \
    locales git wget apt-utils make cmake gcc g++ build-essential \
    libsndfile1-dev ffmpeg \
    && locale-gen en_US.UTF-8 \
    && rm -rf /var/lib/apt/lists/*

ENV LANG=en_US.UTF-8
ENV LANGUAGE=en_US:en
ENV LC_ALL=en_US.UTF-8

# create virtual environment
RUN python3 -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

# install python dependencies
COPY requirements.txt /src/requirements.txt
RUN pip install --upgrade pip && \
    pip install --no-cache-dir -r /src/requirements.txt && \
    rm -rf /root/.cache/pip


FROM python:3.8-slim-bullseye AS runtime

ARG DEBIAN_FRONTEND=noninteractive
ENV TZ=Asia/Ho_Chi_Minh

RUN apt-get update && apt-get -y --no-install-recommends install \
    locales ffmpeg \
    && locale-gen en_US.UTF-8 \
    && rm -rf /var/lib/apt/lists/*

ENV LANG=en_US.UTF-8
ENV LANGUAGE=en_US:en
ENV LC_ALL=en_US.UTF-8

# copy venv
COPY --from=python-builder /opt/venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

COPY . /src/
WORKDIR /src/

# Run full pipeline
CMD ["bash", "-c", "python3 grammar.py && python3 sentences_parsing.py && python3 semantic_extractor.py && python3 grammatical_relation.py && python3 generate_logical.py && python3 qa_system.py"]

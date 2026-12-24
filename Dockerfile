FROM ghcr.io/astral-sh/uv:0.11.13@sha256:841c8e6fe30a8b07b4478d12d0c608cba6de66102d29d65d1cc423af86051563 AS uv
FROM python:3.12.7-slim-bookworm@sha256:60d9996b6a8a3689d36db740b49f4327be3be09a21122bd02fb8895abb38b50d
COPY --from=uv /uv /usr/local/bin/uv
WORKDIR /study
ENV UV_PYTHON_DOWNLOADS=never UV_NO_CACHE=1
RUN set -eu; \
    echo 'deb [check-valid-until=no] https://snapshot.debian.org/archive/debian/20261001T000000Z/ bookworm main' > /etc/apt/sources.list; \
    rm -f /etc/apt/sources.list.d/debian.sources; \
    apt-get -o Acquire::Retries=3 update; \
    DEBIAN_FRONTEND=noninteractive apt-get install --no-install-recommends -y make texlive-latex-extra texlive-fonts-extra texlive-fonts-recommended; \
    rm -rf /var/lib/apt/lists/*
RUN apt-get -o Acquire::Retries=3 update && \
    DEBIAN_FRONTEND=noninteractive apt-get install --no-install-recommends -y texlive-plain-generic && \
    rm -rf /var/lib/apt/lists/*
COPY .python-version uv.lock pyproject.toml Makefile ./
RUN make setup
COPY . .
CMD ["make", "reproduce"]

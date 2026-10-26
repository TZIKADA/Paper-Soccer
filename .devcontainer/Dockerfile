FROM registry.fedoraproject.org/fedora

RUN dnf install -y uv git && dnf clean all

RUN useradd -m -u 1000 dev
USER dev

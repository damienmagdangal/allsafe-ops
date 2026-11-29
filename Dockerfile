FROM python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016
RUN apt-get -o APT::Update::Error-Mode=any update \
    && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends --only-upgrade \
       libzstd1=1.5.7+dfsg-1+deb13u1 login.defs=1:4.17.4-2+deb13u1 passwd=1:4.17.4-2+deb13u1 \
    && rm -rf /var/lib/apt/lists/*
WORKDIR /opt/allsafe
COPY requirements.txt .
RUN --mount=type=secret,id=pip_ca,target=/run/secrets/pip_ca if [ -f /run/secrets/pip_ca ]; then export PIP_CERT=/run/secrets/pip_ca; fi && pip install --no-cache-dir -r requirements.txt && useradd -u 10001 -m allsafe && install -d -o allsafe -g allsafe /data
COPY --chown=allsafe:allsafe allsafe_ops allsafe_ops
RUN chmod -R u+rX,go-rwx /opt/allsafe/allsafe_ops
USER allsafe
ENV ALLSAFE_OPS_DATA=/data PYTHONDONTWRITEBYTECODE=1
ENTRYPOINT ["python","-m","allsafe_ops"]

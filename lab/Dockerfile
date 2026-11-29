FROM ubuntu@sha256:562111b88caa79c71391c0c4d3c2114a7d5c35915c20561fd893cb1e07929e6b
RUN apt-get -o APT::Update::Error-Mode=any update \
    && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends --only-upgrade \
       libc6=2.39-0ubuntu8.12 libc-bin=2.39-0ubuntu8.12 \
    && rm -rf /var/lib/apt/lists/*
RUN mkdir -p /usr/share/allsafe-base && cp -a /etc /usr/share/allsafe-base/etc && cp -a /var/lib/dpkg /usr/share/allsafe-base/dpkg && rm -f /usr/share/allsafe-base/etc/hostname /usr/share/allsafe-base/etc/hosts /usr/share/allsafe-base/etc/resolv.conf
LABEL org.allsafe.ops.image="ubuntu-noble-1"
CMD ["sh","-ec","cp -a /usr/share/allsafe-base/etc/. /etc/; cp -a /usr/share/allsafe-base/dpkg/. /var/lib/dpkg/; touch /run/allsafe-ready; exec sleep infinity"]

FROM python:latest

RUN apt-get update \
    && apt-get install -y --no-install-recommends openssh-server \
    && rm -rf /var/lib/apt/lists/* \
    && useradd -m -s /bin/bash student \
    && printf '\nPasswordAuthentication no\nKbdInteractiveAuthentication no\nPubkeyAuthentication yes\nPermitRootLogin no\nAllowUsers student\n' >> /etc/ssh/sshd_config

COPY hello.py /home/student/hello.py
COPY entrypoint.sh /entrypoint.sh

RUN chmod 755 /home/student/hello.py /entrypoint.sh \
    && chown student:student /home/student/hello.py

EXPOSE 22

ENTRYPOINT ["/entrypoint.sh"]

FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

RUN apt-get update \
    && apt-get install -y --no-install-recommends openssh-server \
    && rm -rf /var/lib/apt/lists/* \
    && useradd -m -s /bin/bash dev \
    && mkdir -p /home/dev/.ssh \
    && chown -R dev:dev /home/dev/.ssh \
    && chmod 700 /home/dev/.ssh \
    && printf '\nPasswordAuthentication no\nPubkeyAuthentication yes\nPermitRootLogin no\n' >> /etc/ssh/sshd_config \
    && ssh-keygen -A

COPY app.py /app/app.py

EXPOSE 8888
EXPOSE 22

CMD ["sh", "-c", "mkdir -p /var/run/sshd && python /app/app.py & exec /usr/sbin/sshd -D -e"]

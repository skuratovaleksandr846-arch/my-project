#!/bin/bash
set -euo pipefail

mkdir -p /var/run/sshd /home/student/.ssh
cp /keys/id_ed25519.pub /home/student/.ssh/authorized_keys
chown -R student:student /home/student/.ssh
chmod 700 /home/student/.ssh
chmod 600 /home/student/.ssh/authorized_keys

ssh-keygen -A
exec /usr/sbin/sshd -D -e

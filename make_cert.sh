#!/usr/bin/env bash
# Make a new server certificate and key for the GOAL server.
# Usage, from the project folder:  ./make_cert.sh [IP ...]
# 127.0.0.1 is always included; with no IP given, the Tailscale IP is added if there is one.
# Commit the new server_cert.pem so players can pull it. Never share server_key.pem.
set -euo pipefail
cd "$(dirname "$0")"

ips=("127.0.0.1" "$@")
if [ $# -eq 0 ] && command -v tailscale >/dev/null && tailscale_ip=$(tailscale ip -4 2>/dev/null); then
    ips+=("$tailscale_ip")
fi

{
    printf '[req]\ndistinguished_name = req_distinguished_name\nx509_extensions = v3_req\nprompt = no\n\n'
    printf '[req_distinguished_name]\nCN = GOAL server\n\n'
    printf '[v3_req]\nsubjectAltName = @alt_names\n\n[alt_names]\n'
    i=1
    for ip in "${ips[@]}"; do
        printf 'IP.%d = %s\n' "$i" "$ip"
        i=$((i + 1))
    done
} > openssl.cnf

openssl req -x509 -newkey rsa:4096 -nodes -days 3650 \
    -keyout server_key.pem -out server_cert.pem -config openssl.cnf
chmod 600 server_key.pem
echo "Certificate made for: ${ips[*]}"

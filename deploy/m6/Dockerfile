ARG CADDY_IMAGE=ghcr.io/qinbatista/la-dns-tls-proxy:latest
ARG HAPROXY_IMAGE=haproxy:3.2-alpine

FROM ${CADDY_IMAGE} AS media-https
COPY deploy/m6/Caddyfile /etc/caddy/Caddyfile

FROM ${HAPROXY_IMAGE} AS shared-ingress
COPY deploy/m6/haproxy.cfg /usr/local/etc/haproxy/haproxy.cfg

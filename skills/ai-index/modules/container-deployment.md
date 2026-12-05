# Container deployment

Start at [compose.yaml](../../../compose.yaml) and preserve the API service's private binding, file ownership, and healthcheck. The optional [Caddy proxy](../../../Caddyfile) handles HTTPS outside the API. [Image publication](../../../.github/workflows/publish-image.yml) tests and publishes the multiarch API image. Use the [deployment tests](../../../tests/test_deployment_contract.py) for invariants and verify live traffic before changing ingress.

The [Pi overlay](../../../compose.mypi.yaml) runs one container and publishes TCP 7009. Its [process supervisor](../../../deploy/mypi/serve.py) keeps the API on loopback and runs [Caddy](../../../deploy/mypi/Caddyfile) with separate DNS credentials. The existing Caddy volumes retain certificate renewal state, and job URLs use the HTTPS 7009 origin.

The [Mac mini override](../../../compose.m6.yaml) adds shared TCP ingress and a private HTTPS frontend. Preserve the original SSH backend and the Shortcut's authenticated media contract. Check the [protocol routing](../../../deploy/m6/haproxy.cfg), then the [HTTPS route and DNS certificate](../../../deploy/m6/Caddyfile). Read back the established SSH host key and a complete media job through the shared listener before changing the router target.

The home Wi-Fi hostname reaches the same private HTTPS frontend over an on-link IPv6 listener. The [LAN relay](../../../deploy/m6/relay_ipv6.py) limits that listener to the home subnet. Confirm that polling and file links use the incoming HTTPS origin for both LAN and WAN requests. The M6 overlay trusts proxy headers from the private Compose network and keeps the API on its loopback binding.

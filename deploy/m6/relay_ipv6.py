"""Relay an accepted launchd socket only for clients on the home IPv6 subnet."""

import ipaddress
import os
import socket
import sys


def main() -> None:
    home_network = ipaddress.IPv6Network(sys.argv[1])
    with socket.fromfd(sys.stdin.fileno(), socket.AF_INET6, socket.SOCK_STREAM) as connection:
        source = ipaddress.IPv6Address(connection.getpeername()[0].split("%", 1)[0])
        if source not in home_network:
            return
        connection.settimeout(8)
        try:
            if connection.recv(1, socket.MSG_PEEK) != b"\x16":
                return
        except (ConnectionError, TimeoutError):
            return
        finally:
            connection.setblocking(True)
    os.execv("/usr/bin/nc", ["/usr/bin/nc", "127.0.0.1", "11022"])


if __name__ == "__main__":
    main()

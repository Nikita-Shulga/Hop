"""Trusted HTTPS for Hop's own connections: the connection server, updates and the TLS relay.

Python on macOS doesn't use the system keychain. A packaged app looks for root certificates where the
build machine's OpenSSL kept them (such as /opt/homebrew/etc/openssl@3), which most Macs don't have,
so its HTTPS connections failed certificate checks unless something like Homebrew happened to provide
them. Hop carries Mozilla's root certificates (certifi) and adds them to the system's own; certificate
and hostname verification stay fully on.
"""
import functools
import os
import ssl

try:
    import certifi
except ImportError:  # running from an older source checkout: system roots only
    certifi = None


def ca_file():
    """Path of the bundled root certificates, or None."""
    if certifi is None:
        return None
    try:
        path = certifi.where()
    except Exception:
        return None
    return path if path and os.path.isfile(path) else None


def install_default():
    """Let code that builds its own default context (aioice's TLS relay) find the bundled roots too.

    A certificate file the user set themselves (SSL_CERT_FILE) is kept.
    """
    path = ca_file()
    if path and not os.environ.get("SSL_CERT_FILE"):
        os.environ["SSL_CERT_FILE"] = path


@functools.lru_cache(maxsize=1)
def client_context():
    """A verifying client context: the system's roots plus the bundled ones."""
    context = ssl.create_default_context()
    path = ca_file()
    if path:
        try:
            context.load_verify_locations(cafile=path)
        except (OSError, ssl.SSLError):
            pass
    return context

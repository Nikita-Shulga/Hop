"""Reaching the connection server: verified HTTPS on every platform, and knowing whether it offers a relay."""
import os
import ssl
from unittest.mock import Mock

import pytest
from aiortc import RTCIceServer

import hop_tls
import host
import remote


def test_https_context_verifies_and_carries_root_certificates():
    context = hop_tls.client_context()
    assert context.verify_mode == ssl.CERT_REQUIRED and context.check_hostname is True
    assert hop_tls.ca_file() is not None  # certifi is a requirement: packaged Macs need it
    assert context.cert_store_stats()["x509_ca"] > 50


def test_bundled_roots_become_the_default_but_never_replace_the_users_own(monkeypatch):
    monkeypatch.delenv("SSL_CERT_FILE", raising=False)
    hop_tls.install_default()
    assert os.environ["SSL_CERT_FILE"] == hop_tls.ca_file()
    monkeypatch.setenv("SSL_CERT_FILE", "/etc/my-company-roots.pem")
    hop_tls.install_default()
    assert os.environ["SSL_CERT_FILE"] == "/etc/my-company-roots.pem"


@pytest.mark.parametrize("servers,expected", [
    ([RTCIceServer(urls=["stun:stun.cloudflare.com:3478"])], False),
    ([RTCIceServer(urls=["turn:turn.example.com:3478"])], False),  # a relay address without credentials
    ([RTCIceServer(urls=["stun:a:3478"]),
      RTCIceServer(urls=["turn:turn.cloudflare.com:3478?transport=udp",
                         "turns:turn.cloudflare.com:443?transport=tcp"], username="u", credential="c")], True),
    ([RTCIceServer(urls="turns:relay.example.com:5349", username="u", credential="c")], True),
])
def test_relay_detection(servers, expected):
    assert remote.CloudLink.has_relay(servers) is expected


class _Reply:
    def __init__(self, data):
        self.data = data

    async def __aenter__(self):
        return self

    async def __aexit__(self, *a):
        return False

    async def json(self, content_type=None):
        return self.data


@pytest.mark.asyncio
async def test_the_host_learns_whether_its_server_offers_a_relay():
    changes = []
    link = remote.CloudLink(Mock(), "https://hop.example.com", "123456789", "k" * 32,
                            on_change=lambda: changes.append(link.relay), site_key="s" * 20)
    stun_only = {"iceServers": [{"urls": ["stun:stun.cloudflare.com:3478"]}]}
    with_relay = {"iceServers": [{"urls": ["stun:stun.cloudflare.com:3478"]},
                                 {"urls": ["turn:turn.cloudflare.com:3478?transport=udp"],
                                  "username": "u", "credential": "c"}]}
    link._http = Mock(get=lambda *a, **k: _Reply(stun_only))
    await link._ice_servers()
    assert link.relay is False
    link._http = Mock(get=lambda *a, **k: _Reply(with_relay))
    servers = await link._ice_servers()
    assert link.relay is True and remote.CloudLink.has_relay(servers)
    assert changes == [False, True]

    def unreachable(*a, **k):
        raise OSError("no network")
    link._http = Mock(get=unreachable)
    fallback = await link._ice_servers()
    assert link.relay is True  # a failed check doesn't claim the relay went away
    assert fallback[0].urls == ["stun:stun.cloudflare.com:3478"]


def test_host_window_status_reports_the_relay(tmp_path, monkeypatch):
    monkeypatch.setattr(host, "CONFIG_PATH", str(tmp_path / "config.json"))
    cfg = {"notify": False, "keepAwake": False, "cloudEnabled": True, "cloudUrl": "https://hop.example.com",
           "cloudId": "123456789", "siteKey": "s" * 20, "cloudKey": "k" * 32, "cloudPassword": "test-pass-hop"}
    server = host.HopServer("Test", 0, "731926", "test-id", cfg)
    try:
        assert server.cloud_status()["relay"] is None  # not connected yet
        server.cloud = Mock(state="online", error="", relay=False, host_id="123456789")
        assert server.cloud_status()["relay"] is False
        server.cloud.relay = True
        assert server.cloud_status()["relay"] is True
        cfg["cloudEnabled"] = False
        assert server.cloud_status()["relay"] is None
    finally:
        for pool in (server.io_ex, server.clip.ex, server._mdns_ex):
            pool.shutdown(wait=True)


def test_relay_help_link_is_one_of_the_fixed_pages():
    assert host.RELAY_GUIDE_URL.startswith(host.GUIDE_URL + "#")
    with open(os.path.join(os.path.dirname(host.__file__), "cloud", "README.md"), encoding="utf-8") as f:
        assert "## Add the relay for connections from other networks" in f.read()

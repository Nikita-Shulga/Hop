import asyncio
import json

from aiortc import RTCConfiguration, RTCPeerConnection
from PIL import Image
import pytest

import remote


@pytest.mark.asyncio
async def test_real_webrtc_video_and_large_unicode_data():
    """Real ICE/DTLS/SRTP/SCTP on loopback, without a cloud account or external STUN."""
    host = RTCPeerConnection(RTCConfiguration(iceServers=[]))
    viewer = RTCPeerConnection(RTCConfiguration(iceServers=[]))
    channel_ready = asyncio.get_running_loop().create_future()
    track_ready = asyncio.get_running_loop().create_future()
    data = viewer.createDataChannel("hop")
    viewer_socket = remote.ChannelSocket(viewer, data)

    @host.on("datachannel")
    def channel(ch):
        channel_ready.set_result(remote.ChannelSocket(host, ch))

    @viewer.on("track")
    def track(t):
        if t.kind == "video":
            track_ready.set_result(t)

    screen = remote.ScreenTrack()
    async def image():
        return Image.new("RGB", (640, 360), (210, 70, 30))
    screen.source = image
    host.addTrack(screen)
    viewer.addTransceiver("video", direction="recvonly")
    try:
        await viewer.setLocalDescription(await viewer.createOffer())
        await host.setRemoteDescription(viewer.localDescription)
        await host.setLocalDescription(await host.createAnswer())
        await viewer.setRemoteDescription(host.localDescription)
        socket = await asyncio.wait_for(channel_ready, 15)
        track = await asyncio.wait_for(track_ready, 15)
        frame = await asyncio.wait_for(track.recv(), 15)
        assert (frame.width, frame.height) == (640, 360)
        pixel = frame.to_image().getpixel((320, 180))
        assert abs(pixel[0] - 210) < 20 and abs(pixel[1] - 70) < 20
        payload = json.dumps({"t": "clip", "s": "Привет 文件 🚀" * 10000})
        await socket.send_str(payload)
        result = await asyncio.wait_for(viewer_socket.receive(), 15)
        assert json.loads(result.data) == json.loads(payload)
        await viewer_socket.send_str(json.dumps({"t": "ack"}))
        result = await asyncio.wait_for(socket.receive(), 5)
        assert json.loads(result.data) == {"t": "ack"}
    finally:
        await viewer.close()
        await host.close()


@pytest.mark.asyncio
async def test_internet_session_input_files_and_video_end_to_end(tmp_path, monkeypatch):
    """A whole internet session over real WebRTC, through CloudLink's answer path: sign in, then the
    mouse (press included — it shares the `down` type with file downloads), keyboard, a file request
    and the video all work. Input is recorded instead of injected."""
    import hashlib
    from unittest.mock import Mock

    from aiortc import RTCSessionDescription

    import host

    monkeypatch.setattr(host, "CONFIG_PATH", str(tmp_path / "config.json"))
    monkeypatch.setattr(host, "SHARED_DIR", str(tmp_path / "shared"))
    monkeypatch.setattr(host, "ACTIVITY", Mock())
    monkeypatch.setattr(host, "mouse", Mock(position=(10, 10)))
    monitor = {"index": 1, "left": 0, "top": 0, "width": 1280, "height": 720}
    monkeypatch.setattr(host, "list_monitors", lambda: [dict(monitor)])
    monkeypatch.setattr(host, "capture_image", lambda mon, maxw: Image.new("RGB", (640, 360), (30, 160, 90)))
    calls = []
    for name in ("move", "button", "click", "scroll", "key", "text"):
        monkeypatch.setattr(host.InputState, name,
                            lambda self, *a, _n=name: calls.append((_n,) + (a[1:] if _n in ("move", "button", "click") else a)))

    device = {"id": "0123456789abcdef", "token": "ab" * 24}
    cfg = {"notify": False, "keepAwake": False, "cloudPassword": "test-pass-hop",
           "trustedDevices": [{"id": device["id"], "hash": hashlib.sha256(device["token"].encode()).hexdigest(),
                               "name": "Mac", "added": 1, "seen": 1}]}
    server = host.HopServer("Test", 0, "731926", "test-id", cfg)
    server.notify = Mock()
    link = remote.CloudLink(server, "https://hop.example.invalid", "123456789", "k" * 32)
    answers = asyncio.Queue()

    async def no_ice():
        return []

    async def signal(obj):
        await answers.put(obj)

    link._ice_servers = no_ice
    link._send = signal

    viewer = RTCPeerConnection(RTCConfiguration(iceServers=[]))
    data = viewer.createDataChannel("lv", ordered=True)
    socket = remote.ChannelSocket(viewer, data)
    viewer.addTransceiver("video", direction="recvonly")
    track_ready = asyncio.get_running_loop().create_future()
    opened = asyncio.get_running_loop().create_future()
    viewer.on("track", lambda t: t.kind == "video" and not track_ready.done() and track_ready.set_result(t))
    data.on("open", lambda: opened.done() or opened.set_result(True))

    async def receive(kind):
        while True:
            m = await asyncio.wait_for(socket.receive(), 15)
            d = json.loads(m.data)
            if d.get("t") == kind:
                return d

    session = None
    try:
        await viewer.setLocalDescription(await viewer.createOffer())
        session = asyncio.ensure_future(link._answer("sid", viewer.localDescription.sdp, "203.0.113.5",
                                                     "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)"))
        answer = await asyncio.wait_for(answers.get(), 20)
        assert answer["t"] == "answer"
        await viewer.setRemoteDescription(RTCSessionDescription(sdp=answer["sdp"], type="answer"))
        await asyncio.wait_for(opened, 15)
        await socket.send_str(json.dumps({"t": "auth", "pin": "test-pass-hop", "device": device}))
        hello = await receive("hello")
        assert hello["control"] is True and "files" in hello["features"]

        for msg in ({"t": "move", "x": 0.2, "y": 0.2},
                    {"t": "down", "b": "left", "x": 0.25, "y": 0.5},
                    {"t": "move", "x": 0.3, "y": 0.5},
                    {"t": "up", "b": "left", "x": 0.3, "y": 0.5},
                    {"t": "click", "b": "right", "x": 0.5, "y": 0.5, "n": 1},
                    {"t": "scroll", "dx": 0, "dy": 2},
                    {"t": "key", "k": "a", "down": True},
                    {"t": "key", "k": "a", "down": False},
                    {"t": "down", "id": "f1", "name": "missing.txt"}):
            await socket.send_str(json.dumps(msg))
        err = await receive("down.err")
        assert err["id"] == "f1"
        for _ in range(100):
            if len(calls) >= 8:
                break
            await asyncio.sleep(0.05)
        assert calls == [("move", 0.2, 0.2),
                         ("button", "left", 0.25, 0.5, True),
                         ("move", 0.3, 0.5),
                         ("button", "left", 0.3, 0.5, False),
                         ("click", "right", 0.5, 0.5, 1),
                         ("scroll", 0, 2),
                         ("key", "a", True),
                         ("key", "a", False)]
        host.ACTIVITY.declare.assert_called_with(True)  # the display is woken when the session starts

        track = await asyncio.wait_for(track_ready, 15)
        for _ in range(60):  # black frames until sign-in, then the screen
            frame = await asyncio.wait_for(track.recv(), 15)
            if frame.width == 640:
                break
        assert (frame.width, frame.height) == (640, 360)
        pixel = frame.to_image().getpixel((320, 180))
        assert abs(pixel[1] - 160) < 25
    finally:
        await viewer.close()
        if session is not None:
            await asyncio.wait_for(session, 15)
        await link.stop()
        for pool in (server.io_ex, server.clip.ex, server._mdns_ex):
            pool.shutdown(wait=True)


def test_video_odd_dimensions():
    assert remote.even_size(Image.new("RGB", (641, 361))).size == (640, 360)

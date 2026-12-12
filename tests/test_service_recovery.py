"""Named camera selection must not depend on an unrelated service."""

import httpx
import pytest

from fleet import files
from fleet.transport import Failure, Printer


async def test_named_camera_outage_and_recovery():
    calls = []
    available = False

    def handle(req):
        calls.append(req.url.host)
        if req.url.host == "fixture.invalid":
            return httpx.Response(503)
        assert "x-api-key" not in req.headers and "authorization" not in req.headers
        if req.url.host == "primary.invalid" and not available:
            return httpx.Response(502)
        return httpx.Response(200, headers={"content-type": "image/jpeg"}, content=b"image")

    views = [
        {"name": name, "snapshot_url": f"http://{name}.invalid/snapshot"}
        for name in ("primary", "alternate")
    ]
    p = Printer("demo", {"url": "http://fixture.invalid", "cameras": views}, httpx.MockTransport(handle))
    p.headers["X-Api-Key"] = "example"
    try:
        with pytest.raises(Failure, match="502"):
            await files.camera(p, "primary")
        assert (await files.camera(p, "alternate"))[0] == b"image"
        available = True
        assert (await files.camera(p, "primary"))[0] == b"image"
        assert calls == ["primary.invalid", "alternate.invalid", "primary.invalid"]
        with pytest.raises(Failure, match="503"):
            await files.camera(p, "unlisted")
    finally:
        await p.http.aclose()


async def test_empty_snapshot_and_timeout():
    variants = ["empty", "timeout", "ok"]

    def handle(req):
        if req.url.host == "fixture.invalid":
            return httpx.Response(
                200,
                json={
                    "result": {
                        "webcams": [{"name": "sample", "snapshot_url": "http://camera.invalid/snap"}]
                    }
                },
            )
        response = variants.pop(0)
        if response == "timeout":
            raise httpx.ReadTimeout("private request details")
        return httpx.Response(
            200, headers={"content-type": "image/jpeg"}, content=b"" if response == "empty" else b"image"
        )

    p = Printer("demo", {"url": "http://fixture.invalid"}, httpx.MockTransport(handle))
    try:
        with pytest.raises(Failure, match="empty"):
            await files.camera(p, "sample")
        with pytest.raises(Failure, match="ReadTimeout") as info:
            await files.camera(p, "sample")
        assert "private request" not in str(info.value)
        assert (await files.camera(p, "sample"))[0] == b"image"
        assert not variants
    finally:
        await p.http.aclose()


async def test_secondary_error_keeps_original():
    from fleet.discovery import status

    def handle(req):
        return httpx.Response(503 if req.method == "POST" else 502)

    p = Printer("demo", {"url": "http://fixture.invalid"}, httpx.MockTransport(handle))
    try:
        p.cache["discovery"] = (1, "old")
        result = await status(p)
        assert "503" in result["query_error"] and "502" in result["error"]
        assert not p.cache
    finally:
        await p.http.aclose()

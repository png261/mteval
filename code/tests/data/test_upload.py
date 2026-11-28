import httpx
import pytest


def test_uploader_streams_the_file_with_content_length(tmp_path):
    from mteval.dataset.zenodo_uploader import ZenodoUploader
    payload = b"x" * 3_000_000
    f = tmp_path / "my pkg.tar.gz"
    f.write_bytes(payload)
    seen = {}

    def handler(request: httpx.Request) -> httpx.Response:
        seen["url"], seen["len"] = str(request.url), request.headers.get("content-length")
        seen["body"] = b"".join(request.stream)
        return httpx.Response(201, json={"key": "my pkg.tar.gz", "size": len(payload), "checksum": "md5:1"})

    up = ZenodoUploader(token="t", transport=httpx.MockTransport(handler))
    res = up.upload_file("https://zenodo.org/api/files/bucket", f)
    assert seen["len"] == str(len(payload)) and seen["body"] == payload
    assert seen["url"].endswith("my%20pkg.tar.gz") and res["size"] == len(payload)
    with pytest.raises(FileNotFoundError):
        up.upload_file("https://zenodo.org/api/files/bucket", tmp_path / "missing")

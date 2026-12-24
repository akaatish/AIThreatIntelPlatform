"""Read a single operator-approved, public TAXII 2.1 collection."""

import json
from urllib.parse import urlsplit

import requests

from cti.exchange import MAX_BYTES, MAX_OBJECTS, read_bundle, wrap

MEDIA = "application/taxii+json;version=2.1"


def fetch_collection(endpoint):
    url = urlsplit(endpoint)
    if (
        url.scheme != "https"
        or not url.hostname
        or url.username is not None
        or url.query
        or url.fragment
        or "\\" in endpoint
        or not url.path.endswith("/objects/")
    ):
        raise ValueError("Configure an approved HTTPS collection objects endpoint.")
    objects = []
    params = {"limit": 50}
    remaining = MAX_BYTES
    with requests.Session() as session:
        session.trust_env = False
        for _ in range(5):
            with session.get(
                endpoint,
                headers={"Accept": MEDIA, "Accept-Encoding": "identity"},
                params=params,
                timeout=(3, 8),
                allow_redirects=False,
                stream=True,
            ) as response:
                media = (
                    response.headers.get("Content-Type", "").lower().replace(" ", "")
                )
                if (
                    response.status_code != 200
                    or media.split(";")[0] != "application/taxii+json"
                    or "version=2.1" not in media.split(";")
                ):
                    raise ValueError("Unexpected TAXII response.")
                payload = bytearray()
                for chunk in response.iter_content(16384):
                    remaining -= len(chunk)
                    if remaining < 0:
                        raise ValueError("Collection exceeds 1 MB.")
                    payload.extend(chunk)
            envelope = json.loads(payload)
            if (
                not isinstance(envelope, dict)
                or not isinstance(envelope.get("objects", []), list)
                or not isinstance(envelope.get("more", False), bool)
            ):
                raise TypeError("Invalid envelope.")
            objects.extend(envelope.get("objects", []))
            if len(objects) > MAX_OBJECTS:
                raise ValueError("Collection exceeds object limit.")
            if not envelope.get("more"):
                return (
                    read_bundle(json.dumps(wrap(objects)).encode()) if objects else None
                )
            token = envelope.get("next")
            if not isinstance(token, str) or not token or len(token) > 2048:
                raise ValueError("Missing or invalid pagination token.")
            params = {"limit": 50, "next": token}
    raise ValueError("Collection exceeds page limit.")

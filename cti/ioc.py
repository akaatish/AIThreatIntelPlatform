import json

import pandas as pd

"""Offline report analysis. No DNS, URL fetching or remote reputation calls."""

import re
from ipaddress import ip_address
from urllib.parse import urlsplit

from cti.demo import observations, summarize

LIMIT = 50000
HASHES = {32: "MD5", 40: "SHA-1", 64: "SHA-256", 128: "SHA-512"}
TOKEN = re.compile(r"""[a-z]{1,16}://[^\s<>"']+|[\w.:@%-]+""", re.IGNORECASE)
DOMAIN = re.compile(r"(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,63}")


def host_type(value):
    if "%" in value:
        return None
    try:
        ip = ip_address(value)
        return f"IPv{ip.version}", str(ip)
    except ValueError:
        if len(value) <= 253 and DOMAIN.fullmatch(value.lower()):
            return "Domain", value.lower()
    return None


def normalize(raw):
    value = raw.rstrip(".,;!?)")
    if "://" in value:
        try:
            url = urlsplit(value)
            if (
                url.scheme not in ("http", "https", "hxxp", "hxxps")
                or url.username is not None
            ):
                return None
            host = host_type((url.hostname or "").removesuffix("."))
            if not host or "\\" in value or url.netloc.endswith(":"):
                return None
            scheme = url.scheme.replace("hxxp", "http")
            name = f"[{host[1]}]" if host[0] == "IPv6" else host[1]
            port = url.port
            if port == 0:
                return None
            if port and port != {"http": 80, "https": 443}[scheme]:
                name += f":{port}"
            return "URL", f"{scheme}://{name}{url.path or '/'}"
        except ValueError:
            return None
    if len(value) in HASHES and re.fullmatch("[a-fA-F0-9]+", value):
        return HASHES[len(value)], value.lower()
    if value.count(":") == 1:
        address, port = value.split(":")
        if port and not (re.fullmatch("[0-9]{1,5}", port) and 0 < int(port) <= 65535):
            return None
        value = address
    return host_type(value)


def extract(report):
    if len(report) > LIMIT:
        raise ValueError("Report exceeds the character limit")
    found = {}
    for line_number, line in enumerate(report.splitlines(), 1):
        line = line.replace("[.]", ".").replace("[:]", ":")
        for match in TOKEN.finditer(line):
            item = normalize(match.group())
            if item:
                found.setdefault(item, []).append(line_number)
    return found


def analyze(report):
    found = extract(report)
    catalog = {row.Indicator: row for row in summarize(observations()).itertuples()}
    results = []
    for (kind, value), lines in found.items():
        record = catalog.get(value)
        evidence = sorted(set(lines))
        results.append(
            {
                "Indicator": value,
                "Type": kind,
                "Mentions": len(lines),
                "Lines": ", ".join(map(str, evidence)),
                "Confidence": 50 + 30 * bool(record) + 10 * (len(evidence) > 1),
                "Source": "Synthetic June 2025" if record else "Report only",
                "Campaign": record.Campaign if record else "Unknown",
                "Severity": record.Severity if record else "Unknown",
                "Catalog sightings": record.Sightings if record else 0,
                "Last seen": record.Last_seen.isoformat() if record else "",
            }
        )
    return results


def exports(rows):
    return pd.DataFrame(rows).to_csv(index=False), json.dumps(rows, indent=2)

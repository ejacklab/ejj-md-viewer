"""Reproduce the browser bundles from pinned npm archives. Run from any directory."""
import base64
import hashlib
import io
from pathlib import Path
import tarfile
import urllib.request

ROOT = Path(__file__).resolve().parents[1] / "vendor"
PACKAGES = (
    ("markdown-it", "15.0.3", "+Az7Ojz3iRGu8KYMvJ6xVhvrxP3eE+vEtJX75Ow88XBpcQNV/0lGX5ZynIIBftREo4DC2jsveAMDaeltmm8QvQ==",
     {"dist/browser/markdown-it.esm.min.mjs": "markdown-it.mjs", "LICENSE": "markdown-it.LICENSE"}),
    ("mermaid", "12.4.1", "8uCLCSeow+N6CrNzAB54lbNFipC1DOPXZeOTeSlfvJaNUohg0A9eebmJNxs4Ik/OyEDqmF2thvyCzkwkmNnTtg==",
     {"dist/mermaid.min.js": "mermaid.min.js", "LICENSE": "mermaid.LICENSE", "THIRD_PARTY_NOTICES": "mermaid.NOTICES"}),
)


def install(name, version, integrity, files, archive):
    if base64.b64encode(hashlib.sha512(archive).digest()).decode() != integrity:
        raise ValueError(f"{name} {version} integrity check failed")
    with tarfile.open(fileobj=io.BytesIO(archive), mode="r:gz") as package:
        for source, destination in files.items():
            (ROOT / destination).write_bytes(package.extractfile(f"package/{source}").read())


if __name__ == "__main__":
    ROOT.mkdir(exist_ok=True)
    for name, version, integrity, files in PACKAGES:
        url = f"https://registry.npmjs.org/{name}/-/{name}-{version}.tgz"
        with urllib.request.urlopen(url, timeout=90) as response:
            install(name, version, integrity, files, response.read())

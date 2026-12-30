# /// script
# requires-python = ">=3.10"
# dependencies = ["cryptography>=43,<46"]
# ///
"""Turn the design export into one HTML page and encrypt it into site.enc.

site.enc layout: 16-byte salt, 12-byte IV, AES-256-GCM ciphertext.
"""
import base64
import os
import re
from pathlib import Path

from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.hashes import SHA256
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

ROOT = Path(__file__).resolve().parent
ITERATIONS = 600_000  # must match gate.html

password = os.environ["SITE_PASSWORD"]
[source] = ROOT.glob("*/Reading.dc.html")
text = source.read_text(encoding="utf-8")

title = re.search(r"<title>(.*?)</title>", text, re.S)[1]
template = re.search(r"<x-dc>(.*)</x-dc>", text, re.S)[1]
helmet = re.search(r"<helmet>(.*?)</helmet>", template, re.S)
body = template[helmet.end():]


def inline_image(match):
    data = base64.b64encode((source.parent / match[1]).read_bytes()).decode()
    return f'src="data:image/jpeg;base64,{data}"'


body = re.sub(r'src="\./(assets/[^"]+\.jpg)"', inline_image, body)
assert "./assets/" not in body, "an asset was not inlined"

# The export has no viewport tag and desktop-only gutters.
MOBILE = """<style>
@media (max-width: 600px) {
  section > div, footer { padding-left: 24px !important; padding-right: 24px !important; }
  section > div:has(> img) { min-height: 0 !important; aspect-ratio: 4 / 5; flex-basis: 100% !important; }
  section:first-of-type { min-height: 0 !important; }
  article { padding-left: 0 !important; padding-right: 0 !important; border-left: 0 !important; }
}
</style>"""

page = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<title>{title}</title>
{helmet[1].strip()}
{MOBILE}
</head>
<body>
{body.strip()}
</body>
</html>
"""

salt, iv = os.urandom(16), os.urandom(12)
key = PBKDF2HMAC(SHA256(), 32, salt, ITERATIONS).derive(password.encode())
(ROOT / "site.enc").write_bytes(salt + iv + AESGCM(key).encrypt(iv, page.encode(), None))
(ROOT / "index.html").write_text((ROOT / "gate.html").read_text(encoding="utf-8"), encoding="utf-8")
print("built index.html and site.enc")

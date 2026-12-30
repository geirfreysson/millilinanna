# millilinanna

Password-protected preview, served by GitHub Pages.

`site.enc` is the page, encrypted with AES-GCM; `index.html` asks for the
password and decrypts it in the browser. The unencrypted design is kept
locally and is not in this repo.

Rebuild after editing the design:

    SITE_PASSWORD='...' uv run build.py

then commit and push `index.html` and `site.enc`.

# Third-party notices
The shipped editor and terminal bundles include Milkdown Crepe, ProseMirror, CodeMirror, DOMPurify, marked, highlight.js, Mermaid, xterm.js and their dependencies. The AdOps worker uses PGlite, PostgreSQL WebAssembly and pgsql-ast-parser. The source build uses esbuild. Exact npm versions and integrity digests are in package-lock.json. The license inventory and texts accompany the assets in [THIRD_PARTY_LICENSES.txt](allsafe_ops/static/vendor/THIRD_PARTY_LICENSES.txt).

Installed Python distributions keep their license files. The application uses these components.

- FastAPI and Pydantic use the MIT license.
- Starlette and Uvicorn use the BSD license.
- Docker SDK for Python uses the Apache-2.0 license.
- Pillow uses the HPND license.
- cryptography uses the Apache-2.0 or BSD license.
- The application uses SQLite through CPython.

See requirements.txt for the runtime lock. Guest packages retain their upstream notices in /usr/share/doc. The Docker image uses the official Ubuntu image pinned by digest. Oracle VirtualBox and Guest Additions have separate licensing and installation terms.

The catalog identifies the original scenario assets and provenance. See the [upstream evaluation](docs/UPSTREAM_EVALUATION.md) for links to the nine projects. n8n is an optional product. Its distribution uses the Sustainable Use License and other applicable licenses. Telegram and Discord are external services.

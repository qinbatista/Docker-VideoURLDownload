# Dokcer-URLToVideo

- `app.py` owns the FastAPI API, public-URL validation, yt-dlp execution, temporary-file expiry, and result-file serving.
- `entrypoint.py` owns writable-volume setup, then drops the container process to the unprivileged `app` user.
- `Dockerfile` defines the fixed Linux runtime; `compose.yaml` is the local and server service contract.
- `.github/workflows/publish-image.yml` publishes AMD64/ARM64 API images to GHCR; the Pi's existing Watchtower consumes image updates for `api`.
- `Caddyfile` owns the base HTTPS profile. `compose.mypi.yaml` and `deploy/mypi/` own the Pi deployment. One container publishes TCP 7009 and keeps its API on loopback. Caddy owns TLS and certificate renewal inside the container.
- The service accepts only public HTTP(S) sources. It never accepts cookies, credentials, DRM bypasses, private-network targets, or unauthenticated submission requests by default.
- Temporary media uses the Docker-managed `video_url_download_data` volume. A job receipt removes that job after the client saves all files. Expiry handles jobs whose receipt never arrives.
- Done means the test image passes unit checks, the API health endpoint responds, and a public test video can be downloaded and acknowledged. Verify file bytes and removal of the acknowledged job's directory.
- For Docker host-loss recovery, follow `skills/docker-disaster-recovery/SKILL.md`; stage and verify Drive bundles before restoring runtime paths.
- Use the [project AI index](skills/ai-index/SKILL.md) for scoped navigation and Cache ownership.

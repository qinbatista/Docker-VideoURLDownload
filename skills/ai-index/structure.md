# Source structure

The FastAPI endpoints, public URL validation, extraction, and job lifecycle belong in [app.py](../../app.py). [entrypoint.py](../../entrypoint.py) sets up writable runtime paths and drops privileges. [compose.yaml](../../compose.yaml) owns service bindings and volumes. Keep runtime configuration separate from Python application behavior.

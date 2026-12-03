# Cache ownership

Cache/temp-* holds Workflow-registered build, test, staging, and verification support. Release each run through its owner after its consumer verifies the handoff. The 48-hour idle guard applies only to abandoned runs. There is no declared Cache/remote-* owner. Keep runtime Compose configuration and TLS secrets at the deployment owner, downloaded media in the Docker volume, and source in Git. The replaceable current.json is local and ignored.

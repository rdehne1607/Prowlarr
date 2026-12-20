The media-expansion profile in rdehne1607/homelab-helm supplies the private OAuth client credentials gateway and Kubernetes Secrets. Build with Dockerfile.homelab from this directory. The pinned upstream application binary runs as uid 1000.
The chart runs homelab/backup.py in a dedicated Python sidecar. Scheduled ZIP archives go to S3. Live data stays in PostgreSQL and /config on RBD.

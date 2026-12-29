#!/bin/sh
# Make the data volume writable, then run the application without root.
set -eu

if [ "$(id -u)" = "0" ]; then
    # Mounted volumes can arrive owned by root.
    chown -R opentrace:opentrace /data
    export HOME=/home/opentrace
    exec setpriv --reuid=opentrace --regid=opentrace --init-groups "$@"
fi

exec "$@"

#!/system/bin/sh
set -eu

engine=/data/adb/mi11-docker/engine-29-probe
jail="$engine/alpine-root"
shared="$engine/alpine-state"
mount_helper="$engine/mi11-mount-helper"

if [ "${1:-}" != private-mounts ]; then
    inherited=$(readlink /proc/self/ns/mnt)
    exec /system/bin/unshare -m /system/bin/sh "$0" private-mounts "$inherited"
fi

test "$#" -eq 2
test "$(readlink /proc/self/ns/mnt)" != "$2"
"$mount_helper" private-root
mkdir -p "$jail/run" "$jail/srv/docker" "$jail/opt/docker" "$shared/tmp"
"$mount_helper" bind "$jail" "$jail"
for path in proc sys dev; do
    mkdir -p "$jail/$path"
    "$mount_helper" rbind "/$path" "$jail/$path"
done
"$mount_helper" bind "$shared" "$jail/srv/docker"
"$mount_helper" bind "$engine/docker" "$jail/opt/docker"
/system/bin/mount -t tmpfs -o mode=0755 tmpfs "$jail/run"

exec "$engine/mi11-pivot-root" "$jail" /bin/sh -c '
    export PATH=/opt/docker:/usr/sbin:/usr/bin:/sbin:/bin HOME=/root TMPDIR=/srv/docker/tmp
    exec dockerd --config-file /srv/docker/daemon.json --host unix:///srv/docker/docker.sock \
        --data-root /srv/docker/fuse-data --exec-root /srv/docker/exec --pidfile /srv/docker/dockerd.pid \
        --storage-driver fuse-overlayfs
'

#!/bin/sh
set -eu

if [ "$#" -ne 2 ]; then
    printf 'Uso: %s ARQUIVO_ROM.zip NOVO_DIRETORIO\n' "$0" >&2
    exit 2
fi

rom=$1
output=$2
expected=bfedc4dcb113b8c64c4fb257880c8d4d6dee4aa317f607c77c305f40a3e938f7

test -f "$rom"
command -v payload-dumper-go >/dev/null
if command -v sha256sum >/dev/null; then
    checksum=$(sha256sum < "$rom")
else
    checksum=$(shasum -a 256 < "$rom")
fi
if [ "${checksum%% *}" != "$expected" ]; then
    printf '%s\n' 'O SHA-256 difere da build Evolution X de 14/09/2026.' >&2
    exit 1
fi

mkdir -- "$output"
payload-dumper-go -p boot,dtbo,vendor_boot,vendor_dlkm,vbmeta -o "$output" "$rom"
for partition in boot dtbo vendor_boot vendor_dlkm vbmeta; do
    test -s "$output/$partition.img"
done

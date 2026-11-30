#!/usr/bin/env python3
"""Assemble the reference boot images offline from the release and stock images."""

import argparse
import gzip
import hashlib
import io
from pathlib import Path
import shutil
import struct
import tempfile


STOCK = {
    "boot.img": "06e30061869fa657b7a1e2bd2e146255b34e7b84bfeb9769e662046b5c63fc14",
    "vendor_boot.img": "c54094956956db1beb274b25fc8f6d286a8f72435feee9a78fa4f4e74e4de52f",
    "vendor_dlkm.img": "f9de157edf3ea8892af311cac7d5cd3cf69949a98025b2c13d00c3d907295355",
}
EXPECTED = {
    "boot.img": "6170fdd6f253295ec9230d9f33e5b4b3e7919838e8d83b244ccb2d789f51ec83",
    "vendor_boot.img": "0c37424c56e790bc81070f2b202be412ba5c6c273ffe770f060746029a05fe85",
    "vendor_dlkm.img": "aecb59d07fd101435a7463e29a4fc34b59422ffaa1d3946a25500d5585cd37c6",
}
PAGE_SIZE = 4096


def verify_images(directory, checksums):
    for name, expected in checksums.items():
        path = directory / name
        with path.open("rb") as source:
            checksum = hashlib.file_digest(source, "sha256").hexdigest()
        if checksum != expected:
            raise ValueError(f"SHA-256 inesperado para {path}")


def align(size, boundary):
    return (size + boundary - 1) // boundary * boundary


def read_region(image, offset, size):
    image.seek(offset)
    data = image.read(size)
    if len(data) != size:
        raise ValueError("Imagem de boot truncada")
    return data


def vendor_ramdisk(stock, modules):
    archive = gzip.decompress(stock)
    output = io.BytesIO()
    offset = 0

    while True:
        header = archive[offset:offset + 110]
        if len(header) != 110 or header[:6] != b"070701":
            raise ValueError("Registro CPIO newc inválido")
        size = int(header[54:62], 16)
        name_size = int(header[94:102], 16)
        name_start = offset + 110
        name_end = name_start + name_size
        raw_name = archive[name_start:name_end]
        if not raw_name.endswith(b"\0"):
            raise ValueError("Nome CPIO inválido")
        name = raw_name[:-1].decode("utf-8")
        data_start = align(name_end, 4)
        data_end = data_start + size
        data = archive[data_start:data_end]
        if len(data) != size:
            raise ValueError(f"Registro CPIO truncado: {name}")
        offset = align(data_end, 4)

        if name.startswith("lib/modules/") and name.endswith(".ko"):
            data = (modules / Path(name).name).read_bytes()
            header = header[:54] + f"{len(data):08x}".encode() + header[62:]
        output.write(header)
        output.write(raw_name)
        output.write(b"\0" * (-output.tell() % 4))
        output.write(data)
        output.write(b"\0" * (-output.tell() % 4))

        if name == "TRAILER!!!":
            if any(archive[offset:]):
                raise ValueError("Dados inesperados após o final do CPIO")
            output.write(b"\0" * (-output.tell() % 512))
            break

    compressed = io.BytesIO()
    with gzip.GzipFile(fileobj=compressed, mode="wb", mtime=0, compresslevel=9) as stream:
        stream.write(output.getbuffer())
    return compressed.getvalue()


def write_regions(path, regions):
    with path.open("r+b") as image:
        for offset, data, expected_size in regions:
            if len(data) != expected_size:
                raise ValueError(f"Tamanho inesperado ao montar {path.name}")
            image.seek(offset)
            image.write(data)


def assemble(stock, package, stage):
    boot_path = stage / "boot.img"
    vendor_path = stage / "vendor_boot.img"
    for name, destination in (("boot", boot_path), ("vendor_boot", vendor_path)):
        with gzip.open(package / f"{name}-template.img.gz", "rb") as source:
            with destination.open("wb") as image:
                shutil.copyfileobj(source, image)

    with (stock / "boot.img").open("rb") as original, boot_path.open("rb") as image:
        original_kernel_size, ramdisk_size = struct.unpack("<II", read_region(original, 8, 8))
        kernel_size, expected_ramdisk_size = struct.unpack("<II", read_region(image, 8, 8))
        ramdisk = read_region(original, PAGE_SIZE + align(original_kernel_size, PAGE_SIZE), ramdisk_size)
    write_regions(boot_path, (
        (PAGE_SIZE, (package / "Image").read_bytes(), kernel_size),
        (PAGE_SIZE + align(kernel_size, PAGE_SIZE), ramdisk, expected_ramdisk_size),
    ))

    with (stock / "vendor_boot.img").open("rb") as original, vendor_path.open("rb") as image:
        stock_size, = struct.unpack("<I", read_region(original, 24, 4))
        stock_dtb_size, = struct.unpack("<I", read_region(original, 2100, 4))
        size, = struct.unpack("<I", read_region(image, 24, 4))
        dtb_size, = struct.unpack("<I", read_region(image, 2100, 4))
        stock_ramdisk = read_region(original, PAGE_SIZE, stock_size)
        dtb = read_region(original, PAGE_SIZE + align(stock_size, PAGE_SIZE), stock_dtb_size)
    write_regions(vendor_path, (
        (PAGE_SIZE, vendor_ramdisk(stock_ramdisk, package / "vendor-ramdisk-modules"), size),
        (PAGE_SIZE + align(size, PAGE_SIZE), dtb, dtb_size),
    ))
    shutil.copyfile(package / "vendor_dlkm.img", stage / "vendor_dlkm.img")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stock", type=Path, help="Pasta das imagens originais da ROM")
    parser.add_argument("package", type=Path, help="Pasta do pacote extraído da release")
    parser.add_argument("output", type=Path, help="Pasta nova para as imagens montadas")
    args = parser.parse_args()

    try:
        if args.output.exists():
            raise ValueError(f"A pasta de saída já existe: {args.output}")
        verify_images(args.stock, STOCK)
        with tempfile.TemporaryDirectory(dir=args.output.parent) as temporary:
            stage = Path(temporary) / "result"
            stage.mkdir()
            assemble(args.stock, args.package, stage)
            verify_images(stage, EXPECTED)
            (stage / "SHA256SUMS").write_text(
                "".join(f"{digest}  {name}\n" for name, digest in EXPECTED.items()),
                encoding="ascii",
            )
            stage.rename(args.output)
    except (OSError, ValueError) as error:
        parser.exit(1, f"{error}\n")

    print(f"Três imagens verificadas em {args.output}")


if __name__ == "__main__":
    main()

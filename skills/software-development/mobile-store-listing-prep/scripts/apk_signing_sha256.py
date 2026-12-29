#!/usr/bin/env python3
"""Print the SHA-256 fingerprint(s) of the signing certificate(s) in an APK.

Use for assetlinks.json (Android App Links). Modern APKs (Signature Scheme v2+)
have no META-INF/*.RSA file, so `unzip` shows no certificate. The certificate
lives in the APK Signing Block, just before the central directory.

Usage: python3 apk_signing_sha256.py <file.apk> [--der-out cert.der]

If `apksigner` (Android build-tools) is installed, prefer:
  apksigner verify --print-certs <file.apk>
"""
import hashlib
import struct
import sys

V2_ID = 0x7109871A
V3_ID = 0xF05368C0
MAGIC = b"APK Sig Block 42"


def signing_block(data: bytes) -> bytes:
    eocd = data.rfind(b"PK\x05\x06")
    if eocd < 0:
        raise SystemExit("not a zip/APK: end of central directory not found")
    cd_offset = struct.unpack("<I", data[eocd + 16:eocd + 20])[0]
    if data[cd_offset - 16:cd_offset] != MAGIC:
        raise SystemExit("no APK Signing Block before the central directory (unsigned or v1-only APK)")
    size = struct.unpack("<Q", data[cd_offset - 24:cd_offset - 16])[0]
    start = cd_offset - size - 8
    return data[start:cd_offset]


def pairs(block: bytes):
    pos, end = 8, len(block) - 24  # skip leading size, stop before trailing size + magic
    while pos < end:
        length = struct.unpack("<Q", block[pos:pos + 8])[0]
        pid = struct.unpack("<I", block[pos + 8:pos + 12])[0]
        yield pid, block[pos + 12:pos + 8 + length]
        pos += 8 + length


def first_length_prefixed(buf: bytes, off: int = 0):
    n = struct.unpack("<I", buf[off:off + 4])[0]
    return buf[off + 4:off + 4 + n], off + 4 + n


def signer_certificates(v2_value: bytes):
    signers, _ = first_length_prefixed(v2_value)           # sequence of signers
    signer, _ = first_length_prefixed(signers)             # first signer
    signed_data, _ = first_length_prefixed(signer)         # signed data
    _digests, off = first_length_prefixed(signed_data)     # skip digests
    certs, _ = first_length_prefixed(signed_data, off)     # certificates sequence
    off = 0
    while off < len(certs):
        der, off = first_length_prefixed(certs, off)
        yield der


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    data = open(sys.argv[1], "rb").read()
    block = signing_block(data)
    found = False
    for pid, value in pairs(block):
        if pid in (V2_ID, V3_ID):
            for i, der in enumerate(signer_certificates(value)):
                found = True
                print(f"signer {i} (scheme id {hex(pid)}) SHA-256: "
                      + ":".join(f"{b:02X}" for b in hashlib.sha256(der).digest()))
                if "--der-out" in sys.argv and i == 0:
                    open(sys.argv[sys.argv.index("--der-out") + 1], "wb").write(der)
            break
    if not found:
        raise SystemExit("no v2/v3 signature found in the APK Signing Block")


if __name__ == "__main__":
    main()

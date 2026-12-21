# SPDX-License-Identifier: Apache-2.0
"""Strict Ed25519 signature acceptance checks, run before the library verification. Standard library only.

The ``cryptography`` package (OpenSSL) accepts some Ed25519 inputs that RFC 8032 decoding rejects, and it
accepts signatures under small-order public keys or with a small-order R, which different implementations
treat differently (RFC 8032 section 8). Before ``Ed25519PublicKey.verify`` is called, these checks reject:

1. a public key A or signature that is not exactly 32 or 64 bytes;
2. S (the last 32 bytes of the signature, little-endian) >= L, L = 2**252 + 27742317777372353535851937790883648493
   (RFC 8032 section 5.1.7);
3. for A and for R (the first 32 bytes of the signature): an encoding whose y coordinate is >= p,
   p = 2**255 - 19, an encoding that is not a point on edwards25519, and a non-canonical encoding with
   x = 0 and the sign bit set (RFC 8032 section 5.1.3);
4. for A and for R: any of the eight points of order 1, 2, 4 or 8 (the encodings are compared with the sign
   bit cleared, so their non-canonical forms are covered too).

S = 0 is not rejected by itself: it is only a problem together with a small-order A or R, which rule 4 rejects.

The acceptance rules and the test vectors in tests/vectors/ed25519_strict_vectors.json follow the strict
Ed25519 rules published by B.T (@taheri-h) in prokura-network/prokura-verify
(fixtures/ed25519-strict-vectors.json and docs/nachweis-format.md section 3.5, Apache-2.0).
"""
from __future__ import annotations

from typing import Optional

P = 2 ** 255 - 19
L = 2 ** 252 + 27742317777372353535851937790883648493
_D = (-121665 * pow(121666, P - 2, P)) % P
_SQRT_M1 = pow(2, (P - 1) // 4, P)

# The eight small-order points of edwards25519, compressed, with the sign bit cleared.
SMALL_ORDER_Y = frozenset({
    1,                                                                    # identity (order 1)
    P - 1,                                                                # order 2
    0,                                                                    # order 4 (both signs)
    0x05FC536D880238B13933C6D305ACDFD5F098EFF289F4C345B027B2C28F95E826,     # order 8 (both signs)
    0x7A03AC9277FDC74EC6CC392CFA53202A0F67100D760B3CBA4FD84D3D706A17C7,       # order 8 (both signs)
})


def _decode_point(enc: bytes) -> Optional[tuple]:
    """(x, y) of a canonically encoded point, or None when the encoding is not a canonical curve point."""
    n = int.from_bytes(enc, "little")
    sign = n >> 255
    y = n & ((1 << 255) - 1)
    if y >= P:
        return None
    y2 = y * y % P
    u = (y2 - 1) % P
    v = (_D * y2 + 1) % P
    # candidate x = (u/v) ** ((p + 3) / 8), RFC 8032 section 5.1.3
    x = u * pow(v, P - 2, P) % P
    x = pow(x, (P + 3) // 8, P)
    if (v * x * x - u) % P != 0:
        x = x * _SQRT_M1 % P
        if (v * x * x - u) % P != 0:
            return None
    if x == 0 and sign == 1:
        return None
    if x & 1 != sign:
        x = P - x
    return x, y


def point_problem(enc: bytes) -> Optional[str]:
    """None when enc is a canonical encoding of a point that is not small-order, else a short reason."""
    if len(enc) != 32:
        return "not 32 bytes"
    y = int.from_bytes(enc, "little") & ((1 << 255) - 1)
    if y in SMALL_ORDER_Y:
        return "small-order point"
    if _decode_point(enc) is None:
        return "non-canonical or invalid point encoding"
    return None


def strict_problem(public_key: bytes, signature: bytes) -> Optional[str]:
    """None when (public_key, signature) passes the strict acceptance rules, else a short reason."""
    if len(public_key) != 32:
        return "public key is not 32 bytes"
    if len(signature) != 64:
        return "signature is not 64 bytes"
    if int.from_bytes(signature[32:], "little") >= L:
        return "non-canonical S (S >= L)"
    why = point_problem(public_key)
    if why:
        return "public key A: " + why
    why = point_problem(signature[:32])
    if why:
        return "signature R: " + why
    return None

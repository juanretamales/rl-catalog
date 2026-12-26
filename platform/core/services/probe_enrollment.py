"""
Servicios de dominio para Enrollment automático y rotación de llaves Ed25519
de agentes RL Probe (Fase A).

Implementa:
- Generación de tokens efímeros de un solo uso (`rlp_enroll_...`) almacenando
  únicamente su hash SHA-256 en base de datos.
- Consumo atómico con `transaction.atomic()` + `select_for_update()`.
- Carga del par Ed25519 de RL Catalog desde configuración/entorno
  (con fallback determinístico en desarrollo/tests).
- Verificación de firmas Ed25519 compatible con `rl-probe/internal/auth/signature.go`.
- Operaciones de `enroll_probe`, `rotate_probe_key` y `get_platform_keyring`.
"""

from __future__ import annotations

import base64
import binascii
from datetime import timedelta
import hashlib
import os
import secrets
import time
from typing import Any

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import (
    Ed25519PrivateKey,
    Ed25519PublicKey,
)
from django.conf import settings
from django.db import transaction
from django.utils import timezone
from django.utils.text import slugify

from core.models import RLProbeNode, ProbeEnrollmentToken

ENROLLMENT_TOKEN_PREFIX = "rlp_enroll_"
DEFAULT_ENROLLMENT_TTL_MINUTES = 10
DEFAULT_KEY_TTL_DAYS = 90
MAX_TIMESTAMP_SKEW_SECONDS = 300


class EnrollmentError(Exception):
    """Error controlado en emisión, consumo o validación de enrollment."""

    def __init__(self, message: str, *, status_code: int = 401, code: str = "enrollment_error"):
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.code = code


class ProbeAuthError(Exception):
    """Error controlado en autenticación Ed25519 de un Probe."""

    def __init__(self, message: str, *, status_code: int = 401, code: str = "probe_auth_error"):
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.code = code


def hash_enrollment_token(raw_token: str) -> str:
    """Retorna el digest SHA-256 hexadecimal de un token de enrollment."""
    return hashlib.sha256(raw_token.encode("utf-8")).hexdigest()


def generate_enrollment_token(
    *,
    created_by=None,
    label: str = "",
    ttl_minutes: int = DEFAULT_ENROLLMENT_TTL_MINUTES,
) -> tuple[ProbeEnrollmentToken, str]:
    """
    Genera un token efímero de 256 bits (`rlp_enroll_<64-hex>`) y persiste
    únicamente su hash SHA-256 en `ProbeEnrollmentToken`.
    """
    raw_token = f"{ENROLLMENT_TOKEN_PREFIX}{secrets.token_hex(32)}"
    token_hash = hash_enrollment_token(raw_token)
    expires_at = timezone.now() + timedelta(minutes=ttl_minutes)

    token_obj = ProbeEnrollmentToken.objects.create(
        token_hash=token_hash,
        label=(label or "").strip()[:255],
        expires_at=expires_at,
        created_by=created_by,
    )
    return token_obj, raw_token


def consume_enrollment_token(
    raw_token: str,
    *,
    node: RLProbeNode | None = None,
) -> ProbeEnrollmentToken:
    """
    Consume atómicamente un token de enrollment usando `select_for_update()`.
    Rechaza tokens inválidos, expirados, revocados o ya utilizados.
    """
    if not raw_token or not raw_token.startswith(ENROLLMENT_TOKEN_PREFIX):
        raise EnrollmentError(
            "Token de enrollment inválido.",
            status_code=401,
            code="invalid_token",
        )

    token_hash = hash_enrollment_token(raw_token)

    with transaction.atomic():
        token_obj = (
            ProbeEnrollmentToken.objects.select_for_update()
            .filter(token_hash=token_hash)
            .first()
        )
        if token_obj is None:
            raise EnrollmentError(
                "Token de enrollment no encontrado.",
                status_code=401,
                code="invalid_token",
            )
        if token_obj.revoked_at is not None:
            raise EnrollmentError(
                "Token de enrollment revocado.",
                status_code=401,
                code="token_revoked",
            )
        if token_obj.used_at is not None:
            raise EnrollmentError(
                "Token de enrollment ya fue utilizado.",
                status_code=401,
                code="token_used",
            )
        if token_obj.expires_at <= timezone.now():
            raise EnrollmentError(
                "Token de enrollment expirado.",
                status_code=401,
                code="token_expired",
            )

        token_obj.used_at = timezone.now()
        update_fields = ["used_at"]
        if node is not None:
            token_obj.enrolled_node = node
            update_fields.append("enrolled_node")
        token_obj.save(update_fields=update_fields)
        return token_obj


def get_platform_ed25519_keypair() -> tuple[Ed25519PrivateKey, str, str]:
    """
    Carga la llave privada Ed25519 de RL Catalog desde
    `settings.RL_PLATFORM_ED25519_PRIVATE_KEY` o variable de entorno
    `RL_PLATFORM_ED25519_PRIVATE_KEY` (hex de 32 o 64 bytes, o PEM).

    Si no está configurada, usa un fallback determinístico derivado de
    `SECRET_KEY` para entornos de desarrollo y pruebas.
    Retorna `(private_key, public_key_hex, key_id)`.
    """
    raw_cfg = (
        getattr(settings, "RL_PLATFORM_ED25519_PRIVATE_KEY", None)
        or os.environ.get("RL_PLATFORM_ED25519_PRIVATE_KEY", "")
    )
    raw_cfg = raw_cfg.strip() if isinstance(raw_cfg, str) else ""

    if not raw_cfg:
        seed = hashlib.sha256(
            f"platform-ed25519-dev:{settings.SECRET_KEY}".encode("utf-8")
        ).digest()
        private_key = Ed25519PrivateKey.from_private_bytes(seed)
    elif raw_cfg.startswith("-----BEGIN"):
        loaded = serialization.load_pem_private_key(raw_cfg.encode("utf-8"), password=None)
        if not isinstance(loaded, Ed25519PrivateKey):
            raise ValueError("RL_PLATFORM_ED25519_PRIVATE_KEY PEM must be Ed25519.")
        private_key = loaded
    else:
        key_bytes = bytes.fromhex(raw_cfg)
        if len(key_bytes) == 64:
            key_bytes = key_bytes[:32]
        if len(key_bytes) != 32:
            raise ValueError(
                "RL_PLATFORM_ED25519_PRIVATE_KEY hex must represent 32 or 64 bytes."
            )
        private_key = Ed25519PrivateKey.from_private_bytes(key_bytes)

    pub_bytes = private_key.public_key().public_bytes(
        encoding=serialization.Encoding.Raw,
        format=serialization.PublicFormat.Raw,
    )
    pub_hex = pub_bytes.hex()
    key_id = f"rl-ed25519-{hashlib.sha256(pub_bytes).hexdigest()[:12]}"
    return private_key, pub_hex, key_id


def parse_ed25519_public_key(key_str: str) -> tuple[Ed25519PublicKey, str]:
    """
    Valida y normaliza una clave pública Ed25519 (hex 64 chars, base64 o PEM).
    Retorna `(Ed25519PublicKey, normalized_hex)`.
    """
    cleaned = (key_str or "").strip()
    if not cleaned:
        raise EnrollmentError(
            "La clave pública Ed25519 es obligatoria.",
            status_code=400,
            code="missing_public_key",
        )

    try:
        if cleaned.startswith("-----BEGIN"):
            loaded = serialization.load_pem_public_key(cleaned.encode("utf-8"))
            if not isinstance(loaded, Ed25519PublicKey):
                raise ValueError("Not an Ed25519 public key")
            raw_bytes = loaded.public_bytes(
                encoding=serialization.Encoding.Raw,
                format=serialization.PublicFormat.Raw,
            )
            return loaded, raw_bytes.hex()

        # Try hex first (64 chars -> 32 bytes)
        try:
            raw_bytes = bytes.fromhex(cleaned)
        except ValueError:
            raw_bytes = base64.b64decode(cleaned, validate=True)

        if len(raw_bytes) != 32:
            raise ValueError("Ed25519 public key must be exactly 32 bytes.")

        pub_key = Ed25519PublicKey.from_public_bytes(raw_bytes)
        return pub_key, raw_bytes.hex()
    except (ValueError, binascii.Error) as exc:
        raise EnrollmentError(
            "Clave pública Ed25519 inválida.",
            status_code=400,
            code="invalid_public_key",
        ) from exc


def build_canonical_string(
    method: str,
    path: str,
    timestamp: int | str,
    nonce: str,
    body_bytes: bytes,
) -> str:
    """
    Construye la cadena canónica exacta esperada por `rl-probe`:
    `method + path + timestamp + nonce + sha256(body_bytes)`
    """
    body_hash = hashlib.sha256(body_bytes).hexdigest()
    return f"{method.upper()}{path}{timestamp}{nonce}{body_hash}"


def verify_probe_ed25519_request(
    request,
    *,
    max_skew_seconds: int = MAX_TIMESTAMP_SKEW_SECONDS,
) -> RLProbeNode:
    """
    Autentica una solicitud HTTP entrante firmada por un Probe con Ed25519.
    Verifica headers (`X-RL-Probe-Id`, `X-RL-Timestamp`,
    `X-RL-Nonce`, `X-RL-Signature`), estado de llave (`ACTIVE` o
    `GRACE`) y firma criptográfica Ed25519.
    """
    probe_id = (request.headers.get("X-RL-Probe-Id") or "").strip()
    raw_timestamp = (request.headers.get("X-RL-Timestamp") or "").strip()
    nonce = (request.headers.get("X-RL-Nonce") or "").strip()
    signature_header = (request.headers.get("X-RL-Signature") or "").strip()

    if not probe_id or not raw_timestamp or not nonce or not signature_header:
        raise ProbeAuthError(
            "Faltan headers de autenticación Ed25519 del Probe.",
            status_code=401,
            code="missing_probe_headers",
        )

    try:
        timestamp = int(raw_timestamp)
    except ValueError as exc:
        raise ProbeAuthError(
            "X-RL-Timestamp inválido.",
            status_code=401,
            code="invalid_timestamp",
        ) from exc

    now_ts = int(time.time())
    if abs(now_ts - timestamp) > max_skew_seconds:
        raise ProbeAuthError(
            "X-RL-Timestamp fuera de ventana permitida.",
            status_code=401,
            code="timestamp_expired",
        )

    prefix = "ed25519="
    if not signature_header.startswith(prefix):
        raise ProbeAuthError(
            "Formato de X-RL-Signature inválido (se espera ed25519=<hex>).",
            status_code=401,
            code="invalid_signature_format",
        )

    sig_hex = signature_header[len(prefix):]
    try:
        sig_bytes = bytes.fromhex(sig_hex)
    except ValueError as exc:
        raise ProbeAuthError(
            "Firma Ed25519 hexadecimal inválida.",
            status_code=401,
            code="invalid_signature_hex",
        ) from exc

    node = RLProbeNode.objects.filter(probe_id=probe_id).first()
    if node is None:
        raise ProbeAuthError(
            "Probe no registrado.",
            status_code=401,
            code="probe_not_found",
        )

    if node.auth_mode != RLProbeNode.AuthMode.ED25519 or not node.probe_public_key:
        raise ProbeAuthError(
            "El Probe no está enrolado con Ed25519.",
            status_code=401,
            code="probe_not_ed25519",
        )

    if node.key_status not in (
        RLProbeNode.KeyStatus.ACTIVE,
        RLProbeNode.KeyStatus.GRACE,
    ):
        raise ProbeAuthError(
            f"Llave del Probe en estado no permitido ({node.key_status}).",
            status_code=403,
            code="key_status_rejected",
        )

    try:
        pub_key, _ = parse_ed25519_public_key(node.probe_public_key)
    except EnrollmentError as exc:
        raise ProbeAuthError(
            "Clave pública almacenada del Probe es inválida.",
            status_code=401,
            code="invalid_stored_key",
        ) from exc

    canonical = build_canonical_string(
        method=request.method,
        path=request.path,
        timestamp=timestamp,
        nonce=nonce,
        body_bytes=request.body or b"",
    )

    try:
        pub_key.verify(sig_bytes, canonical.encode("utf-8"))
    except InvalidSignature as exc:
        raise ProbeAuthError(
            "Firma Ed25519 inválida.",
            status_code=401,
            code="invalid_signature",
        ) from exc

    node.last_seen_at = timezone.now()
    node.save(update_fields=["last_seen_at"])
    return node


def _build_unique_node_code(probe_id: str, preferred_code: str = "") -> str:
    base = slugify(preferred_code or probe_id)[:90] or "probe"
    candidate = base
    suffix = 1
    while RLProbeNode.objects.filter(code=candidate).exists():
        candidate = f"{base[:84]}-{suffix}"
        suffix += 1
    return candidate


def enroll_probe(
    raw_token: str,
    *,
    probe_id: str,
    probe_public_key: str,
    base_url: str = "",
    probe_version: str = "",
    name: str = "",
    code: str = "",
    ttl_days: int = DEFAULT_KEY_TTL_DAYS,
) -> dict[str, Any]:
    """
    Ejecuta el enrollment atómico de un RL Probe:
    1. Valida clave pública Ed25519 y `probe_id`.
    2. Consume atómicamente el token de enrollment.
    3. Crea o vincula el `RLProbeNode` en modo `ED25519`.
    4. Retorna los datos de identidad y la clave pública de RL Catalog.
    """
    clean_probe_id = (probe_id or "").strip()
    if not clean_probe_id:
        raise EnrollmentError(
            "El campo probe_id es obligatorio.",
            status_code=400,
            code="missing_probe_id",
        )

    _, normalized_pub_hex = parse_ed25519_public_key(probe_public_key)
    _, platform_pub_hex, platform_key_id = get_platform_ed25519_keypair()
    now = timezone.now()
    key_expires_at = now + timedelta(days=ttl_days)

    with transaction.atomic():
        token_obj = consume_enrollment_token(raw_token)

        node = RLProbeNode.objects.filter(probe_id=clean_probe_id).first()
        if node is None and code:
            node = RLProbeNode.objects.filter(code=slugify(code)).first()

        clean_base_url = (base_url or "").strip()
        if node is None:
            node_code = _build_unique_node_code(clean_probe_id, code)
            node = RLProbeNode.objects.create(
                code=node_code,
                name=(name or clean_probe_id).strip()[:255],
                base_url=clean_base_url or f"https://{node_code}.local",
                probe_id=clean_probe_id,
                key_id=platform_key_id,
                status=RLProbeNode.Status.ACTIVE,
                auth_mode=RLProbeNode.AuthMode.ED25519,
                probe_public_key=normalized_pub_hex,
                key_status=RLProbeNode.KeyStatus.ACTIVE,
                key_expires_at=key_expires_at,
                last_seen_at=now,
                probe_version=(probe_version or "").strip()[:50],
                created_by=token_obj.created_by,
            )
        else:
            if clean_base_url:
                node.base_url = clean_base_url
            if name:
                node.name = name.strip()[:255]
            node.probe_id = clean_probe_id
            node.key_id = platform_key_id
            node.status = RLProbeNode.Status.ACTIVE
            node.auth_mode = RLProbeNode.AuthMode.ED25519
            node.probe_public_key = normalized_pub_hex
            node.key_status = RLProbeNode.KeyStatus.ACTIVE
            node.key_expires_at = key_expires_at
            node.last_seen_at = now
            if probe_version:
                node.probe_version = probe_version.strip()[:50]
            node.save()

        token_obj.enrolled_node = node
        token_obj.save(update_fields=["enrolled_node"])

    return {
        "probe_code": node.code,
        "probe_id": node.probe_id,
        "key_id": platform_key_id,
        "rl_public_key": platform_pub_hex,
        "auth_mode": node.auth_mode,
        "key_status": node.key_status,
        "expires_at": node.key_expires_at,
    }


def rotate_probe_key(
    node: RLProbeNode,
    *,
    new_probe_public_key: str,
    probe_version: str = "",
    ttl_days: int = DEFAULT_KEY_TTL_DAYS,
) -> dict[str, Any]:
    """
    Rota la clave pública Ed25519 de un Probe autenticado (`ACTIVE` o `GRACE`)
    y retorna la llave activa de RL Catalog.
    """
    _, normalized_pub_hex = parse_ed25519_public_key(new_probe_public_key)
    _, platform_pub_hex, platform_key_id = get_platform_ed25519_keypair()

    now = timezone.now()
    node.probe_public_key = normalized_pub_hex
    node.key_id = platform_key_id
    node.key_status = RLProbeNode.KeyStatus.ACTIVE
    node.key_expires_at = now + timedelta(days=ttl_days)
    node.last_seen_at = now
    if probe_version:
        node.probe_version = probe_version.strip()[:50]
    node.save()

    return {
        "key_id": platform_key_id,
        "rl_public_key": platform_pub_hex,
        "key_status": node.key_status,
        "expires_at": node.key_expires_at,
    }


def get_platform_keyring(node: RLProbeNode) -> dict[str, Any]:
    """
    Retorna el keyring vigente de RL Catalog para sincronización
    en caliente por parte de un Probe autenticado.
    """
    _, platform_pub_hex, platform_key_id = get_platform_ed25519_keypair()
    expires_at = node.key_expires_at or (
        timezone.now() + timedelta(days=DEFAULT_KEY_TTL_DAYS)
    )
    return {
        "keys": [
            {
                "key_id": platform_key_id,
                "public_key": platform_pub_hex,
                "status": "ACTIVE",
                "expires_at": expires_at,
            }
        ]
    }

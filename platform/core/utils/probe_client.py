from datetime import datetime
import hashlib
import hmac
import json
import re
import time
import uuid

import requests
from django.conf import settings

from core.models import RLProbeNode


TARGET_PATTERN = re.compile(r"^[A-Za-z0-9._-]+$")
DATE_PATTERN = re.compile(r"^\d{8}$")


class ProbeClientError(Exception):
    """Excepción lanzada por errores de comunicación o configuración con el Probe."""


def validate_probe_target(target: str) -> str:
    """Valida que el target sea un identificador seguro sin path traversal ni query injection."""
    if not isinstance(target, str):
        raise ProbeClientError("Target inválido: debe ser una cadena de texto.")
    cleaned = target.strip()
    if not cleaned or ".." in cleaned or not TARGET_PATTERN.match(cleaned):
        raise ProbeClientError(
            f"Target inválido '{target}': solo se permiten caracteres alfanuméricos, '.', '_' y '-'."
        )
    return cleaned


def validate_probe_date(date: str | None) -> str | None:
    """Valida que la fecha opcional cumpla estrictamente YYYYMMDD y sea una fecha real."""
    if date is None or date == "":
        return None
    if not isinstance(date, str) or not DATE_PATTERN.match(date):
        raise ProbeClientError(
            f"Fecha inválida '{date}': el formato obligatorio es YYYYMMDD (8 dígitos)."
        )
    try:
        datetime.strptime(date, "%Y%m%d")
    except ValueError as exc:
        raise ProbeClientError(f"Fecha calendario inválida '{date}'.") from exc
    return date


def extract_probe_users(response: dict) -> list:
    """Extrae la lista de usuarios desde la respuesta canónica de /v1/users o variantes legacy."""
    if not isinstance(response, dict):
        return []
    users = response.get("users")
    if isinstance(users, list):
        return users
    data = response.get("data")
    if isinstance(data, dict) and isinstance(data.get("users"), list):
        return data["users"]
    results = response.get("results")
    if isinstance(results, dict) and isinstance(results.get("users"), list):
        return results["users"]
    return []


def _extract_error_message(response: requests.Response) -> str:
    try:
        payload = response.json()
        if isinstance(payload, dict):
            return (
                payload.get("error")
                or payload.get("message")
                or payload.get("Message")
                or response.text
            )
    except ValueError:
        pass
    return response.text


class ProbeClient:
    """
    Cliente oficial para interactuar con la API V1 de RL Probe.
    Valida parámetros en el plano de control y firma criptográficamente cada solicitud (HMAC-SHA256).
    """

    def __init__(self, node_code: str):
        try:
            self.node = RLProbeNode.objects.get(
                code=node_code, status=RLProbeNode.Status.ACTIVE
            )
        except RLProbeNode.DoesNotExist:
            raise ProbeClientError(
                f"Active RLProbeNode with code '{node_code}' not found."
            )

        self.secret = getattr(settings, "RL_PROBE_SECRETS", {}).get(self.node.probe_id)
        if not self.secret:
            raise ProbeClientError(
                f"Secret for probe_id '{self.node.probe_id}' not configured in environment."
            )

    def sign_request(self, method: str, path: str, body_bytes: bytes) -> dict:
        timestamp = int(time.time())
        nonce = str(uuid.uuid4())
        body_hash = hashlib.sha256(body_bytes).hexdigest()

        # Formato canónico: method + path + timestamp + nonce + body_hash sin saltos de línea
        canonical_str = f"{method}{path}{timestamp}{nonce}{body_hash}"

        signature = hmac.new(
            self.secret.encode("utf-8"),
            canonical_str.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()

        return {
            "X-RL-Probe-ID": self.node.probe_id,
            "X-RL-Key-ID": self.node.key_id,
            "X-RL-Timestamp": str(timestamp),
            "X-RL-Nonce": nonce,
            "X-RL-Signature": f"sha256={signature}",
            "Content-Type": "application/json",
        }

    def _post_json(self, path: str, payload: dict, timeout: int = 30) -> dict:
        base_url = self.node.base_url.rstrip("/")
        url = f"{base_url}{path}"
        body_bytes = json.dumps(payload).encode("utf-8")
        headers = self.sign_request("POST", path, body_bytes)

        try:
            response = requests.post(url, data=body_bytes, headers=headers, timeout=timeout)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            err_msg = str(e)
            if e.response is not None and e.response.content:
                err_msg = _extract_error_message(e.response)
                raise ProbeClientError(
                    f"HTTP Error {e.response.status_code}: {err_msg}"
                ) from e
            raise ProbeClientError(f"Connection Error: {err_msg}") from e

    def query(self, target: str, resources: list, scope: dict = None) -> dict:
        """
        Ejecuta una consulta declarativa contra el Probe.
        Si `resources` solicita exclusivamente `['users']`, enruta al endpoint oficial `POST /v1/users`.
        """
        safe_target = validate_probe_target(target)
        if resources == ["users"]:
            return self.get_users(target=safe_target, scope=scope)

        payload = {
            "target": safe_target,
            "resources": resources,
        }
        if scope:
            payload["scope"] = scope

        return self._post_json("/v1/query", payload, timeout=30)

    def get_users(self, target: str, scope: dict = None) -> dict:
        """Consulta los usuarios de base de datos en `POST /v1/users`."""
        safe_target = validate_probe_target(target)
        payload = {
            "target": safe_target,
            "resources": ["users"],
        }
        if scope:
            payload["scope"] = scope
        return self._post_json("/v1/users", payload, timeout=30)

    def get_targets(self) -> dict:
        """Obtiene la lista de targets configurados y visibles en el Probe."""
        base_url = self.node.base_url.rstrip("/")
        path = "/v1/targets"
        url = f"{base_url}{path}"

        headers = self.sign_request("GET", path, b"")

        try:
            response = requests.get(url, headers=headers, timeout=10)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            err_msg = str(e)
            if e.response is not None and e.response.content:
                err_msg = _extract_error_message(e.response)
                raise ProbeClientError(
                    f"HTTP Error {e.response.status_code}: {err_msg}"
                ) from e
            raise ProbeClientError(f"Connection Error: {err_msg}") from e

    def get_target_metrics(self, target: str, date: str | None = None) -> dict:
        """Obtiene métricas de monitoreo de un target (`GET /v1/targets/{target}/metrics`) validando `target` y `date` (YYYYMMDD)."""
        safe_target = validate_probe_target(target)
        safe_date = validate_probe_date(date)

        base_url = self.node.base_url.rstrip("/")
        path = f"/v1/targets/{safe_target}/metrics"
        url = f"{base_url}{path}"
        if safe_date:
            url += f"?date={safe_date}"

        headers = self.sign_request("GET", path, b"")

        try:
            response = requests.get(url, headers=headers, timeout=10)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            err_msg = str(e)
            if e.response is not None and e.response.content:
                err_msg = _extract_error_message(e.response)
                raise ProbeClientError(
                    f"HTTP Error {e.response.status_code}: {err_msg}"
                ) from e
            raise ProbeClientError(f"Connection Error: {err_msg}") from e

    def get_metrics(self, target: str, date: str = None) -> dict:
        """Alias compatible hacia `get_target_metrics`."""
        return self.get_target_metrics(target=target, date=date)

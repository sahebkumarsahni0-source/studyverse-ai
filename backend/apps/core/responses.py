"""Standard API response envelope helpers."""
from __future__ import annotations

from typing import Any
from rest_framework.response import Response


def api_response(
    data: Any = None,
    *,
    success: bool = True,
    error: dict[str, Any] | None = None,
    meta: dict[str, Any] | None = None,
    status: int = 200,
) -> Response:
    return Response(
        {
            "success": success,
            "data": data,
            "error": error,
            "meta": meta or {},
        },
        status=status,
    )

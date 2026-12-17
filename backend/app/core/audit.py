from __future__ import annotations

import logging
from datetime import datetime, timezone, timedelta
from typing import Any, Dict, List, Optional

IST = timezone(timedelta(hours=5, minutes=30))
logger = logging.getLogger("nextgen.audit")


class AuditLogger:
    def __init__(self) -> None:
        self._records: List[Dict[str, Any]] = []

    def record(
        self,
        action: str,
        resource: str,
        user_id: Optional[str] = None,
        ip_address: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        entry = {
            "timestamp": datetime.now(IST).isoformat(),
            "user_id": user_id,
            "action": action,
            "resource": resource,
            "ip_address": ip_address,
            "metadata": metadata or {},
        }
        self._records.append(entry)
        if len(self._records) > 1000:
            self._records = self._records[-1000:]
        logger.info("AUDIT %s %s user=%s", action, resource, user_id or "anonymous")
        return entry

    def recent(self, limit: int = 50) -> List[Dict[str, Any]]:
        return list(reversed(self._records[-limit:]))


audit_logger = AuditLogger()

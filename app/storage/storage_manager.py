#!/usr/bin/env python3
# storage_manager.py

import logging

from ..config_service import cfg
from .backends import EmailBackend, GDriveBackend

logger = logging.getLogger(__name__)

_REGISTRY = {b.name: b for b in (GDriveBackend, EmailBackend)}


def register_backend(backend_cls):
    """Lets the Pro edition add extra destinations (scp/dropbox/onedrive)
    to this shared registry without this module knowing about them."""
    _REGISTRY[backend_cls.name] = backend_cls


class StorageManager:
    """Resolves STORAGE_DESTINATIONS into backend instances.

    In the core edition every configured destination runs — there's no
    paywall here. The Pro edition passes `multi_destination_check` (its
    `gate.require_pro(...)` logic) to cap simultaneous destinations to one
    on a free license, without this module needing to know about licensing."""

    def __init__(self, multi_destination_check=None):
        self._multi_destination_check = multi_destination_check

    def active_backends(self):
        raw = [d.strip().lower() for d in (cfg.storage_destinations or 'gdrive').split(',')
               if d.strip()]

        names = []
        for name in raw:
            if name not in _REGISTRY:
                logger.warning(f"Unknown storage destination '{name}' — valid options: "
                               f"{', '.join(_REGISTRY)}. Skipping it.")
            elif name in names:
                logger.warning(f"Duplicate storage destination '{name}' ignored.")
            else:
                names.append(name)

        if not names:
            logger.warning("No valid STORAGE_DESTINATIONS configured — defaulting to 'gdrive'.")
            names = ['gdrive']

        if len(names) > 1 and self._multi_destination_check:
            names = self._multi_destination_check(names)

        return [_REGISTRY[name]() for name in names]

    def upload(self, file_path):
        """Uploads to every active destination. Returns [(backend_name, status), ...]."""
        results = []
        for backend in self.active_backends():
            status = backend.upload(file_path)
            results.append((backend.name, status))
        return results


storage_mgr = StorageManager()

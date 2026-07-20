#!/usr/bin/env python3
# compress_service.py

import logging
import tarfile
import zipfile
from datetime import datetime
from pathlib import Path
from typing import Optional

from .config_service import cfg

logger = logging.getLogger(__name__)

ZIP_COMPRESSION_FORMAT = 'zip'
TAR_COMPRESSION_PREFIX = 'tar'


class CompressService:
    def __init__(self):
        self.compression_format = cfg.compression_format

    def refresh_config(self):
        """Re-reads the setting this singleton cached at construction time —
        called after the UI settings dialog saves changes to .env, so a
        process restart isn't needed for it to take effect."""
        self.compression_format = cfg.compression_format

    def compress_item(self, item_path: Path, output_dir: Path) -> Optional[Path]:
        if not item_path.exists():
            logger.error(f"Compression source not found: {item_path}")
            return None

        output_dir.mkdir(parents=True, exist_ok=True)

        try:
            item_name = item_path.name
            if not item_name.endswith('.sql'):
                item_name = f"{item_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            output_file = None

            if self.compression_format == ZIP_COMPRESSION_FORMAT:
                output_file = _create_zip(item_path, output_dir, item_name)

            elif self.compression_format.startswith(TAR_COMPRESSION_PREFIX):
                output_file = _create_tar(item_path, output_dir, item_name)

            if output_file is not None:
                logger.info(f"Compression complete: {output_file.name}")
                return output_file
            else:
                logger.error(f"Unsupported format: {self.compression_format}")
                return output_file

        except Exception as e:
            logger.error(f"Failed to compress {item_path}: {e}", exc_info=True)
            return None


def _create_zip(item_path: Path, output_dir: Path, item_name: str) -> Path:
    output_file = output_dir / f"{item_name}.zip"
    with zipfile.ZipFile(output_file, 'w', zipfile.ZIP_DEFLATED) as zipf:
        if item_path.is_file():
            zipf.write(item_path, item_path.name)
        else:
            for file_path in item_path.rglob('*'):
                if file_path.is_file():
                    zipf.write(file_path, file_path.relative_to(item_path.parent))

    logger.info(f"Zip created: {output_file.name}")
    return output_file


def _create_tar(item_path: Path, output_dir: Path, item_name: str) -> Path:
    output_file = output_dir / f"{item_name}.tar.gz"

    with tarfile.open(output_file, "w:gz") as tar:
        tar.add(item_path, arcname=item_path.name)

    logger.info(f"Tar archive created: {output_file.name}")
    return output_file


arc = CompressService()

"""Where OBS's files are, in either layout, so every script runs unchanged in both.

- Inside REVELLE's repository: this folder is `obs/scripts/`; the vocabulary is `reference/taxonomy/` and the
  reader `app/models/vocabulary.py`.
- In the public repository (openbeautystandard/obs): this folder is `scripts/`; the vocabulary is
  `vocabulary/` and the reader `reader/vocabulary.py`. The files are byte-identical copies, so the ontology
  version (a hash of them) is the same in both places.

    from obs_paths import OBS, VOCAB, READER, voc
SPDX-License-Identifier: Apache-2.0
"""
from __future__ import annotations

import sys
from pathlib import Path

OBS = Path(__file__).resolve().parents[1]          # REVELLE's obs/ folder, or the public repository's root
_REVELLE = OBS.parent if (OBS.parent / 'app' / 'models' / 'vocabulary.py').exists() else None
IN_REVELLE = _REVELLE is not None

if _REVELLE is not None:
    VOCAB = _REVELLE / 'reference' / 'taxonomy'
    READER = _REVELLE / 'app' / 'models' / 'vocabulary.py'
    if str(_REVELLE) not in sys.path:
        sys.path.insert(0, str(_REVELLE))
    from app.models import vocabulary as voc  # noqa: E402
else:
    VOCAB = OBS / 'vocabulary'
    READER = OBS / 'reader' / 'vocabulary.py'
    if str(READER.parent) not in sys.path:
        sys.path.insert(0, str(READER.parent))
    import vocabulary as voc  # type: ignore[no-redef]  # noqa: E402

__all__ = ['OBS', 'VOCAB', 'READER', 'IN_REVELLE', 'voc']

The frozen code registry of each release, from 0.9.1 (`<version>.yaml`, a copy of the registry when the
release was cut). `scripts/codes.py check` fails if a later registry changes the meaning of, or drops, any
code in any file here; CI runs it on every change. 0.9.0 was published before the freeze.

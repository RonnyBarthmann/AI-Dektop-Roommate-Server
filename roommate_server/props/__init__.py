"""Library of everything the NPC can build. Importing this package registers all props."""
from .base import REGISTRY, BuiltProp, PropDef, get, register  # noqa: F401

# the drawing modules register their props on import (added as they are written)
from . import furniture  # noqa: F401,E402

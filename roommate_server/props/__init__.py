"""Library of everything the NPC can build. Importing this package registers all props."""
from .base import REGISTRY, BuiltProp, PropDef, get, register  # noqa: F401

from . import furniture, nature, objects  # noqa: F401,E402

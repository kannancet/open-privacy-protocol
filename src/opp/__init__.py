"""OPP: an open standard for representing private and confidential data."""
from .core import (ACTION_ORDER, DEFAULT_RULES, DESTINATIONS, HANDLING, SENSITIVITY, SPEC_VERSION, Catalog,  # noqa: F401
                   ASSURANCE, MECHANISMS, OBLIGATIONS, PLAINTEXT_MODE, Destinations, effective_assurance, satisfies, version_errors,
                  Model, OppError, baseline, kind_of, preset_for_naics, presets, read, schema, schema_errors, strictest_action, validate)

__version__ = SPEC_VERSION

__all__ = ["ACTION_ORDER", "DEFAULT_RULES", "DESTINATIONS", "HANDLING", "SENSITIVITY", "SPEC_VERSION", "Catalog", "Model",
           "ASSURANCE", "MECHANISMS", "OBLIGATIONS", "PLAINTEXT_MODE", "Destinations", "effective_assurance", "satisfies", "version_errors",
           "OppError", "baseline", "kind_of", "preset_for_naics", "presets", "read", "schema", "schema_errors", "strictest_action", "validate"]

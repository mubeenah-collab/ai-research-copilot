"""
Email Value Object — Domain Layer.

Immutable, self-validating email address.

Design principles:
  - frozen=True  : emails cannot be mutated after construction
  - Validation   : RFC-5322-compatible regex check in __post_init__
  - Normalisation: always lowercased and stripped
  - No external dependencies — stdlib re only

Usage:
    email = Email("User@Example.COM")
    print(email.value)         # "user@example.com"
    print(email.domain)        # "example.com"
    print(str(email))          # "user@example.com"

    # Raises ValueError for invalid input:
    Email("not-an-email")      # → ValueError
    Email("")                  # → ValueError
"""
from __future__ import annotations

import re
from dataclasses import dataclass

# Practical email regex — covers the vast majority of real-world addresses.
# Full RFC-5322 compliance is impractical and unnecessary for a domain rule.
_EMAIL_RE = re.compile(
    r"^[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}$"
)


@dataclass(frozen=True)
class Email:
    """Immutable email address value object.

    Validates format and normalises (lowercase + strip) on construction.
    All consumers of this object receive a clean, validated string.

    Attributes:
        value: Normalised, lowercase email address string.
    """

    value: str

    def __post_init__(self) -> None:
        """Validate and normalise the email address."""
        if not self.value or not self.value.strip():
            raise ValueError("Email address cannot be empty.")

        # Use object.__setattr__ to bypass frozen restriction during construction
        normalised = self.value.strip().lower()
        object.__setattr__(self, "value", normalised)

        if not _EMAIL_RE.match(normalised):
            raise ValueError(
                f"'{normalised}' is not a valid email address."
            )

    # ── String representation ───────────────────────────────────────────────

    def __str__(self) -> str:
        return self.value

    # ── Domain properties ───────────────────────────────────────────────────

    @property
    def domain(self) -> str:
        """The domain portion of the address (e.g. 'example.com')."""
        return self.value.split("@")[1]

    @property
    def local_part(self) -> str:
        """The local portion of the address (before the @)."""
        return self.value.split("@")[0]

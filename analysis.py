# Copyright 2026 Ib Helmer Nielsen
# SPDX-License-Identifier: Apache-2.0
"""Unicode-aware frequency analysis and corpus comparison."""
from collections import Counter
import unicodedata

def frequencies(text: str, mode: str = "letters", case_sensitive: bool = False):
    """Count Unicode code points after NFC normalization.

    Letters mode excludes punctuation, whitespace and digits.
    Symbols mode retains every code point, including whitespace.
    """
    text = unicodedata.normalize("NFC", text)
    if not case_sensitive:
        text = unicodedata.normalize("NFC", text.lower())
    return Counter(c for c in text if mode == "symbols" or c.isalpha())

def percentages(counts):
    """Calculate relative frequencies using the selected character population."""
    total = sum(counts.values())
    return {c: 100 * n / total for c, n in counts.items()} if total else {}

def compare(observed, reference):
    """Return total variation distance between two empirical distributions.

    Zero means identical distributions; one means disjoint distributions.
    This is not a probability that the text belongs to a language.
    """
    a, b = percentages(observed), percentages(reference)
    if not a or not b:
        raise ValueError("Both distributions must contain characters.")
    return sum(abs(a.get(c, 0) - b.get(c, 0)) for c in a.keys() | b.keys()) / 200

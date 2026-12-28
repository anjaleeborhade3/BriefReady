"""Shared interpretation of explicit login requirements in project requests."""

import re


INABILITY = (
    r"\b(?:cannot|can't|can not|unable to|not able to)\s+"
    r"(?:log[ -]?in|sign[ -]?in|login)\b"
)
NOT_REQUIRED = (
    r"\b(?:login|log[ -]?in|sign[ -]?in|authentication)\s+"
    r"(?:functionality\s+)?(?:is\s+)?(?:not\s+(?:required|needed|necessary)|optional)\b|"
    r"\b(?:no|without)\s+(?:login|sign[ -]?in|authentication)\b|"
    r"\b(?:do|does)\s+not\s+require\s+(?:login|sign[ -]?in|authentication)\b"
)


def is_login_inability(text):
    return bool(re.search(INABILITY, text, re.IGNORECASE))


def login_not_required(text):
    return bool(re.search(NOT_REQUIRED, text, re.IGNORECASE))

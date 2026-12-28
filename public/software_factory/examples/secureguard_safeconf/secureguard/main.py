"""Utility module providing security guardrails."""

from __future__ import annotations

import logging
import re
import warnings
from typing import Any, Final
from urllib.parse import unquote, urlparse

logger = logging.getLogger(__name__)
_CRLF_RE: Final = re.compile(r"[\r\n]")
_AUTH_TUPLE_LEN: Final[int] = 2
_TIMEOUT_TUPLE_LEN: Final[int] = 2
TimeoutType = float | tuple[float, float] | None


class SecurityGuard:
    """Centralized OWASP API security guardrails."""

    @staticmethod
    def validate_attribute_access(class_name: str, name: str) -> None:
        """Prevent magic method traps and secret leakage.

        Args:
            class_name (str): The name of the calling class.
            name (str): The name of the requested attribute.

        Raises:
            AttributeError: If attempting to access private or intentionally removed attributes.
        """
        if name.startswith("_"):
            msg = f"'{class_name}' object has no attribute '{name}'"
            raise AttributeError(msg)
        if name == "auth":
            err_msg = "The 'auth' attribute was intentionally removed (CWE-316)."
            raise AttributeError(err_msg)

    @staticmethod
    def sanitize_log_trace(val: Any) -> str:
        """Sanitize log values to prevent Log Forging (CWE-117).

        Args:
            val (Any): The input value to sanitize.

        Returns:
            str: The sanitized string value.
        """
        return str(val).replace("\n", "_").replace("\r", "_")

    @staticmethod
    def check_request_security(kwargs: dict[str, Any]) -> None:
        """Evaluate request kwargs for security risks (MitM, Proxies).

        Args:
            kwargs (dict[str, Any]): The dictionary of keyword arguments for the request.
        """
        if kwargs.get("verify") is False:
            msg = "Security Warning: Disabling TLS verification exposes the client to MitM attacks."
            warnings.warn(msg, UserWarning, stacklevel=4)

        proxies = kwargs.get("proxies")
        if proxies and any(str(p).startswith("http://") for p in proxies.values()):
            msg = "Security Warning: Unencrypted HTTP proxy detected."
            warnings.warn(msg, UserWarning, stacklevel=4)

    @staticmethod
    def validate_config_url(api_url: str, allowed_root_domain: str) -> None:
        """Validate API URL for secure transport and Anti-SSRF (CWE-918).

        Args:
            api_url (str): The base URL for the URL.
            allowed_root_domain (str): The permitted root domain to prevent SSRF.

        Raises:
            ValueError: If the scheme is not HTTPS or the hostname is missing.
        """
        parsed = urlparse(api_url)
        if parsed.scheme != "https":
            msg = f"Secure connection required: api_url scheme must be 'https', got '{parsed.scheme}'."
            raise ValueError(msg)
        if not parsed.hostname:
            err_msg = "Invalid api_url: missing hostname."
            raise ValueError(err_msg)

        hostname = parsed.hostname.lower()
        # Explicitly verify exact match OR valid subdomain match to prevent CWE-20/CWE-918 bypass
        if hostname != allowed_root_domain and not hostname.endswith(f".{allowed_root_domain}"):
            warn_msg = f"Security Warning: url points to a non-allowed domain ({parsed.hostname})."
            warnings.warn(warn_msg, UserWarning, stacklevel=3)

    # TODO: make it generic!
    @staticmethod
    def validate_dx_routing(version: str, name_lower: str, resource_lower: str) -> None:
        """Emit warnings for ambiguous routing scenarios to improve Developer Experience.

        Args:
            version (str): The current API version string.
            name_lower (str): The lowercase endpoint name.
            resource_lower (str): The lowercase resource identifier.
        """
        msg = ""
        if name_lower == "send" and version not in {"v3", "v3.1"}:
            msg = "Ambiguity: The Send API is only available on 'v3' and 'v3.1'."
        elif version == "v1" and resource_lower == "template":
            msg = "Ambiguity: Content API (v1) uses plural '/templates'."
        elif version.startswith("v3") and resource_lower == "templates":
            msg = f"Ambiguity: Email API ({version}) uses singular '/template'."

        if msg:
            warnings.warn(msg, DeprecationWarning, stacklevel=4)

    @staticmethod
    def validate_crlf_headers(custom_headers: dict[str, str]) -> None:
        """Prevent HTTP Header Injection (CWE-113).

        Args:
            custom_headers (dict[str, str]): The dictionary of custom headers to validate.

        Raises:
            ValueError: If CRLF characters are detected in any header value.
        """
        for key, value in custom_headers.items():
            if _CRLF_RE.search(str(value)):
                err_msg = f"CRLF Injection detected in header '{key}'"
                raise ValueError(err_msg)



class SecretAuth(tuple):
    """OWASP: Obfuscate credentials in memory dumps and tracebacks."""

    __slots__ = ()  # DX & Performance: Prevent __dict__ creation to optimize memory usage.

    def __repr__(self) -> str:
        return "('api', '***REDACTED***')"


class SecurityGuard_2:
    """Centralized security validation and sanitization (Defense in Depth).

    This class isolates all Zero-Trust guardrails, enforcing SRP and making it
    easy to extract into a dedicated security module in future releases.
    """

    ALLOWED_HTTP_METHODS: Final[frozenset[str]] = frozenset(
        {"GET", "POST", "PUT", "DELETE", "PATCH", "OPTIONS", "HEAD"}
    )
    ALLOWED_API_HOSTS: Final[tuple[str, ...]] = (
        # TODO: Make it generic and use hosts dynamicaly
        "example.com",
        "localhost",
        "127.0.0.1",
    )
    ALLOWED_KWARGS: Final[frozenset[str]] = frozenset({"proxies", "cert"})
    SAFE_KEY_PATTERN: Final[re.Pattern[str]] = re.compile(r"^[a-z0-9_]+$")
    CRLF_SLASH_PATTERN: Final[re.Pattern[str]] = re.compile(r"[\r\n/\\]+")

    @classmethod
    def sanitize_api_url(cls, raw_url: str) -> str:
        """Sanitize and validate the base API URL to prevent SSRF and Cleartext transmission.

        Args:
            raw_url: The raw URL string to sanitize.

        Returns:
            The sanitized URL string without a trailing slash.

        Raises:
            ValueError: If the URL uses prohibited cleartext HTTP (CWE-319).
        """
        raw_url = raw_url.strip().replace("\r", "").replace("\n", "")
        parsed = urlparse(raw_url)

        if not parsed.scheme:
            raw_url = f"https://{raw_url}"
            parsed = urlparse(raw_url)

        if parsed.scheme == "http" and parsed.hostname not in {"localhost", "127.0.0.1"}:
            msg = (
                "CRITICAL SECURITY: Cleartext HTTP transmission is prohibited (CWE-319). Use HTTPS."
            )
            raise ValueError(msg)  # Fail Closed

        hostname = parsed.hostname or ""
        is_valid_host = any(
            hostname == allowed or hostname.endswith(f".{allowed}")
            for allowed in cls.ALLOWED_API_HOSTS
        )
        if not is_valid_host:
            msg = (
                f"SECURITY WARNING: Invalid API host '{hostname}'. Ensure this is a trusted proxy."
            )
            logger.warning(msg)

        return raw_url.rstrip("/")

    @classmethod
    def validate_auth(cls, auth: tuple[str, str] | None) -> tuple[str, str] | None:
        """Sanitize and validate credentials against Header Injection vulnerabilities.

        Args:
            auth: A tuple containing the API user and API key, or None.

        Returns:
            A SecretAuth tuple with cleaned credentials, or None if no auth was provided.

        Raises:
            ValueError: If the API key contains invalid characters (e.g., newlines).
        """
        if auth and isinstance(auth, tuple) and len(auth) == _AUTH_TUPLE_LEN:
            clean_user = str(auth[0]).strip()
            clean_key = str(auth[1]).strip()

            if "\n" in clean_key or "\r" in clean_key:
                raise ValueError("API Key contains invalid characters (Header Injection risk).")

            return SecretAuth((clean_user, clean_key))
        return auth

    @classmethod
    def sanitize_key(cls, key: str) -> str:
        """Normalize and validate the endpoint key from IDE Introspection.

        Args:
            key: The raw endpoint key to sanitize.

        Returns:
            The sanitized and validated endpoint key.

        Raises:
            KeyError: If the resulting key is invalid or empty.
        """
        clean_key: str = key.lower()
        if not cls.SAFE_KEY_PATTERN.fullmatch(clean_key):
            clean_key = re.sub(r"[^a-z0-9_]", "", clean_key)
        if not clean_key:
            msg = f"Invalid endpoint key: {key}"
            raise KeyError(msg)
        return clean_key

    @classmethod
    def sanitize_domain(cls, domain: str | None) -> str | None:
        """Protect against Path Traversal in URL construction.

        Args:
            domain: Target domain name to sanitize.

        Returns:
            The sanitized domain name or None.

        Raises:
            ValueError: If path traversal characters are detected.
        """
        if not domain:
            return None

        decoded_domain = unquote(domain)

        # Poka-yoke: Actively strip all slashes and newlines (Advanced Traversal & CRLF)
        safe_domain = cls.CRLF_SLASH_PATTERN.sub("", decoded_domain).strip()

        if ".." in safe_domain:
            raise ValueError(
                "CRITICAL SECURITY: Path traversal characters detected in domain parameter."
            )
        return safe_domain

    @classmethod
    def sanitize_http_method(cls, method: str) -> str:
        """Prevent HTTP Verb Tampering and Attribute Injection.

        Args:
            method: The HTTP method requested.

        Returns:
            A safely formatted HTTP method string.

        Raises:
            ValueError: If the method is not in the allowed list.
        """
        safe_method = str(method).strip().upper()
        if safe_method not in cls.ALLOWED_HTTP_METHODS:
            msg = f"CRITICAL SECURITY: HTTP method '{safe_method}' is prohibited."
            raise ValueError(msg)
        return safe_method

    @classmethod
    def sanitize_timeout(cls, timeout: TimeoutType) -> TimeoutType:
        """Prevent Infinite Timeout Thread Exhaustion (DoS).

        Args:
            timeout: The requested timeout value.

        Returns:
            The safely verified timeout value.
        """
        if timeout is None:
            # Soft Deprecation
            warnings.warn(
                "Passing 'timeout=None' allows infinite socket blocking (CWE-400). "
                "This will be removed in a future major release. Please provide an explicit timeout.",
                DeprecationWarning,
                stacklevel=3,
            )
            return None

        def _ensure_positive(val: Any) -> float:
            f_val = float(val)
            if f_val <= 0:
                raise ValueError("Timeout values must be strictly positive.")
            return f_val

        if isinstance(timeout, tuple) and len(timeout) == _TIMEOUT_TUPLE_LEN:
            return _ensure_positive(timeout[0]), _ensure_positive(timeout[1])
        return _ensure_positive(timeout)

    @classmethod
    def filter_safe_kwargs(cls, kwargs: dict[str, Any]) -> dict[str, Any]:
        """Prevent Mass Assignment of internal HTTP client states.

        Args:
            kwargs: Dictionary of keyword arguments passed to the network layer.

        Returns:
            A filtered dictionary containing only allowed low-level HTTP settings.
        """
        return {k: v for k, v in kwargs.items() if k in cls.ALLOWED_KWARGS}

    @staticmethod
    def sanitize_headers(headers: dict[str, str] | None) -> dict[str, str] | None:
        """Poka-yoke: Prevent HTTP Header Injection (CWE-113).

        Returns:
            The sanitized headers dictionary, or None if no headers were provided.

        Raises:
            ValueError: If a CRLF injection pattern is detected in any header key or value.
        """
        if not headers:
            return headers
        for key, value in headers.items():
            # Check both key and value
            if "\n" in str(key) or "\r" in str(key) or "\n" in str(value) or "\r" in str(value):
                msg = f"CRLF injection detected in header: {key}"
                raise ValueError(msg)
        return headers

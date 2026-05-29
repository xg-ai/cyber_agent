"""Cryptography tools: hash generation, encoding/decoding, password analysis."""

import hashlib
import base64
import binascii
import json
import re
import math
import urllib.parse


def _hash_generate(text: str, algorithm: str = "sha256") -> str:
    """Generate hash digest of input text."""
    algorithms = {
        "md5": hashlib.md5,
        "sha1": hashlib.sha1,
        "sha256": hashlib.sha256,
        "sha512": hashlib.sha512,
    }
    algo = algorithms.get(algorithm.lower())
    if not algo:
        return json.dumps({"error": f"Unsupported algorithm: {algorithm}. Use: {', '.join(algorithms.keys())}"})

    h = algo(text.encode("utf-8"))
    return json.dumps({
        "algorithm": algorithm.upper(),
        "input_length": len(text),
        "hash": h.hexdigest(),
        "hash_length": len(h.hexdigest()),
    }, ensure_ascii=False, indent=2)


def _encode_decode(text: str, operation: str, encoding: str = "base64", url_safe: bool = False) -> str:
    """Encode or decode text in various formats."""
    try:
        if encoding == "base64":
            if operation == "encode":
                if url_safe:
                    result = base64.urlsafe_b64encode(text.encode("utf-8")).decode("utf-8")
                else:
                    result = base64.b64encode(text.encode("utf-8")).decode("utf-8")
            else:
                if url_safe:
                    # Add padding if needed
                    padding = 4 - len(text) % 4
                    if padding != 4:
                        text += "=" * padding
                    result = base64.urlsafe_b64decode(text).decode("utf-8", errors="replace")
                else:
                    result = base64.b64decode(text).decode("utf-8", errors="replace")

        elif encoding == "hex":
            if operation == "encode":
                result = binascii.hexlify(text.encode("utf-8")).decode("utf-8")
            else:
                result = binascii.unhexlify(text).decode("utf-8", errors="replace")

        elif encoding == "url":
            if operation == "encode":
                result = urllib.parse.quote(text, safe="")
            else:
                result = urllib.parse.unquote(text)

        else:
            return json.dumps({"error": f"Unsupported encoding: {encoding}"})

        return json.dumps({
            "operation": operation,
            "encoding": encoding,
            "input": text[:200] if len(text) > 200 else text,
            "input_length": len(text),
            "output": result[:500] if len(result) > 500 else result,
            "output_length": len(result),
        }, ensure_ascii=False, indent=2)
    except Exception as e:
        return json.dumps({"error": f"{operation} failed: {str(e)}"})


def _password_strength(password: str) -> str:
    """Analyze password strength."""
    score = 0
    feedback = []

    # Length check
    length = len(password)
    if length >= 16:
        score += 3
    elif length >= 12:
        score += 2
        feedback.append("Consider using at least 16 characters")
    elif length >= 8:
        score += 1
        feedback.append("Use at least 12 characters for better security")
    else:
        feedback.append("Password is too short (minimum 8 characters)")

    # Character variety
    has_lower = bool(re.search(r"[a-z]", password))
    has_upper = bool(re.search(r"[A-Z]", password))
    has_digit = bool(re.search(r"\d", password))
    has_special = bool(re.search(r"[^a-zA-Z0-9]", password))

    variety = sum([has_lower, has_upper, has_digit, has_special])
    score += variety

    if not has_lower:
        feedback.append("Add lowercase letters")
    if not has_upper:
        feedback.append("Add uppercase letters")
    if not has_digit:
        feedback.append("Add numbers")
    if not has_special:
        feedback.append("Add special characters")

    # Common pattern check
    common_patterns = [
        r"12345", r"qwerty", r"password", r"admin", r"letmein",
        r"welcome", r"monkey", r"dragon", r"master", r"abc123",
    ]
    for pattern in common_patterns:
        if pattern in password.lower():
            score = max(0, score - 2)
            feedback.append(f"Contains common pattern: '{pattern}'")
            break

    # Entropy estimation
    charset_size = 0
    if has_lower: charset_size += 26
    if has_upper: charset_size += 26
    if has_digit: charset_size += 10
    if has_special: charset_size += 32
    entropy = length * math.log2(charset_size) if charset_size > 0 else 0

    strength_labels = {
        (0, 3): "Weak",
        (4, 5): "Fair",
        (6, 7): "Good",
        (8, 10): "Strong",
        (11, 100): "Very Strong",
    }
    strength = "Unknown"
    for (lo, hi), label in strength_labels.items():
        if lo <= score <= hi:
            strength = label
            break

    return json.dumps({
        "strength": strength,
        "score": score,
        "length": length,
        "entropy_bits": round(entropy, 1),
        "char_variety": {
            "lowercase": has_lower,
            "uppercase": has_upper,
            "digits": has_digit,
            "special": has_special,
        },
        "feedback": feedback if feedback else ["Password looks strong!"],
    }, ensure_ascii=False, indent=2)


def register_crypto_tools(registry):
    registry.register(
        name="hash_generate",
        description="Generate cryptographic hash digests. Supports MD5 (insecure, for legacy checks only), SHA1, SHA256, and SHA512. Useful for file integrity verification and hash analysis.",
        parameters={
            "type": "object",
            "properties": {
                "text": {
                    "type": "string",
                    "description": "Text to hash"
                },
                "algorithm": {
                    "type": "string",
                    "enum": ["md5", "sha1", "sha256", "sha512"],
                    "description": "Hash algorithm to use"
                }
            },
            "required": ["text", "algorithm"]
        },
        func=_hash_generate,
        category="crypto"
    )

    registry.register(
        name="encode_decode",
        description="Encode or decode text in Base64, Hex, or URL encoding. Useful for analyzing encoded payloads, obfuscated data, and security log analysis.",
        parameters={
            "type": "object",
            "properties": {
                "text": {
                    "type": "string",
                    "description": "Text to encode or decode"
                },
                "operation": {
                    "type": "string",
                    "enum": ["encode", "decode"],
                    "description": "Whether to encode or decode"
                },
                "encoding": {
                    "type": "string",
                    "enum": ["base64", "hex", "url"],
                    "description": "Encoding format"
                },
                "url_safe": {
                    "type": "boolean",
                    "description": "Use URL-safe Base64 variant (only for base64)"
                }
            },
            "required": ["text", "operation", "encoding"]
        },
        func=_encode_decode,
        category="crypto"
    )

    registry.register(
        name="password_strength",
        description="Analyze password strength by checking length, character variety, entropy, and common patterns. Returns a strength rating and specific improvement suggestions.",
        parameters={
            "type": "object",
            "properties": {
                "password": {
                    "type": "string",
                    "description": "The password to analyze (do NOT use real passwords - only test/example passwords)"
                }
            },
            "required": ["password"]
        },
        func=_password_strength,
        category="crypto"
    )

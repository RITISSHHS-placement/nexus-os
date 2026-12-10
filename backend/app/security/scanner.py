"""Security Scanner — pattern-based SAST, secrets detection, dependency analysis."""
import re
from uuid import uuid4
from datetime import datetime, timezone


# Secret detection patterns
SECRET_PATTERNS = {
    "AWS Access Key": r"AKIA[0-9A-Z]{16}",
    "AWS Secret Key": r"(?i)aws_secret_access_key\s*=\s*['\"]?([A-Za-z0-9/+=]{40})",
    "GitHub Token": r"ghp_[A-Za-z0-9]{36}",
    "GitHub App Token": r"(?:ghu|ghs)_[A-Za-z0-9]{36}",
    "Slack Token": r"xox[baprs]-[0-9a-zA-Z\-]{10,}",
    "Private Key": r"-----BEGIN (?:RSA |EC |DSA )?PRIVATE KEY-----",
    "Generic API Key": r"(?i)(?:api[_-]?key|apikey|api_secret)\s*[:=]\s*['\"]([A-Za-z0-9\-_]{20,})['\"]",
    "Password in Code": r"(?i)(?:password|passwd|pwd)\s*[:=]\s*['\"]([^'\"]{8,})['\"]",
    "Database URL": r"(?i)(?:DATABASE_URL|DB_URL)\s*[:=]\s*['\"]?(postgres(?:ql)?://[^'\"]+)",
    "JWT Secret": r"(?i)(?:jwt[_-]?secret|JWT_SECRET)\s*[:=]\s*['\"]([A-Za-z0-9\-_]{20,})['\"]",
}

# SAST patterns (vulnerability detection)
SAST_PATTERNS = {
    "SQL Injection": {
        "pattern": r"(?:execute|cursor\.execute|query)\s*\(\s*['\"].*%s|\.format\(",
        "severity": "HIGH",
        "category": "INJECTION",
        "recommendation": "Use parameterized queries instead of string formatting",
    },
    "Command Injection": {
        "pattern": r"subprocess\.call|os\.system|eval\(|exec\(",
        "severity": "HIGH",
        "category": "INJECTION",
        "recommendation": "Use subprocess with shell=False or avoid eval/exec",
    },
    "Hardcoded Secret": {
        "pattern": r"(?:password|secret|token|key)\s*=\s*['\"][^'\"]{8,}['\"]",
        "severity": "MEDIUM",
        "category": "SECRET",
        "recommendation": "Move secrets to environment variables",
    },
    "XSS Vulnerability": {
        "pattern": r"innerHTML|dangerouslySetInnerHTML|v-html",
        "severity": "MEDIUM",
        "category": "XSS",
        "recommendation": "Sanitize user input before rendering HTML",
    },
    "Debug Mode": {
        "pattern": r"DEBUG\s*=\s*True|debug\s*=\s*true",
        "severity": "LOW",
        "category": "CONFIGURATION",
        "recommendation": "Disable debug mode in production",
    },
    "CORS Wildcard": {
        "pattern": r"allow_origins\s*=\s*\[?\s*['\"]?\*['\"]?\s*\]?",
        "severity": "MEDIUM",
        "category": "CONFIGURATION",
        "recommendation": "Restrict CORS to specific allowed origins",
    },
    "Weak Hash Algorithm": {
        "pattern": r"hashlib\.(?:md5|sha1)\b|MD5\.new|SHA\.new",
        "severity": "LOW",
        "category": "CRYPTO",
        "recommendation": "Use SHA-256 or stronger hashing algorithms",
    },
}


class ScanResult:
    def __init__(self):
        self.findings = []


def scan_for_secrets(file_path: str, content: str) -> list[dict]:
    """Scan file content for hardcoded secrets."""
    findings = []
    for secret_name, pattern in SECRET_PATTERNS.items():
        for match in re.finditer(pattern, content):
            line_num = content[:match.start()].count('\n') + 1
            findings.append({
                "finding_id": str(uuid4()),
                "severity": "HIGH",
                "category": "SECRET",
                "confidence": "HIGH",
                "file_path": file_path,
                "line_number": line_num,
                "evidence": match.group()[:100],
                "recommendation": f"Remove or rotate {secret_name}",
                "scanner": "nexus-secrets",
            })
    return findings


def scan_sast(file_path: str, content: str) -> list[dict]:
    """Run SAST pattern analysis on file content."""
    findings = []
    for rule_name, rule in SAST_PATTERNS.items():
        for match in re.finditer(rule["pattern"], content):
            line_num = content[:match.start()].count('\n') + 1
            findings.append({
                "finding_id": str(uuid4()),
                "severity": rule["severity"],
                "category": rule["category"],
                "confidence": "MEDIUM",
                "file_path": file_path,
                "line_number": line_num,
                "evidence": match.group()[:100],
                "recommendation": rule["recommendation"],
                "scanner": "nexus-sast",
            })
    return findings


def scan_file(file_path: str, content: str) -> list[dict]:
    """Run all scans on a single file."""
    findings = []
    findings.extend(scan_for_secrets(file_path, content))
    findings.extend(scan_sast(file_path, content))
    return findings


def scan_repository(files: dict[str, str]) -> list[dict]:
    """
    Scan an entire repository. files is {path: content}.
    Returns normalized findings.
    """
    all_findings = []
    for path, content in files.items():
        all_findings.extend(scan_file(path, content))

    # Sort by severity
    severity_order = {"CRITICAL": 0, "HIGH": 1, "MEDIUM": 2, "LOW": 3, "INFO": 4}
    all_findings.sort(key=lambda f: severity_order.get(f["severity"], 5))
    return all_findings

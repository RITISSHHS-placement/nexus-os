"""Security scanner tests."""
import pytest
from app.security.scanner import scan_for_secrets, scan_sast, scan_repository


def test_detect_aws_key():
    content = 'aws_access_key = "AKIAIOSFODNN7EXAMPLE"'
    findings = scan_for_secrets("config.py", content)
    assert len(findings) >= 1
    assert findings[0]["category"] == "SECRET"
    assert findings[0]["severity"] == "HIGH"


def test_detect_github_token():
    content = 'token = "ghp_ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghij"'
    findings = scan_for_secrets("settings.py", content)
    assert len(findings) >= 1


def test_detect_private_key():
    content = """-----BEGIN RSA PRIVATE KEY-----
MIIEpAIBAAKCAQEA0Z3VS5JJcds3xfn/ygWyF8PbnGy0AHB7MhgHcTz6sE2I2yPB
-----END RSA PRIVATE KEY-----"""
    findings = scan_for_secrets("key.pem", content)
    assert len(findings) >= 1


def test_detect_sql_injection():
    content = 'cursor.execute("SELECT * FROM users WHERE id = %s" % user_id)'
    findings = scan_sast("db.py", content)
    assert len(findings) >= 1
    assert findings[0]["category"] == "INJECTION"


def test_detect_debug_mode():
    content = 'DEBUG = True'
    findings = scan_sast("settings.py", content)
    assert any(f["category"] == "CONFIGURATION" for f in findings)


def test_clean_file_no_findings():
    content = 'import os\nprint("hello world")'
    findings = scan_file("clean.py", content)
    assert len(findings) == 0


def test_full_repo_scan():
    files = {
        "main.py": 'SECRET_KEY = "supersecretkey12345678901234"',
        "db.py": 'cursor.execute("SELECT * FROM users WHERE id = %s" % user_id)',
        "config.py": 'DEBUG = True',
        "utils.py": 'import os\nprint("clean")',
    }
    findings = scan_repository(files)
    assert len(findings) >= 2
    # High severity should be first
    assert findings[0]["severity"] in ("HIGH", "CRITICAL")

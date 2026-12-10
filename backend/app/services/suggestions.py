"""AI Suggestion Engine — reads uploaded files and generates:
  1. Clarifying questions the user should raise
  2. All possible analyses that could be performed
  3. A summary of what the AI understood

Works without an LLM key (deterministic heuristics over real file content);
upgrades to LLM-generated suggestions when LLM_API_KEY is configured.
"""
import io
import os
import re
from collections import Counter

# Reuse security/SAST/quality patterns from the analysis pipeline
from app.analyzer.pipeline import (
    SECRET_PATTERNS, SAST_PATTERNS, LANG_EXTENSIONS,
)

MAX_FILE_BYTES = 10 * 1024 * 1024  # 10 MB safety cap per file


# ─────────────────────────────────────────────────────────────────────────────
# Text extraction (supports PDFs — no external binary needed)
# ─────────────────────────────────────────────────────────────────────────────
def extract_text(filename: str, content: bytes, mime: str) -> tuple[str | None, str]:
    """Return (text_or_None, file_kind). PDFs are parsed via a pure-python
    stream extraction; text files decoded directly; other binaries → None."""
    lower = filename.lower()
    if lower.endswith(".pdf") or mime == "application/pdf":
        return _extract_pdf_text(content), "pdf"
    text_mimes = ("text/", "application/json", "application/javascript",
                  "application/xml", "application/x-yaml", "application/toml")
    if mime.startswith(text_mimes) or _looks_textual(content):
        try:
            return content.decode("utf-8", errors="ignore").replace("\x00", ""), "text"
        except Exception:
            return None, "binary"
    return None, "binary"


def _looks_textual(content: bytes) -> bool:
    if not content:
        return False
    sample = content[:4096]
    nul = sample.count(0)
    return nul == 0 and sum(1 for b in sample if b < 9 or (13 < b < 32)) / len(sample) < 0.10


def _extract_pdf_text(content: bytes) -> str | None:
    """PDF text extraction: pypdf first (handles font encodings properly),
    regex stream-scrape as fallback."""
    # ── Preferred: pypdf ──
    try:
        from pypdf import PdfReader
        reader = PdfReader(io.BytesIO(content))
        pages = []
        for page in reader.pages[:60]:
            try:
                pages.append(page.extract_text() or "")
            except Exception:
                continue
        text = " ".join(pages)
        text = re.sub(r"\s+", " ", text).strip()
        if len(text) >= 40:
            return text[:200_000]
    except Exception:
        pass

    # ── Fallback: raw stream scrape ──
    try:
        import zlib
    except ImportError:
        zlib = None

    chunks: list[str] = []

    # 1) Decode FlateDecode streams
    raw_streams = re.findall(rb"stream\r?\n(.*?)endstream", content, re.DOTALL)
    decoded_parts: list[bytes] = []
    for s in raw_streams:
        if zlib is not None:
            try:
                decoded_parts.append(zlib.decompress(s))
                continue
            except Exception:
                pass
        decoded_parts.append(s)

    # 2) Extract literal strings from Tj / TJ operators in every stream + body
    sources = decoded_parts + [content]
    for src in sources:
        # (text) Tj   and   [(a) -12 (b)] TJ
        for m in re.finditer(rb"\((?:\\.|[^\\()])*\)\s*(?:Tj|TJ|'|\")", src):
            lit = m.group()[:-3].strip()
            if lit.startswith(b"(") and lit.endswith(b")"):
                lit = lit[1:-1]
            txt = re.sub(rb"\\([()\\])", rb"\1", lit).decode("latin-1", errors="ignore")
            if txt.strip():
                chunks.append(txt)
        # Hex strings <...> Tj
        for m in re.finditer(rb"<([0-9A-Fa-f\s]+)>\s*Tj", src):
            hx = re.sub(rb"\s", b"", m.group(1))
            try:
                b = bytes.fromhex(hx.decode())
                if b"\\x00" not in b and len(b) > 3:
                    chunks.append(b.decode("utf-16-be" if b[:1] in (b"\x00", b"\xfe") else "latin-1", errors="ignore"))
            except Exception:
                pass

    text = " ".join(chunks)
    text = re.sub(r"\s+", " ", text).strip()
    # Heuristic: PDFs that are image-only yield mostly garbage/empty
    if len(text) < 40:
        return None
    return text[:200_000]


# ─────────────────────────────────────────────────────────────────────────────
# Keyword / topic intelligence
# ─────────────────────────────────────────────────────────────────────────────
STOPWORDS = {
    "the", "and", "for", "are", "but", "not", "you", "all", "any", "can", "had",
    "her", "was", "one", "our", "out", "day", "get", "has", "him", "his", "how",
    "man", "new", "now", "old", "see", "two", "way", "who", "boy", "did", "its",
    "let", "put", "say", "she", "too", "use", "with", "this", "that", "from",
    "they", "have", "will", "your", "what", "when", "which", "their", "there",
    "would", "about", "into", "than", "them", "then", "these", "some", "more",
    "very", "such", "each", "been", "were", "also", "may", "should", "could",
    "page", "figure", "table", "chapter", "example", "note", "copyright", "www",
    "http", "https", "com", "org", "inc", "ltd", "httpsw", "file", "line",
}

TOPIC_MAP = {
    "security": ["security", "authentication", "authorization", "encryption", "vulnerability", "threat", "firewall", "penetration", "oauth", "jwt", "token", "secret"],
    "database": ["database", "sql", "schema", "query", "index", "postgres", "mysql", "migration", "nosql", "mongodb", "redis", "transaction", "acid"],
    "api": ["api", "rest", "graphql", "endpoint", "http", "grpc", "webhook", "swagger", "openapi", "payload", "request", "response"],
    "devops": ["docker", "kubernetes", "deployment", "ci", "cd", "pipeline", "terraform", "ansible", "infrastructure", "devops", "container", "helm", "monitoring", "prometheus", "grafana"],
    "frontend": ["react", "vue", "angular", "css", "html", "ui", "ux", "component", "frontend", "browser", "accessibility", "responsive"],
    "performance": ["performance", "latency", "throughput", "optimization", "scalability", "bottleneck", "cache", "caching", "memory", "cpu", "load"],
    "machine learning": ["model", "training", "dataset", "neural", "machine", "learning", "ai", "prediction", "classification", "regression", "embedding", "llm", "transformer"],
    "testing": ["test", "testing", "unit", "integration", "e2e", "coverage", "pytest", "jest", "mock", "qa"],
    "compliance": ["compliance", "gdpr", "hipaa", "soc2", "iso", "audit", "policy", "governance", "regulation", "pci"],
    "architecture": ["architecture", "microservice", "monolith", "design", "pattern", "system", "scalable", "distributed", "event-driven", "queue", "kafka"],
}

CODE_EXT_TOPICS = {
    ".py": "python code", ".js": "javascript code", ".ts": "typescript code",
    ".java": "java code", ".go": "go code", ".sql": "database schema",
    ".yml": "configuration", ".yaml": "configuration", ".tf": "infrastructure as code",
    ".sh": "shell scripts", ".md": "documentation",
}


def _detect_topics(text: str, filename: str) -> list[str]:
    tl = text.lower()
    found = []
    for topic, kws in TOPIC_MAP.items():
        score = sum(tl.count(k) for k in kws)
        if score >= 3:
            found.append((topic, score))
    for ext, label in CODE_EXT_TOPICS.items():
        if filename.lower().endswith(ext):
            found.append((label, 5))
    found.sort(key=lambda x: -x[1])
    seen, topics = set(), []
    for t, _ in found:
        if t not in seen:
            seen.add(t)
            topics.append(t)
    return topics[:6]


def _top_entities(text: str, limit: int = 10) -> list[str]:
    words = re.findall(r"[A-Za-z][A-Za-z0-9_\-\.]{2,}", text)
    counts = Counter(w.lower() for w in words if w.lower() not in STOPWORDS and len(w) > 3)
    # capitalize acronyms / CamelCase nicely
    out = []
    for w, _ in counts.most_common(limit * 2):
        pretty = w.capitalize() if w.islower() and len(w) <= 12 else w
        if pretty not in out:
            out.append(pretty)
        if len(out) >= limit:
            break
    return out


def _scan_flags(text: str) -> dict:
    """Quick secret/vuln scan over the extracted text."""
    flags = {"secrets": [], "risks": []}
    lines = text.split("\n")[:5000]
    for ln in lines:
        for name, pat, sev, rec in SECRET_PATTERNS:
            if re.search(pat, ln):
                flags["secrets"].append({"type": name, "severity": sev, "recommendation": rec})
                if len(flags["secrets"]) >= 5:
                    break
        if len(flags["secrets"]) >= 5:
            break
    joined = text[:100_000]
    for name, pat, sev, rec in SAST_PATTERNS:
        if pat and re.search(pat, joined):
            flags["risks"].append({"type": name, "severity": sev})
        if len(flags["risks"]) >= 6:
            break
    return flags


# ─────────────────────────────────────────────────────────────────────────────
# Question + analysis catalog (heuristics; enriched by detected topics)
# ─────────────────────────────────────────────────────────────────────────────
def _questions_for(topics: list[str], flags: dict, summary: dict) -> list[dict]:
    q: list[dict] = []

    if flags["secrets"]:
        q.append({
            "priority": "CRITICAL",
            "question": f"I detected {len(flags['secrets'])} potential secret(s) (e.g. {flags['secrets'][0]['type']}) in the uploaded files. Are these real credentials, and should I flag them for rotation?",
            "why": "Exposed secrets are the highest-severity finding possible — confirming intent prevents false alarms or real breaches.",
        })
    if summary.get("pdf_image_only"):
        q.append({
            "priority": "HIGH",
            "question": "This PDF appears to be scanned/image-based with no extractable text. Can you provide a text export, or should the analysis focus on file metadata only?",
            "why": "Text extraction quality bounds every downstream analysis.",
        })

    def add(topic, question, why, priority="MEDIUM"):
        q.append({"priority": priority, "question": question, "why": why})

    if "security" in topics:
        add("security", "What is the threat model — are we protecting user PII, payment data, or internal secrets?", "Determines which security controls and scanners to prioritize.", "HIGH")
        add("security", "Is there an existing security policy or compliance baseline (SOC2, GDPR, PCI) the findings must map to?", "Maps findings to audit-ready categories instead of generic labels.")
    if "database" in topics:
        add("database", "Which database engine and version is targeted, and are there migration windows I must respect?", "Affects SQL dialect checks and migration risk analysis.")
        add("database", "Should the schema review focus on normalization, indexing, or query performance first?", "Sequences the analysis by your current pain point.")
    if "api" in topics:
        add("api", "Are all endpoints documented (OpenAPI), and should I verify the implementation matches the spec?", "Spec-vs-code drift is a common source of production bugs.")
    if "devops" in topics:
        add("devops", "What are the deployment targets (Kubernetes, VMs, serverless) and environment promotion flow?", "Deployment analysis differs radically per target platform.")
    if "performance" in topics:
        add("performance", "Do you have latency/throughput SLOs, and current p95 numbers to compare against?", "Gives the performance analysis a concrete target.")
    if "machine learning" in topics:
        add("machine learning", "Is the goal model evaluation, data quality review, or production-readiness of the ML pipeline?", "Each implies a different analysis chain.", "HIGH")
    if "compliance" in topics:
        add("compliance", "Which regulatory regime applies, and is there an upcoming audit date driving urgency?", "Compliance analysis is deadline- and scope-driven.")
    if "testing" in topics:
        add("testing", "What is current test coverage, and which critical paths are unprotected?", "Focuses test-gap analysis where risk is highest.")
    if "architecture" in topics:
        add("architecture", "Is this a monolith being decomposed, or microservices being consolidated?", "The direction changes every architecture recommendation.")

    # Universal closers
    add("scope", "What does 'done' look like for this mission — a report, merged code, or a passing pipeline?", "Defines the artifact the agents must produce.", "HIGH")
    add("risk", "Are there files, services, or data ranges that are out of scope for analysis?", "Prevents wasted work and avoids touching sensitive areas.")
    return q


def _analyses_for(topics: list[str], flags: dict, summary: dict) -> list[dict]:
    a: list[dict] = []
    def add(name, desc, agents, eta):
        a.append({"analysis": name, "description": desc, "agents": agents, "eta": eta})

    add("Security Scan", "Detect hardcoded secrets, credentials, and API keys with severity ranking and rotation guidance.", ["Security Agent"], "~10s")
    add("Static Vulnerability Analysis", "SAST patterns: injection, XSS, unsafe deserialization, weak crypto, and dangerous calls.", ["Security Agent", "Code Agent"], "~15s")
    add("Code Quality Review", "Complexity, nesting depth, dead code, naming, docstrings, and maintainability hotspots.", ["Code Agent", "Testing Agent"], "~15s")
    add("Document Content Analysis", "Topic modeling, key-entity extraction, structure and completeness of the document.", ["Research Agent"], "~10s")

    if "pdf" in summary.get("kinds", []):
        add("PDF Deep Read", "Section-aware reading of the document: objectives, requirements, risks, and open items.", ["Research Agent", "Planner Agent"], "~20s")
    if "database" in topics or summary.get("kinds") and any(k.startswith("database") for k in summary["kinds"]):
        add("Schema & Query Review", "Normalization check, missing indexes, N+1 risks, and migration safety.", ["Code Agent"], "~20s")
    if "api" in topics:
        add("API Contract Audit", "Endpoint inventory, auth coverage, input validation, and error-handling consistency.", ["Code Agent", "Security Agent"], "~20s")
    if "devops" in topics or "infrastructure as code" in topics:
        add("Infrastructure Audit", "Docker/K8s/Terraform config risks: root containers, debug flags, missing resource limits.", ["DevOps Agent"], "~15s")
    if "machine learning" in topics:
        add("ML Pipeline Review", "Dataset leakage, evaluation rigor, reproducibility, and deployment readiness.", ["Research Agent", "Code Agent"], "~30s")
    if "compliance" in topics:
        add("Compliance Mapping", "Map findings to GDPR/SOC2/PCI controls with gap list and remediation order.", ["Security Agent"], "~25s")
    if "performance" in topics:
        add("Performance Bottleneck Hypotheses", "Static hotspots, unbounded loops, N+1 queries, missing caches.", ["Code Agent", "Monitoring Agent"], "~20s")
    if flags["risks"]:
        add("Risk Remediation Plan", "Ordered fix plan for the detected risks with effort estimates and test suggestions.", ["Planner Agent", "Code Agent"], "~15s")
    add("Executive Summary", "One-page non-technical summary of everything found, ranked by business impact.", ["Planner Agent"], "~10s")
    return a


def _llm_suggestions(objective: str, corpus: str) -> dict | None:
    """Try LLM-generated suggestions; return None when unavailable."""
    api_key = os.environ.get("LLM_API_KEY", "").strip()
    if not api_key:
        return None
    try:
        from openai import OpenAI
        client = OpenAI(api_key=api_key)
        prompt = (
            "You are NEXUS OS mission analyst. The user's objective: "
            f"\"{objective or '(none provided)'}\".\n\nFile corpus (truncated):\n{corpus[:12000]}\n\n"
            "Return STRICT JSON: {\"questions\":[{\"priority\":\"HIGH|MEDIUM|LOW\",\"question\":str,\"why\":str}],"
            "\"analyses\":[{\"analysis\":str,\"description\":str,\"agents\":[str],\"eta\":str}]}"
            " — 6-10 questions, 6-10 analyses, tailored to THIS content."
        )
        resp = client.chat.completions.create(
            model=os.environ.get("LLM_MODEL", "gpt-4o-mini"),
            messages=[{"role": "user", "content": prompt}],
            temperature=0.4, max_tokens=1500,
        )
        data = json_loads_safe(resp.choices[0].message.content)
        if data and data.get("questions") and data.get("analyses"):
            data["generated_by"] = "llm"
            return data
    except Exception:
        return None
    return None


def json_loads_safe(s: str):
    import json
    try:
        return json.loads(s)
    except Exception:
        m = re.search(r"\{.*\}", s, re.DOTALL)
        if m:
            try:
                return json.loads(m.group())
            except Exception:
                return None
    return None


# ─────────────────────────────────────────────────────────────────────────────
# Public entrypoint
# ─────────────────────────────────────────────────────────────────────────────
def generate_suggestions(objective: str, files: list[tuple[str, bytes, str]]) -> dict:
    """files: list of (filename, raw_bytes, mime_type)."""
    corpus_parts, topics, kinds, pdf_image_only = [], [], [], False
    per_file = []
    total_extracted = 0

    for filename, content, mime in files[:12]:
        if len(content) > MAX_FILE_BYTES:
            text, kind = None, "too-large"
        else:
            text, kind = extract_text(filename, content, mime)
        if text:
            corpus_parts.append(f"### {filename}\n{text[:40_000]}")
            total_extracted += len(text)
        if kind == "pdf" and not text:
            pdf_image_only = True
        ext = os.path.splitext(filename)[1].lower()
        lang = LANG_EXTENSIONS.get(ext)
        topics += _detect_topics(text or "", filename)
        if lang:
            topics.append(lang.lower())
        kinds.append(kind)
        per_file.append({
            "filename": filename, "kind": kind,
            "extracted_chars": len(text) if text else 0,
            "size_bytes": len(content),
        })

    corpus = "\n\n".join(corpus_parts)
    topics = list(dict.fromkeys(topics))[:8]
    flags = _scan_flags(corpus) if corpus else {"secrets": [], "risks": []}

    summary = {
        "files_received": len(files),
        "kinds": kinds,
        "topics_detected": topics,
        "key_entities": _top_entities(corpus) if corpus else [],
        "extracted_chars": total_extracted,
        "objective": objective or None,
        "pdf_image_only": pdf_image_only,
        "flags": {"secrets": len(flags["secrets"]), "risks": len(flags["risks"])},
        "per_file": per_file,
    }

    llm = _llm_suggestions(objective, corpus)
    if llm:
        return {
            "generated_by": "llm",
            "summary": summary,
            "questions": llm["questions"],
            "analyses": llm["analyses"],
            "detected_secrets": flags["secrets"],
            "detected_risks": flags["risks"],
        }

    questions = _questions_for(topics, flags, summary)
    analyses = _analyses_for(topics, flags, summary)

    # Objective-aware additions
    if objective:
        ol = objective.lower()
        if any(w in ol for w in ("deploy", "release", "ship")):
            analyses.insert(1, {"analysis": "Deployment Readiness Check", "description": "Pre-release checklist: configs, feature flags, rollback plan, monitoring hooks.", "agents": ["DevOps Agent"], "eta": "~15s"})
            questions.insert(0, {"priority": "HIGH", "question": "What is the rollback strategy if the deployment degrades production?", "why": "Deployment missions must define failure handling up front."})
        if any(w in ol for w in ("migrat", "upgrade", "refactor")):
            analyses.insert(1, {"analysis": "Migration Impact Map", "description": "Dependency graph of everything touched by the migration, with blast-radius ranking.", "agents": ["Research Agent", "Planner Agent"], "eta": "~25s"})
            questions.insert(0, {"priority": "HIGH", "question": "What is the cutover plan — big-bang, blue-green, or incremental?", "why": "Migration style determines the entire task graph."})

    return {
        "generated_by": "heuristic",
        "summary": summary,
        "questions": questions,
        "analyses": analyses,
        "detected_secrets": flags["secrets"],
        "detected_risks": flags["risks"],
    }

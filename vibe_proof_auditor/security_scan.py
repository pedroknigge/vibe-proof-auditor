"""One-process security candidate search for Deep audits.

Stdlib only. Hits are leads, not Pass/Fail marks. Patterns follow
``references/security-deep.md`` section ids.
"""

from __future__ import annotations

import fnmatch
import json
import os
import re
import shutil
import sys
from pathlib import Path
from typing import TypedDict

from vibe_proof_auditor.snapshot import SKIP_DIRS

DEFAULT_MAX_HITS = 20
TEXT_LIMIT = 160
MAX_FILE_BYTES = 1_000_000


class Pattern(TypedDict):
    id: str
    section: str
    finding_id: str
    regex: str
    globs: tuple[str, ...]
    flags: int


def _p(
    ident: str,
    section: str,
    regex: str,
    globs: tuple[str, ...],
    finding_id: str = "",
    flags: int = 0,
) -> Pattern:
    return {
        "id": ident,
        "section": section,
        "finding_id": finding_id,
        "regex": regex,
        "globs": globs,
        "flags": flags,
    }


JS = ("*.ts", "*.tsx", "*.js", "*.jsx")
PY = ("*.py",)
SQL = ("*.sql",)
CODE = ("*.ts", "*.tsx", "*.js", "*.jsx", "*.py", "*.go")

PATTERNS: tuple[Pattern, ...] = (
    _p(
        "middleware-file",
        "1",
        r"middleware",
        ("middleware.ts", "middleware.js", "src/middleware.ts", "src/middleware.js"),
    ),
    _p(
        "client-session",
        "1",
        r"getSession|getServerSession|createServerClient|auth\(\)",
        JS,
    ),
    _p("localstorage-token", "2", r"localStorage\.(get|set)Item", JS),
    _p("jwt-browser", "2", r"jwt|access_token|id_token|refresh_token", JS),
    _p("httponly-false", "2", r"httpOnly:\s*false|httpOnly:\s*!1", ("*.ts", "*.js")),
    _p(
        "rls-enabled",
        "3",
        r"ENABLE ROW LEVEL SECURITY|enable row level security",
        SQL,
        "rls-open",
    ),
    _p("rls-policy", "3", r"CREATE POLICY|create policy", SQL, "rls-open"),
    _p("rls-using-true", "3", r"USING \(true\)|using \(true\)", SQL, "rls-open"),
    _p(
        "firebase-open",
        "3",
        r"allow read, write: if true|allow read: if true",
        ("*.rules", "*.json"),
        "rls-open",
    ),
    _p("create-table", "3", r"create table", SQL, "rls-open", re.IGNORECASE),
    _p(
        "public-bucket",
        "4",
        r"public:\s*true|bucket.*public|'id-documents'.+true",
        ("*.ts", "*.js", "*.sql", "*.json"),
    ),
    _p("storage-api", "4", r"storage\.from\(|createBucket|makePublic", JS),
    _p(
        "llm-system",
        "5",
        r"system:|system_prompt|You are",
        ("*.ts", "*.tsx", "*.js", "*.py", "*.md"),
        "prompt-injection-open",
    ),
    _p(
        "llm-sdk",
        "5",
        r"openai|anthropic|chat\.completions|ChatCompletion",
        ("*.ts", "*.js", "*.py"),
        "prompt-injection-open",
    ),
    _p(
        "ci-secrets",
        "6",
        r"AWS_SECRET|OPENAI_API_KEY|DATABASE_URL|PRIVATE_KEY|SERVICE_ROLE",
        ("*.yml", "*.yaml", "*.tf", "*.env*", "*.md", "*.json"),
    ),
    _p(
        "prod-deploy",
        "6",
        r"environment: production|vercel --prod|kubectl apply",
        ("*.yml", "*.yaml"),
    ),
    _p(
        "tracked-env",
        "8",
        r"sk-|ghp_|xoxb-|AKIA[0-9A-Z]{16}|-----BEGIN",
        ("*",),
        "committed-secret",
    ),
    _p(
        "public-env-prefix",
        "9",
        r"NEXT_PUBLIC_|VITE_|EXPO_PUBLIC_|PUBLIC_",
        ("*.ts", "*.tsx", "*.js", "*.jsx", "*.env*"),
        "client-bundle-secret",
    ),
    _p(
        "client-secret",
        "9",
        r"service_role|SERVICE_ROLE|sk_live|sk_test|supabaseServiceRole",
        ("*.ts", "*.tsx", "*.js", "*.jsx", "*.env*"),
        "client-bundle-secret",
    ),
    _p(
        "cors-wildcard",
        "10",
        r"Access-Control-Allow-Origin.*\*|origin:\s*['\"]\*|origin:\s*\*",
        ("*.ts", "*.js", "*.py", "*.go", "*.json"),
    ),
    _p("webhook", "11", r"stripe|constructEvent|webhook", CODE, "unsigned-webhook"),
    _p(
        "webhook-sig",
        "11",
        r"x-github-event|X-Hub-Signature|svix",
        ("*.ts", "*.js", "*.py"),
        "unsigned-webhook",
    ),
    _p(
        "rate-limit",
        "14",
        r"rateLimit|rate.?limit|Ratelimit|slidingWindow|fixedWindow|tokenBucket",
        (*JS, "*.py", "*.go"),
        "missing-rate-limit",
    ),
    _p(
        "auth-route",
        "14",
        r"signin|sign-in|login|register|signup|forgot.?password|reset.?password",
        (*JS, "*.py", "*.go"),
        "missing-rate-limit",
    ),
    _p(
        "captcha",
        "14",
        r"captcha|hcaptcha|recaptcha|turnstile",
        (*JS, "*.py", "*.go", "*.html"),
        "missing-rate-limit",
    ),
    _p(
        "mass-assign",
        "15",
        r"\.\.\.(req|request)\.body|\.\.\.body\b|\.\.\.input\b|\.\.\.data\b",
        JS,
        "mass-assignment-open",
    ),
    _p(
        "select-star",
        "15",
        r"select\(\s*\*|SELECT \*|findMany\(\)|findFirst\(\)",
        ("*.ts", "*.js", "*.py", "*.sql"),
        "mass-assignment-open",
    ),
    _p(
        "upload-path",
        "16",
        r"multipart/form-data|FormData|multer|UploadFile|request\.files",
        (*JS, "*.py", "*.go"),
        "unrestricted-file-upload",
    ),
    _p(
        "idor-lookup",
        "17",
        r"findUnique|findFirst|findById|getById|\.eq\('id'",
        CODE,
        "idor",
    ),
    _p("owner-predicate", "17", r"owner_?id|user_?id|tenant_?id|org_?id", CODE, "idor"),
    _p(
        "sql-concat", "other", r"\$\{.*\}.*(SELECT|INSERT|UPDATE)|execute\(|raw\(", CODE
    ),
    _p(
        "xss",
        "other",
        r"dangerouslySetInnerHTML|innerHTML|v-html",
        ("*.ts", "*.tsx", "*.js", "*.jsx", "*.vue"),
    ),
    _p("eval", "other", r"\beval\(|new Function\(", ("*.ts", "*.js", "*.py")),
    _p(
        "auth-enum",
        "19",
        r"User not found|Email not found|email not found|user does not exist|already registered|Invalid password",
        CODE,
        "auth-enumeration",
        re.IGNORECASE,
    ),
    _p(
        "paid-api",
        "20",
        r"openai|anthropic|stripe|replicate",
        ("*.ts", "*.js", "*.py"),
        "missing-spend-limits",
    ),
    _p(
        "ci-scan",
        "21",
        r"codex-security scan|claude-security|npm audit|pip-audit|trufflehog|gitleaks",
        (".github/workflows/*.yml", "package.json"),
        "missing-security-scan",
    ),
    _p(
        "password-hash",
        "22",
        r"bcrypt|argon2|scrypt|pbkdf2",
        ("*",),
        "weak-password-hash",
        re.IGNORECASE,
    ),
    _p(
        "fast-password",
        "22",
        r"password.*(md5|sha1|sha256|createHash|digest\()",
        ("*",),
        "weak-password-hash",
        re.IGNORECASE,
    ),
    _p(
        "reset-token",
        "22",
        r"reset.?token|verification.?token|generateToken",
        ("*",),
        "unproven-reset-flow",
        re.IGNORECASE,
    ),
    _p(
        "server-entry",
        "23",
        r"export async function (GET|POST|PUT|PATCH|DELETE)|app\.(get|post|put|patch|delete)\(|@router\.(get|post)",
        ("*",),
        "endpoint-authz-missing",
        re.IGNORECASE,
    ),
    _p(
        "authz-check",
        "23",
        r"requireAuth|requireRole|isAdmin|hasPermission|authorize|session\.user",
        ("*",),
        "endpoint-authz-missing",
        re.IGNORECASE,
    ),
    _p(
        "plaintext-secret-col",
        "24",
        r"(token|secret|api_key|recovery|otp|password)\s*(text|varchar|string)",
        ("*.sql", "*.ts", "*.js", "*.py", "*.rb"),
        "plaintext-sensitive-data",
        re.IGNORECASE,
    ),
    _p(
        "pii-fields",
        "26",
        r"ssn|social_security|phone|birth|dob|address|passport|tax_id",
        ("*.sql", "*.ts", "*.js", "*.py"),
        "pii-overcollection",
        re.IGNORECASE,
    ),
    _p(
        "mcp-config",
        "27",
        r"mcpServers|mcp_servers|allowedTools|permissions",
        ("*.json", "*.toml", "*.yml", "*.yaml"),
        "agent-overprivileged",
    ),
    _p(
        "tool-shell",
        "27",
        r"exec\(|spawn\(|subprocess|shell=True|service_role|sb_secret_",
        ("*.ts", "*.js", "*.py"),
        "agent-overprivileged",
    ),
    _p(
        "run-shell",
        "27",
        r"run_shell|subprocess",
        ("*.py", "*.ts", "*.js"),
        "agent-overprivileged",
    ),
    _p(
        "weak-hash",
        "28",
        r"md5|sha-?1\b|\bdes\b|3des|rc4|\becb\b|createCipher",
        CODE,
        "weak-crypto",
        re.IGNORECASE,
    ),
    _p(
        "crypto-inventory",
        "28",
        r"AES|RSA|ECDSA|ECDH|ed25519|x25519|ml-?kem|ml-?dsa|AESGCM",
        CODE,
        "weak-crypto",
        re.IGNORECASE,
    ),
    _p(
        "weak-random",
        "28",
        r"Math\.random|random\.(random|randint|randrange|choice)|rejectUnauthorized:\s*false|verify\s*=\s*False|InsecureSkipVerify",
        CODE,
        "weak-crypto",
    ),
    _p(
        "key-id",
        "28",
        r"key_?id|\bkid\b|key_?version",
        (*CODE, "*.sql"),
        "crypto-agility-missing",
        re.IGNORECASE,
    ),
    _p(
        "hostile-scripts",
        "18",
        r"\"(preinstall|prebuild|build)\"\s*:",
        ("package.json",),
        "hostile-repo-config",
    ),
    _p(
        "hostile-agent",
        "18",
        r"mcp_config|codex-security|claude-plugins",
        ("*",),
        "hostile-repo-config",
    ),
    _p(
        "unbounded-py",
        "13",
        r"^\w+\s*[:=]\s*(\[\]|\{\}|set\(\)|dict\(\)|defaultdict)",
        PY,
        "unbounded-buffer",
    ),
    _p("open-no-with", "13", r"=\s*open\(", PY, "resource-leak"),
)


def _match_glob(rel: str, name: str, glob: str) -> bool:
    if glob == "*":
        return True
    if "/" in glob:
        return fnmatch.fnmatch(rel, glob) or fnmatch.fnmatch(rel, glob.lstrip("./"))
    return fnmatch.fnmatch(name, glob)


def _file_matches(rel: str, name: str, globs: tuple[str, ...]) -> bool:
    return any(_match_glob(rel, name, glob) for glob in globs)


def iter_files(root: Path) -> list[Path]:
    found: list[Path] = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [name for name in dirnames if name not in SKIP_DIRS]
        for name in filenames:
            found.append(Path(dirpath) / name)
    return found


def _compile(pattern: Pattern) -> re.Pattern[str]:
    return re.compile(pattern["regex"], pattern["flags"])


def _scan_python(
    root: Path, max_hits: int
) -> tuple[list[dict[str, object]], dict[str, int]]:
    compiled = [(pattern, _compile(pattern)) for pattern in PATTERNS]
    hits: list[dict[str, object]] = []
    counts: dict[str, int] = {pattern["id"]: 0 for pattern in PATTERNS}
    truncated: dict[str, int] = {}
    for path in iter_files(root):
        rel = str(path.relative_to(root))
        name = path.name
        applicable = [
            (pattern, regex)
            for pattern, regex in compiled
            if _file_matches(rel, name, pattern["globs"])
        ]
        if not applicable:
            continue
        try:
            if path.stat().st_size > MAX_FILE_BYTES:
                continue
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        for line_no, line in enumerate(text.splitlines(), 1):
            for pattern, regex in applicable:
                if counts[pattern["id"]] >= max_hits:
                    truncated[pattern["id"]] = truncated.get(pattern["id"], 0) + 1
                    continue
                if regex.search(line):
                    counts[pattern["id"]] += 1
                    hits.append(
                        {
                            "id": pattern["id"],
                            "section": pattern["section"],
                            "finding_id": pattern["finding_id"],
                            "path": rel,
                            "line": line_no,
                            "text": line.strip()[:TEXT_LIMIT],
                        }
                    )
    return hits, truncated


def scan(root: Path, *, max_hits: int = DEFAULT_MAX_HITS) -> dict[str, object]:
    root = root.resolve()
    # One Python process walks the tree once. rg/grep stay host fallbacks
    # in the playbook; this scanner does not spawn one search per pattern.
    hits, truncated = _scan_python(root, max_hits)
    by_section: dict[str, int] = {}
    for hit in hits:
        section = str(hit["section"])
        by_section[section] = by_section.get(section, 0) + 1
    return {
        "schema": "vibe-proof-security-scan/1",
        "project": str(root),
        "engine": "python",
        "host_rg": shutil.which("rg") is not None,
        "host_grep": shutil.which("grep") is not None,
        "max_hits": max_hits,
        "hit_count": len(hits),
        "by_section": dict(sorted(by_section.items())),
        "truncated": truncated,
        "hits": hits,
        "note": "Hits are leads, not Pass or Fail. Read the call chain before marking.",
    }


def main(argv: list[str]) -> int:
    usage = (
        "usage: python3 -m vibe_proof_auditor.security_scan PROJECT "
        "[--json] [--max-hits N]"
    )
    if len(argv) < 2 or argv[1] in {"-h", "--help"}:
        print(usage, file=sys.stderr)
        return 2
    as_json = False
    max_hits = DEFAULT_MAX_HITS
    args: list[str] = []
    i = 1
    while i < len(argv):
        item = argv[i]
        if item == "--json":
            as_json = True
            i += 1
        elif item == "--max-hits" and i + 1 < len(argv):
            max_hits = int(argv[i + 1])
            i += 2
        elif item.startswith("-"):
            print(usage, file=sys.stderr)
            return 2
        else:
            args.append(item)
            i += 1
    if len(args) != 1:
        print(usage, file=sys.stderr)
        return 2
    root = Path(args[0])
    if not root.is_dir():
        print(f"error: project not found: {root}", file=sys.stderr)
        return 1
    payload = scan(root, max_hits=max_hits)
    if as_json:
        print(json.dumps(payload, indent=2, sort_keys=True))
    else:
        print(f"{payload['hit_count']} hits via {payload['engine']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))

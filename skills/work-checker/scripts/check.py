#!/usr/bin/env python3
"""The work-checker skill's code half for The AI-Native Founders Academy:
a fixed, rule-based check of one step of a learner's fork, the step's
folder (NOTES.md, screenshots, exam work) and the `venture/` folder where
the company's documents, evidence and product grow.

There is no AI inside it, so the same fork always gives the same report.
It never changes a file except the report you ask it to save with --save.
Python standard library only. It runs git and, with --run, npm, when they
are installed.

Run it from anywhere in the learner's fork, for example:

    python3 scripts/check.py stepcheck step-18-build-the-durable-worker --run --save step-18-build-the-durable-worker/step-check.md

(Use the path to this file wherever the skill is installed.)

Commands (see references/commands.md for each one in full):

    stepcheck  before you commit a step: the files its checklist names, NOTES.md
               (the Done when sentence, Gilsdorf grades, practice record,
               reflection, defence video), the step's entry in the decision log,
               secrets and real people's details, git hygiene, the product's
               stack and tenancy rules, and (with --run) the product's typecheck
               and tests, and (with --live) whether the deployed MCP connector
               refuses a caller who hasn't signed in
    secrets    look for keys, tokens, passwords and connection strings in a folder
    people     look for email addresses and phone numbers in a folder
    rules      only the product's stack and tenancy rules
    selftest   build a tiny fork with planted mistakes and show each is caught
"""
import argparse, glob, hashlib, json, os, re, shutil, subprocess, sys, tempfile

TOOL = "the work-checker skill (scripts/check.py)"
MILESTONE_STEPS = {6, 15, 24, 27, 35, 42, 51}   # steps that end a milestone and need a defence video
BUILD_STEPS = range(1, 52)                      # steps 1 to 51 build the company
EXAM_STEPS = {52, 53, 54}                       # exam preparation: no product work
PRODUCT_FROM = 16      # venture/product/ is set up in step 16
MCP_FROM = 21          # the product is an MCP connector from step 21
PROD_URL_FROM = 26     # production and staging from step 26
VENTURE = "venture"
PRODUCT = os.path.join("venture", "product")
DECISION_LOG = os.path.join("venture", "docs", "decision-log.md")
SKIP_DIRS = {"node_modules", ".git", ".wrangler", ".cloudflare", "dist", ".vite", "coverage", ".turbo", ".promptfoo"}
TEXT_EXT = {".ts", ".tsx", ".js", ".mjs", ".cjs", ".json", ".jsonc", ".toml", ".md", ".sql", ".yaml", ".yml", ".env", ".txt", ".sh", ".html", ".css", ".csv", ".jsonl"}

# ---------- the report ----------

class Report:
    def __init__(self, title, read):
        self.title, self.read, self.lines, self.flags = title, read, [], []
    def add(self, line=""): self.lines.append(line)
    def flag(self, text): self.flags.append(text)
    def text(self):
        out = [f"# Checker report: {self.title}", "",
               f"Made by {TOOL}. No AI: the same files always give the same report. Saved unedited; to change it, run the check again.", "",
               "**Read:** " + "; ".join(self.read), ""]
        out += [f"## Exceptions to look into ({len(self.flags)})", ""]
        out += [f"- [ ] {f}" for f in self.flags] if self.flags else ["None found. That means these rules hold, not that the step is right: the review and your own checks still decide."]
        out += ["", "## What the code checked", ""] + self.lines + [""]
        body = "\n".join(out)
        return body + "\n" + SEAL + seal(body) + "\n"

SEAL = "Seal (lets `stepcheck` confirm this report is unedited): "
def seal(body):
    return hashlib.sha256(body.strip().encode("utf-8")).hexdigest()[:16]

def sealed_ok(text):
    """True if a saved report still matches its seal, None if it has no seal."""
    i = text.rfind(SEAL)
    if i < 0: return None
    return text[i + len(SEAL):i + len(SEAL) + 16] == seal(text[:i])

def finish(rep, save):
    t = rep.text()
    print(t)
    if save:
        os.makedirs(os.path.dirname(save) or ".", exist_ok=True)
        open(save, "w", encoding="utf-8").write(t)
        print(f"\nSaved to {save}")

# ---------- helpers ----------

def step_number(step):
    m = re.search(r"step-(\d\d)-", os.path.basename(step.rstrip("/")) + "-")
    if not m: sys.exit(f"{step} isn't a step folder (step-NN-name). Run from the root of your fork.")
    return int(m.group(1))

def braced(t, i):
    """The text of the {...} block that opens at t[i], or the next 1,500 characters if it never closes."""
    depth = 0
    for j in range(i, min(len(t), i + 20000)):
        if t[j] == "{": depth += 1
        elif t[j] == "}":
            depth -= 1
            if depth == 0: return t[i:j + 1]
    return t[i:i + 1500]

def fork_root(start):
    """The fork's root: the nearest folder at or above start that holds SUBMITTING.md and step folders."""
    d = os.path.abspath(start)
    while True:
        if os.path.exists(os.path.join(d, "SUBMITTING.md")) and glob.glob(os.path.join(d, "step-00-*")): return d
        up = os.path.dirname(d)
        if up == d: return None
        d = up

def resolve(step):
    """Lets "step 7" or "7" stand for the step folder."""
    if os.path.isdir(step): return step.rstrip("/")
    m = re.fullmatch(r"(?:step\s*)?0*(\d{1,2})", step.strip().lower())
    if m:
        hits = [h for h in sorted(glob.glob(f"step-{int(m.group(1)):02d}-*")) if os.path.isdir(h)]
        if hits: return hits[0]
    sys.exit(f"Can't find the step folder for '{step}'. Run from your fork, for example: stepcheck step-18-build-the-durable-worker")

def git(*args):
    try:
        r = subprocess.run(["git", *args], capture_output=True, text=True, timeout=60)
        return r.returncode, r.stdout
    except (OSError, subprocess.TimeoutExpired):
        return 1, ""

def walk(folder):
    """Every file under folder, skipping installed and built folders."""
    for root, dirs, files in os.walk(folder):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for f in sorted(files):
            yield os.path.join(root, f)

def read(p):
    try: return open(p, encoding="utf-8", errors="replace").read()
    except OSError: return ""

def code_files(folder):
    return [p for p in walk(folder) if os.path.splitext(p)[1] in (".ts", ".tsx", ".js", ".mjs")]

def is_test(p):
    return bool(re.search(r"(\.test\.|\.spec\.|/tests?/|/evals?/|/golden/)", p))

def source_files(folder):
    """The product's own code, without tests, evals, scripts and config files."""
    out = []
    for p in code_files(folder):
        rel = os.path.relpath(p, folder)
        if is_test(p) or "/scripts/" in "/" + rel or rel.startswith("scripts/") or rel.endswith((".config.ts", ".config.js")): continue
        out.append(p)
    return out

def test_files(step):
    return [p for p in code_files(step) if re.search(r"(\.test\.|\.spec\.|/tests?/)", p)]

def package_jsons(step):
    return [p for p in walk(step) if os.path.basename(p) == "package.json"]

def strip_comments(t):
    """Blank out // and /* */ comments, keeping line numbers, so a comment that names McpAgent isn't a use of it."""
    t = re.sub(r"/\*.*?\*/", lambda m: re.sub(r"[^\n]", " ", m.group(0)), t, flags=re.S)
    return re.sub(r"(?m)(^|[^:'\"])//[^\n]*", r"\1", t)

def ln(text, i):
    return text.count("\n", 0, i) + 1

# ---------- secrets ----------

SECRET_PATTERNS = [
    ("an Anthropic API key", r"sk-ant-[A-Za-z0-9_\-]{20,}"),
    ("an OpenAI API key", r"sk-(?:proj-)?[A-Za-z0-9]{32,}"),
    ("a Stripe secret key", r"\b(?:sk|rk)_(?:live|test)_[A-Za-z0-9]{16,}"),
    ("a Stripe webhook secret", r"\bwhsec_[A-Za-z0-9]{16,}"),
    ("a Postgres connection string with a password", r"postgres(?:ql)?://[^\s:/@'\"]+:[^\s@'\"]{6,}@[^\s'\"]+"),
    ("a GitHub token", r"\bgh[pousr]_[A-Za-z0-9]{30,}"),
    ("a private key", r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
    ("a Cloudflare API token", r"(?i)cloudflare_api_token\s*[=:]\s*['\"]?[A-Za-z0-9_\-]{30,}"),
    ("a secret assigned in code or config", r"(?i)\b(?:BETTER_AUTH_SECRET|STRIPE_SECRET_KEY|STRIPE_WEBHOOK_SECRET|ANTHROPIC_API_KEY|OPENAI_API_KEY|WEBHOOK_SECRET|CONFIRM_SECRET|HMAC_SECRET|[A-Z_]*SIGNING_KEY)\s*[=:]\s*['\"]?(?!\$\{|<|your|change|placeholder|xxx|\.\.\.|replace|example|test-only|dummy)[A-Za-z0-9+/=_\-]{16,}"),
]

def find_secrets(folder, only=None):
    """Returns [(path, line, what)]. Placeholders in .example files are fine; their real values are not."""
    hits = []
    files = only if only is not None else list(walk(folder))
    for p in files:
        if os.path.splitext(p)[1] not in TEXT_EXT and not os.path.basename(p).startswith(".dev.vars") and not os.path.basename(p).startswith(".env"): continue
        t = read(p)
        for what, pat in SECRET_PATTERNS:
            for m in re.finditer(pat, t):
                s = m.group(0)
                if re.search(r"(?i)(example|placeholder|your[-_]|xxxx|yyyy|\.\.\.|<[^>]+>|changeme|localhost:5432/|:password@|:pass@|:\*+@|postgres:postgres@|\$\{)", s): continue
                hits.append((p, ln(t, m.start()), what))
    return hits

def local_only(p):
    """True for a git-ignored file that git has never tracked, such as .dev.vars or .env: keys belong there."""
    rel = os.path.relpath(p)
    ign, _ = git("check-ignore", "-q", rel)
    tr, out = git("ls-files", "--", rel)
    return ign == 0 and not out.strip()

def cmd_secrets(a):
    folder = a.folder.rstrip("/")
    rep = Report(f"secrets in {folder}", [f"every text file in `{folder}` except installed and built folders"])
    hits = find_secrets(folder)
    if not hits: rep.add("No key, token, password or connection string pattern found.")
    else:
        rep.add("| File | Line | Looks like |"); rep.add("| --- | --- | --- |")
        for p, n, what in hits:
            rep.add(f"| `{p}` | {n} | {what} |")
            rep.flag(f"`{p}` line {n} looks like {what}: if it is real and was ever committed, rotate it, then remove it")
    finish(rep, a.save)

def run_cmd(cmd, cwd, timeout=900):
    try:
        r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout, shell=isinstance(cmd, str))
        return r.returncode, (r.stdout + r.stderr)
    except subprocess.TimeoutExpired:
        return 124, "timed out"
    except OSError as e:
        return 127, str(e)

def tail(text, k=12):
    lines = [l for l in re.sub(r"\x1b\[[0-9;]*m", "", text).splitlines() if l.strip()]
    return lines[-k:]

def error_lines(text):
    """The lines that say what went wrong (errors, failed tests), not the stack trace under them."""
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    hits = [l for l in lines if re.search(r"(?i)(error|fail|✗|×|expected|assert)", l) and not l.startswith("at ")]
    if hits: return "What it said: " + " | ".join(dict.fromkeys(hits))[:500]
    return "Last lines: " + " | ".join(lines[-6:])[:500]

# ---------- real people's details ----------

EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
PHONE_RE = re.compile(r"(?<![\w/.-])(?:\+\d{1,3}[\s-]?\(?\d{2,4}\)?[\s-]?\d{3,4}[\s-]?\d{3,4}|\b0\d{3}[\s-]?\d{7}\b)(?![\w/-])")
SAFE_EMAIL = re.compile(r"(?i)@(example\.(com|org|net)|test\.(com|local)|localhost|users\.noreply\.github\.com|anthropic\.com|openai\.com|panaversity\.org|stripe\.com)$|^(noreply|no-reply|support|hello|info|team|admin|owner|clerk|manager|accountant|founder|expert|sponsor|user\d*|test\d*|alice|bob)@")
PEOPLE_EXT = {".md", ".csv", ".txt", ".json", ".jsonl", ".yaml", ".yml"}

def find_people(folder):
    """Email addresses and phone numbers in documents and evidence. Returns [(path, line, what, value)]."""
    hits = []
    for p in walk(folder):
        if os.path.splitext(p)[1] not in PEOPLE_EXT or os.path.basename(p) in ("package.json", "package-lock.json"): continue
        if "/node_modules/" in p: continue
        t = read(p)
        for m in EMAIL_RE.finditer(t):
            if not SAFE_EMAIL.search(m.group(0)): hits.append((p, ln(t, m.start()), "an email address", m.group(0)))
        for m in PHONE_RE.finditer(t):
            digits = re.sub(r"\D", "", m.group(0))
            if 10 <= len(digits) <= 15 and not re.search(r"(\d)\1{6}", digits): hits.append((p, ln(t, m.start()), "a phone number", m.group(0)))
    return hits

def cmd_people(a):
    folder = a.folder.rstrip("/")
    rep = Report(f"real people's details in {folder}", [f"every document and data file in `{folder}` (Markdown, CSV, text, JSON, YAML)"])
    hits = find_people(folder)
    if not hits: rep.add("No email address or phone number found (placeholders such as owner@example.com are fine).")
    else:
        rep.add("| File | Line | Looks like |"); rep.add("| --- | --- | --- |")
        for p, k, what, _ in hits:
            rep.add(f"| `{p}` | {k} | {what} |")
            rep.flag(f"`{p}` line {k} has {what}: if it belongs to a real person, replace it with their role (docs/privacy-and-evidence.md)")
    finish(rep, a.save)

# ---------- the product's rules ----------

ID_FIELD = r"\b(org_?[iI]d|orgId|companyId|company_id|tenantId|tenant_id|organizationId|userId|user_id|ownerId)\b"

def product_jsons():
    return [p for p in walk(PRODUCT) if os.path.basename(p) == "package.json"]

def rules_findings(n):
    """The reference stack's rules and the rails (AGENTS.md: Tech stack, Who decides, The build method, Multi-tenancy). Returns [(ok, label, detail)]."""
    out = []
    if not os.path.isdir(PRODUCT):
        return [(False if n >= PRODUCT_FROM + 2 else None, "`venture/product/` is in the fork", "there is no venture/product/ yet: step 16 sets it up")]
    pkgs = {}
    for p in product_jsons():
        try: pkgs[p] = json.loads(read(p))
        except ValueError: out.append((False, f"`{p}` is valid JSON", "it doesn't parse"))
    deps, scripts = {}, set()
    for p, j in pkgs.items():
        for k, v in {**j.get("dependencies", {}), **j.get("devDependencies", {})}.items(): deps.setdefault(k, []).append((p, v))
        scripts |= set(j.get("scripts", {}))
    srcs = source_files(PRODUCT)
    alltext = {p: strip_comments(read(p)) for p in srcs}
    out.append((bool(pkgs), "`venture/product/` has its package.json", "no package.json in venture/product/"))
    wcfg = [p for p in walk(PRODUCT) if os.path.basename(p) in ("wrangler.jsonc", "wrangler.json", "wrangler.toml")]
    out.append((not wcfg, "No wrangler config: the Worker is configured in cloudflare.config.ts", "still there: " + ", ".join(f"`{p}`" for p in wcfg[:3]) + " (the academy uses the Cloudflare CLI, cf 1.0)"))
    out.append(("wrangler" not in deps, "No wrangler dependency", "wrangler is in " + ", ".join(f"`{p}`" for p, _ in deps.get("wrangler", [])[:3])))
    cfgs = [p for p in walk(PRODUCT) if os.path.basename(p) == "cloudflare.config.ts"]
    out.append((bool(cfgs), "A typed cloudflare.config.ts", "no cloudflare.config.ts in venture/product/"))
    for p in cfgs:
        c = read(p)
        out.append((bool(re.search(r"compatibilityDate\s*:\s*['\"]\d{4}-\d{2}-\d{2}['\"]", c)), f"`{p}` sets compatibilityDate", "no compatibilityDate found"))
        out.append(("nodejs_compat" not in c, f"`{p}` has no nodejs_compat flag", "it still sets nodejs_compat (on by default from 2026-08-04)"))
    zods = deps.get("zod", [])
    badz = [(p, v) for p, v in zods if not re.match(r"[\^~]?4\.", v)]
    out.append((bool(zods) and not badz, "Zod 4", ("zod isn't a dependency of the product" if not zods else "not Zod 4: " + ", ".join(f"`{p}` has {v}" for p, v in badz[:3]))))
    for s in ("test", "typecheck"):
        out.append((s in scripts, f"A `{s}` script", f"venture/product's package.json has no `{s}` script"))
    for p, j in pkgs.items():
        d = j.get("scripts", {}).get("deploy", "")
        if "wrangler" in d: out.append((False, f"`{p}` deploys with cf", f"its deploy script runs wrangler: {d}"))
    if n >= MCP_FROM:
        out.append(("@modelcontextprotocol/sdk" not in deps, "MCP SDK v2 (@modelcontextprotocol/server), not v1", "@modelcontextprotocol/sdk (v1) is a dependency"))
        mcpagent = [p for p, t in alltext.items() if re.search(r"\bMcpAgent\b", t)]
        out.append((not mcpagent, "No deprecated McpAgent class", "McpAgent appears in " + ", ".join(f"`{p}`" for p in mcpagent[:3])))
        out.append((any("createMcpHandler" in t for t in alltext.values()), "The connector uses createMcpHandler", "createMcpHandler isn't used in the product's code"))
    # data kept in a Worker's memory between requests
    mem = []
    for p, t in alltext.items():
        for m in re.finditer(r"^(?:export\s+)?(?:const|let)\s+(\w+)\s*(?::[^=]+)?=\s*(?:new\s+(?:Map|Set)\s*[<(]|\[\s*\])", t, re.M):
            name = m.group(1)
            if re.search(rf"\b{name}\.(?:set|push|add)\(", t): mem.append(f"`{p}` line {ln(t, m.start())} (`{name}`)")
    out.append((not mem, "No data kept in the Worker's memory between requests", "a module-level collection is written to: " + "; ".join(mem[:3]) + " (check it is a constant, not data)"))
    bad = []
    for p, t in alltext.items():
        for m in re.finditer(r"(?:input_schema|inputSchema|parameters)\s*[:=]\s*(?:z\.object\s*\()?\s*\{", t):
            win = braced(t, m.end() - 1)  # only this tool's schema, not the next tool's
            for f in re.findall(ID_FIELD + r"\s*:", win):
                bad.append(f"`{p}` line {ln(t, m.start())} (`{f}`)")
    out.append((not bad, "No tool input takes a company or user ID", "a tool's input may let the model choose the company or person: " + "; ".join(sorted(set(bad))[:4]) + " (the company comes from the sign-in, never from input)"))
    sql = "\n".join(re.sub(r"--[^\n]*", "", read(p)) for p in walk(PRODUCT) if p.endswith(".sql"))
    if sql.strip() or n >= 18:
        out.append(("FORCE ROW LEVEL SECURITY" in sql.upper(), "Migrations force row-level security", "no FORCE ROW LEVEL SECURITY in venture/product's .sql files"))
        out.append(("BYPASSRLS" not in re.sub(r"NOBYPASSRLS", "", sql.upper()), "No role is given BYPASSRLS", "a migration grants BYPASSRLS"))
        out.append((any("set_config" in t for t in alltext.values()), "The company is set per transaction with set_config", "set_config isn't used in the product's code"))
    if n >= 18:
        memo = any(re.search(r"\bapi\.memo\s*\(|idempotency", t, re.I) for t in alltext.values())
        out.append((memo, "Side effects carry an idempotency key (api.memo or an idempotency key)", "no api.memo() call or idempotency key in the product's code (The build method)"))
        tests = [p for p in code_files(PRODUCT) if re.search(r"(\.test\.|\.spec\.)", p)]
        keyed = [p for p in tests if re.search(r"sk-ant-|ANTHROPIC_API_KEY|OPENAI_API_KEY", read(p))]
        out.append((not keyed, "Tests run from recorded model answers, with no key", "a test names a model key: " + ", ".join(f"`{p}`" for p in keyed[:3])))
    if n >= 30:
        cross = [p for p in code_files(PRODUCT) if re.search(r"(\.test\.|\.spec\.)", p) and re.search(r"(?i)(cross[-_ ]?tenant|tenant[-_ ]?isolation|other company|another company|isolation)", read(p) + p)]
        out.append((bool(cross), "A cross-tenant test suite is in the product", "no test file mentions cross-tenant or isolation: from step 30 it runs in CI and keeps passing"))
    return out

# ---------- files, NOTES.md and the decision log ----------

SKIP_FILES = {"NOTES.md", "README.md", "SUBMITTING.md", ".env", ".dev.vars", "AGENTS.md", "CLAUDE.md"}

def checklist(step):
    t = read(os.path.join(step, "README.md"))
    s = t.find("## Submission checklist")
    if s < 0: return ""
    e = t.find("\n## ", s + 5)
    return t[s:e if e > 0 else len(t)]

def required_files(step, n):
    """The files and folders the step's submission checklist names, with where to look for each."""
    out = []
    for item in checklist(step).splitlines():
        optional = bool(re.search(r"(?i)(\bor\b[^`]*\bif you\b|\bif you (chose|built|have)\b|\boptional\b)", item))
        for p in re.findall(r"`([^`\s<>*]+)`", item):
            base = os.path.basename(p.rstrip("/"))
            # A bare AGENTS.md or CLAUDE.md is the academy's own file; venture/CLAUDE.md is the learner's and must exist.
            if p in SKIP_FILES or (base in SKIP_FILES and base not in ("CLAUDE.md", "AGENTS.md")) or p.endswith("decision-log.md") or re.fullmatch(r"step-\d\d-done", p) or p == "venture/": continue
            if not (re.fullmatch(r"[\w./-]+\.(md|png|json|jsonl|csv|ts|sh|yaml|pdf)", p) or p.endswith("/")): continue
            if p in [x for x, _ in out]: continue
            out.append((p, optional))
    return out

def find_file(step, rel):
    """Where a named file is: the path from the fork root, the path in the step folder, or the name anywhere in the step folder or venture/."""
    rel = rel.rstrip("/")
    for base in (".", step):
        if os.path.exists(os.path.join(base, rel)): return os.path.normpath(os.path.join(base, rel))
    name = os.path.basename(rel)
    for top in (step, VENTURE):
        for root, dirs, files in os.walk(top):
            dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
            if name in files or name in dirs: return os.path.join(root, name)
    return None

URL_RE = re.compile(r"https://[^\s)>\]`]+")
VIDEO_RE = re.compile(r"https?://(?:www\.)?(?:youtu\.be|youtube\.com|loom\.com|drive\.google\.com|vimeo\.com)/\S+")

def notes_findings(step, n):
    p = os.path.join(step, "NOTES.md")
    if not os.path.exists(p): return [(False, "NOTES.md is in the step folder", "NOTES.md is missing")]
    t = read(p); out = []; cl = checklist(step)
    first = next((l.strip() for l in t.splitlines() if l.strip() and not l.startswith("#") and not l.startswith(">") and not VIDEO_RE.search(l) and not re.match(r"(?i)\**(defence|demo)\b", l.strip())), "")
    if "Done when" in cl:
        out.append(("done when" in first.lower(), "NOTES.md starts with your \"Done when\" sentence", f"its first line is `{first[:80]}`: start with `Done when: ...` (docs/notes-template.md)" if first else "NOTES.md is empty"))
    if "Gilsdorf" in cl:
        out.append((bool(re.search(r"(?i)gilsdorf", t) and re.search(r"\b\d+(?:\.\d)?\s*(?:/|out of)\s*10\b", t)), "Your Gilsdorf grades (out of 10) are recorded", "no Gilsdorf round with a grade out of 10 in NOTES.md"))
    if n in BUILD_STEPS:
        pr = re.search(r"(?im)^\**practice:?\**:?\s*(\d+)\s*(?:of|/|out of)\s*(\d+)", t)
        out.append((bool(pr), "A practice record (`Practice: 8 of 11 (...)`)", "no `Practice: N of M` line: record your score and the domain of each miss (the score is not graded)"))
        if pr and int(pr.group(1)) < int(pr.group(2)):
            out.append((bool(re.search(r"(?im)^\**missed:?\**:?\s*\S", t)) and bool(re.search(r"Domain \d", t)), "A `Missed:` line with each miss's domain and the section you re-read", "you missed some questions, but there is no `Missed:` line naming their domains"))
    if n in MILESTONE_STEPS:
        top = "\n".join(t.splitlines()[:12])
        out.append((bool(VIDEO_RE.search(top)), "A defence video link at the top", "no YouTube, Loom, Google Drive or Vimeo link in the first lines: this step ends a milestone and needs its defence" if not VIDEO_RE.search(t) else "the defence link is in NOTES.md but not at the top"))
    if n >= PROD_URL_FROM and n in BUILD_STEPS and re.search(r"(?i)production", cl):
        out.append((bool(URL_RE.search(t)), "Your production URL", "no https URL in NOTES.md: a step that changes the product records its production and staging URLs"))
    refl = t[t.lower().rfind("reflection"):] if "reflection" in t.lower() else t[-1500:]
    for label, pat in (("what you learned", r"(?i)learn(?:ed|t)"), ("what was hard and how you got past it", r"(?i)hard"), ("what you will learn next on your own", r"(?i)next")):
        m = re.search(pat + r"[^\n]*?:[ \t]*(\S.{3,})", refl)
        out.append((bool(m), f"Reflection: {label}", f"the reflection line on {label} is missing or empty"))
    return out

def step_re(n):
    return re.compile(rf"(?i)\bstep[- ]?0?{n}\b(?!\d)")

def decision_findings(step, n):
    cl = checklist(step)
    if "decision-log" not in cl and n > 1: return []
    if not os.path.exists(DECISION_LOG): return [(False, "`venture/docs/decision-log.md` is in the fork", "the decision log is missing: step 1 starts it")]
    t = read(DECISION_LOG)
    if n == 1:
        return [(bool(re.search(r"\d{4}-\d{2}-\d{2}|\b\d{1,2} \w+ 20\d\d\b", t)), "The decision log has its first dated decision", "no date found in the decision log")]
    rows = [l for l in t.splitlines() if step_re(n).search(l)]
    out = [(bool(rows), f"The decision log has step {n:02d}'s main decision", f"no line in the decision log names step {n} (write the step in its row, for example \"Step {n}: ...\")")]
    if rows:
        mine = [l for l in rows if re.search(r"(?i)(\|\s*me\b|\(me\)|\bme \(|who decided:?\**\s*me\b|\bfounder\b|\bmine\b)", l)]
        out.append((bool(mine) or None, "It says who decided, and the main decision is marked as yours", "no row for this step says \"me\": the step's main decision is yours; if it isn't a table, check it says who decided"))
    return out

def git_findings(step, n):
    out = []
    code, tracked = git("ls-files")
    if code != 0:
        return [(None, "Git checks", "git isn't available here, so tracked files, tags and commits weren't checked")]
    files = tracked.splitlines()
    for bad, why in ((r"(^|/)\.dev\.vars$", "`.dev.vars` (local secrets)"), (r"(^|/)\.env$", "`.env` (local secrets)"), (r"(^|/)node_modules/", "`node_modules/`"),
                     (r"(^|/)\.wrangler/", "`.wrangler/`"), (r"(^|/)\.cloudflare/", "`.cloudflare/`"), (r"(^|/)dist/", "`dist/` (build output)")):
        hit = [f for f in files if re.search(bad, f)]
        out.append((not hit, f"{why} is not committed", f"{why} is tracked by git ({len(hit)} file(s), e.g. `{hit[0]}`)" if hit else ""))
    for pj in [f for f in files if os.path.basename(f) == "package.json" and f.startswith(VENTURE + "/")]:
        d = os.path.dirname(pj)
        lock = any(os.path.dirname(f) == d and os.path.basename(f) in ("package-lock.json", "pnpm-lock.yaml", "yarn.lock") for f in files)
        out.append((lock, f"A lockfile is committed beside `{pj}`", "no lockfile committed: pin versions"))
    # The main decision, logged before the code that builds it (a lead: some steps decide after the evidence).
    if n in BUILD_STEPS and os.path.exists(DECISION_LOG):
        code, prev = git("rev-list", "-n", "1", f"step-{n - 1:02d}-done") if n > 1 else (1, "")
        rng = [f"{prev.strip()}..HEAD"] if code == 0 and prev.strip() else []
        code, dec = git("log", "--reverse", "-E", "--format=%H", f"-G[Ss][Tt][Ee][Pp][- ]?0?{n}([^0-9]|$)", *rng, "--", DECISION_LOG)
        dec = dec.split()
        code, prod = git("log", "--reverse", "--format=%H", *rng, "--", PRODUCT)
        prod = prod.split()
        if dec and prod:
            first_dec = dec[0]
            earlier = [h for h in prod if h != first_dec and git("merge-base", "--is-ancestor", h, first_dec)[0] == 0]
            out.append((None if earlier else True, "The step's decision was logged before its product code",
                        f"{len(earlier)} commit(s) changed venture/product/ before the decision log named step {n} (first `{earlier[0][:7]}`): fine if this step's main decision comes after the evidence; a build decision is logged first" if earlier else ""))
    code, tags = git("tag", "-l", f"step-{n:02d}-done")
    out.append((None if not tags.strip() else True, f"Tag step-{n:02d}-done", "not tagged yet: tag the commit in GitHub Desktop once the step is complete (a gate step only once its evidence from real people is in)" if not tags.strip() else ""))
    code, st = git("status", "--porcelain", "--", step, VENTURE)
    changed = [l for l in st.splitlines() if l.strip()]
    out.append((None if changed else True, "Everything is committed", f"{len(changed)} changed or new file(s) in the step folder or venture/ not committed yet (review them in GitHub Desktop)" if changed else ""))
    return out

def run_findings(n):
    out = []
    if not shutil.which("npm"):
        return [(None, "Typecheck and tests", "npm isn't installed here (the chat tab can't run them): run the check in Claude Code or Codex in your fork")]
    pkgs = product_jsons()
    if not pkgs: return [(None, "Typecheck and tests", "no package.json in venture/product/")]
    for pj in pkgs:
        d = os.path.dirname(pj)
        try: sc = json.loads(read(pj)).get("scripts", {})
        except ValueError: continue
        if not os.path.isdir(os.path.join(d, "node_modules")):
            out.append((None, f"`{d}`: typecheck and tests", "node_modules is missing: approve `npm install` there first (or run the check without --run)")); continue
        for s in ("typecheck", "test"):
            if s not in sc: continue
            cmd = ["npm", "test", "--", "--run"] if s == "test" else ["npm", "run", s]
            code, text = run_cmd(cmd, d)
            out.append((code == 0, f"`{d}`: `npm {'run ' if s != 'test' else ''}{s}` passes", f"`npm {s}` in `{d}` exited with code {code}. " + error_lines(text)))
            summary = " / ".join(l.strip() for l in tail(text, 40) if re.search(r"(?i)(tests?\s+\d|passed|failed|error TS|Test Files)", l))[:400]
            if code == 0 and summary: out.append((True, f"`{d}`: `{s}` summary", summary))
    out.append((None, "Evals (Promptfoo) and load tests", "not run: they call a model and spend, so run them yourself and keep their reports"))
    return out

def mock_stems():
    stems = []
    for mf in glob.glob(os.path.join("step-54-*", "mock-*", "questions.md")):
        for m in re.finditer(r"^\*\*\d+\.\*\* (.{40,}?)(?:\?|\*Choose)", read(mf), re.M):
            stems.append(m.group(1).strip().lower()[:70])
    return stems

def exam_findings(step, n):
    """No mock question copied into a file the learner wrote, and the mock folders unchanged."""
    stems = mock_stems()
    copied = []
    for top in (step, VENTURE):
        for p in walk(top):
            if not p.endswith(".md") or os.path.basename(p) == "README.md": continue
            if re.search(r"(^|/)step-54-[^/]+/mock-[ab]/", p): continue
            low = read(p).lower()
            for st in stems:
                if st and st in low: copied.append(p); break
    out = [(not copied, "No Mock A or Mock B question copied into a file you wrote", "a mock question appears in " + ", ".join(f"`{p}`" for p in copied[:3]) + ": record question numbers, domains and sections only")]
    if n == 54:
        code, st = git("status", "--porcelain", "--", os.path.join(step, "mock-a"), os.path.join(step, "mock-b"))
        out.append((None if code != 0 else not st.strip(), "The mock folders are unedited", "mock-a/ or mock-b/ has changes: a mock folder is never edited (your answers go in work/)"))
    return out

def reports_findings(step):
    out = []
    for p in walk(step):
        if not p.endswith(".md"): continue
        t = read(p)
        if t.startswith("# Checker report:"):
            ok = sealed_ok(t)
            out.append((ok is not False, f"`{p}` is unedited", f"`{p}` was changed after the checker saved it: run that check again"))
    return out

# ---------- the live connector (--live) ----------

LIVE_PROTOCOL = "2026-07-28"
AUTH_FROM = 4   # from step 4 the server is behind sign-in

def mcp_body(method, rid=1):
    return json.dumps({"jsonrpc": "2.0", "id": rid, "method": method, "params": {"_meta": {
        "io.modelcontextprotocol/protocolVersion": LIVE_PROTOCOL,
        "io.modelcontextprotocol/clientInfo": {"name": "work-checker", "version": "1"},
        "io.modelcontextprotocol/clientCapabilities": {}}}}).encode()

def http(url, data=None, headers=None, timeout=20):
    """One request with no retries. Returns (status, headers, body text), or (None, {}, reason) if it never reached a server."""
    import urllib.request, urllib.error
    req = urllib.request.Request(url, data=data, headers=headers or {}, method="POST" if data is not None else "GET")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, dict(r.headers), r.read(200000).decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, dict(e.headers or {}), e.read(20000).decode("utf-8", "replace")
    except Exception as e:  # DNS, TLS, timeout, refused: the server wasn't reached
        return None, {}, f"{type(e).__name__}: {e}"[:200]

def mcp_json(body):
    """The JSON-RPC message in a plain JSON or an SSE (data:) response."""
    for chunk in [body] + [l[5:].strip() for l in body.splitlines() if l.startswith("data:")]:
        try:
            v = json.loads(chunk)
            if isinstance(v, dict) and ("result" in v or "error" in v): return v
        except ValueError:
            pass
    return None

MCP_URL_RE = re.compile(r"https://[^\s)>\]`]+/mcp\b")

MCP_URL_RE = re.compile(r"https://[^\s)>\]`]+/mcp\b")

def live_findings(step, n, url=None):
    """Calls the deployed MCP connector the way a client does, without signing in. Never sends a secret."""
    if not url:
        m = MCP_URL_RE.search(read(os.path.join(step, "NOTES.md")))
        url = m.group(0) if m else None
    out = []
    if not url:
        return [(False, "A connector /mcp URL to call", "no https://…/mcp URL in NOTES.md, so the connector wasn't called (or pass one with --url)")]
    h = {"Content-Type": "application/json", "Accept": "application/json, text/event-stream",
         "MCP-Protocol-Version": LIVE_PROTOCOL, "Mcp-Method": "tools/list"}
    st, hd, body = http(url, mcp_body("tools/list"), h)
    if st is None:
        return [(False, f"The connector answers at `{url}`", f"it couldn't be reached ({body}): is it deployed, and is the URL right? (If the computer running the check has no network access, this says nothing about the connector.)")]
    hd = {k.lower(): v for k, v in hd.items()}
    msg = mcp_json(body)
    tools = [x.get("name", "?") for x in (msg or {}).get("result", {}).get("tools", [])] if msg and "result" in msg else None
    out.append((tools is None, "The connector refuses a call without sign-in",
                f"it answered HTTP {st} and listed {len(tools or [])} tool(s) to a caller who never signed in: anyone could reach your customers' work" if tools is not None else f"it answered HTTP {st} to a caller who never signed in"))
    if tools is None:
        out.append((st == 401, "It answers 401 without a token", f"it answered HTTP {st}, not 401: clients only start sign-in on a 401"))
        www = hd.get("www-authenticate", "")
        rm = re.search(r'resource_metadata="([^"]+)"', www)
        out.append((bool(rm), "The 401 names its resource metadata (WWW-Authenticate)", "no `resource_metadata=\"…\"` in the WWW-Authenticate header" + (f" (header: `{www[:120]}`)" if www else "")))
        if rm:
            st2, _, b2 = http(rm.group(1), None, {"Accept": "application/json"})
            try: meta = json.loads(b2) if st2 == 200 else {}
            except ValueError: meta = {}
            out.append((bool(meta.get("authorization_servers")), "The resource metadata names an authorization server", f"`{rm.group(1)}` answered HTTP {st2}" + ("" if st2 != 200 else " without `authorization_servers`")))
        st3, _, b3 = http(url, mcp_body("tools/list"), {**h, "Authorization": "Bearer not-a-real-token"})
        m3 = mcp_json(b3) if st3 else None
        leaked = st3 == 200 and m3 is not None and "result" in m3
        out.append((st3 is not None and not leaked, "It refuses a made-up token", f"it answered HTTP {st3} and a result to the token `not-a-real-token`" if leaked else f"the second call didn't reach the connector ({b3})"))
    out.append((None, "Anything behind sign-in", "the checker never signs in, so each company's data, approvals and screens are yours to test, signed in as two different companies (your screenshots and NOTES.md)"))
    return out

# ---------- stepcheck ----------

def stepcheck_report(step, run, live=False, url=None):
    step = resolve(step); n = step_number(step)
    readme = os.path.join(step, "README.md")
    if not os.path.exists(readme): sys.exit(f"Can't find {readme}: run from your fork.")
    rep = Report(f"step check of {step}", [f"`{readme}` (its Submission checklist)", f"the files in `{step}` and `venture/`", "`venture/docs/decision-log.md`", "git (tracked files, commits, tags, changes)"]
                 + (["`npm run typecheck` and `npm test` in venture/product"] if run else [])
                 + (["the deployed MCP connector, called without signing in"] if live else []))
    sections = []
    rows = []
    for f, optional in required_files(step, n):
        where = find_file(step, f)
        rows.append((True if where else (None if optional else False), f"`{f}`" + (f" (found at `{where}`)" if where and where.rstrip('/') != f.rstrip('/') and where != os.path.join(step, f) else ""),
                     "missing: fine only if the checklist's other way applies to you (see its line)" if optional else f"`{f}` is missing (looked from the fork root, in the step folder and in venture/)"))
    if rows: sections.append(("Files the checklist names", rows))
    sections.append(("NOTES.md", notes_findings(step, n)))
    dec = decision_findings(step, n)
    if dec: sections.append(("The decision log", dec))
    sections.append(("Git", git_findings(step, n)))
    hits = find_secrets(step) + (find_secrets(VENTURE) if os.path.isdir(VENTURE) else [])
    local = [h for h in hits if local_only(h[0])]
    hits = [h for h in hits if not local_only(h[0])]
    sections.append(("Secrets", ([(True, "No key, token, password or connection string in the step folder or venture/", "")] if not hits else []) + [(False, f"`{p}` line {k}", f"looks like {what}: if it is real and was ever committed, rotate it, then remove it") for p, k, what in hits]
                     + [(True, f"`{f}` holds a key, git-ignored and never committed, so it stays on your computer: the right place for it", "") for f in sorted({p for p, _, _ in local})]))
    ppl = find_people(step) + (find_people(VENTURE) if os.path.isdir(VENTURE) else [])
    sections.append(("Real people's details", ([(True, "No email address or phone number in the step folder or venture/", "")] if not ppl else []) + [(False, f"`{p}` line {k}", f"has {what}: if it belongs to a real person, replace it with their role (docs/privacy-and-evidence.md)") for p, k, what, _ in ppl[:12]]))
    if n >= PRODUCT_FROM and n in BUILD_STEPS:
        sections.append(("The product's stack and rails (AGENTS.md)", rules_findings(n)))
        if run: sections.append(("Typecheck and tests (--run)", run_findings(n)))
        else: sections.append(("Typecheck and tests", [(None, "Not run", "run again with --run in Claude Code or Codex, after `npm install` in venture/product")]))
    if n >= 1:
        sections.append(("Exam rules", exam_findings(step, n)))
    if live and n >= MCP_FROM and n in BUILD_STEPS:
        sections.append(("The live connector (--live)", live_findings(step, n, url)))
    reps = reports_findings(step)
    if reps: sections.append(("Saved checker reports", reps))
    for title, items in sections:
        rep.add(f"**{title}**"); rep.add(""); rep.add("| Check | Result |"); rep.add("| --- | --- |")
        for ok, label, detail in items:
            if ok is True: rep.add(f"| {label} | yes{(': ' + detail) if detail and label.endswith('summary') else ''} |")
            elif ok is None: rep.add(f"| {label} | not checked: {detail} |" if detail else f"| {label} | not checked |")
            else:
                rep.add(f"| {label} | **no**: {detail} |"); rep.flag(f"{title}: {detail or label}")
        rep.add("")
    return rep

def cmd_stepcheck(a):
    finish(stepcheck_report(a.step, a.run, a.live, a.url), a.save)

def cmd_rules(a):
    n = step_number(resolve(a.step)) if a.step else 51
    rep = Report("the product's rules in venture/product", ["the files in `venture/product/`"])
    rep.add("| Rule | Holds? |"); rep.add("| --- | --- |")
    for ok, label, detail in rules_findings(n):
        rep.add(f"| {label} | {'yes' if ok else ('not checked: ' + detail if ok is None else '**no**: ' + detail)} |")
        if ok is False: rep.flag(detail)
    finish(rep, a.save)

# ---------- self-test ----------

def cmd_selftest(a):
    """Build a tiny fork, plant known mistakes, and show each one is caught."""
    me = os.path.abspath(__file__); results = []
    def case(name, ok): results.append((name, bool(ok)))
    root = tempfile.mkdtemp(prefix="wc-selftest-")
    def w(path, text):
        p = os.path.join(root, path); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, "w", encoding="utf-8").write(text)
    def run(*args, cwd=None):
        r = subprocess.run([sys.executable, "-I", me, *args], cwd=cwd or root, capture_output=True, text=True)
        return r.returncode, r.stdout + r.stderr
    has_git = shutil.which("git") is not None
    def commit(msg):
        if not has_git: return
        subprocess.run(["git", "add", "-A"], cwd=root)
        subprocess.run(["git", "-c", "user.email=t@t", "-c", "user.name=t", "commit", "-qm", msg], cwd=root)
    def tag(t):
        if has_git: subprocess.run(["git", "tag", t], cwd=root)
    try:
        if has_git: subprocess.run(["git", "init", "-q"], cwd=root)
        w("SUBMITTING.md", "# Submitting\n"); w("step-00-readiness-check/README.md", "# Step 00\n")
        w(".gitignore", ".env\n.dev.vars\nnode_modules/\n")
        ck = ("- [ ] This step's work is committed in `venture/`, with your notes in `NOTES.md`\n- [ ] `cost-report.md` prices fifty jobs\n"
              "- [ ] `NOTES.md` starts with your \"Done when\" sentence, and records what you did, your Gilsdorf grades with their evidence, and what you would do differently\n"
              "- [ ] **Practice questions:** your score and the domains of any misses are in `NOTES.md`\n"
              "- [ ] **Decision log:** this step's main decision is in `venture/docs/decision-log.md`, with who decided it\n- [ ] Tagged `step-NN-done` and pushed\n")
        readme = lambda n: f"# Step {n}\n\n## Submission checklist\n\n" + ck.replace("NN", f"{n:02d}") + "\n## References\n"
        w("step-17-architecture-scope-and-claude-md/README.md", readme(17))
        good = "step-18-build-the-durable-worker"
        w(f"{good}/README.md", readme(18).replace("- [ ] Tagged", "- [ ] `venture/CLAUDE.md` has the rules every session follows\n- [ ] Tagged"))
        w("venture/CLAUDE.md", "# Ledger Desk\n\nNever commit or push.\n")
        w("venture/docs/decision-log.md", "# Decision log\n\n| Date | Decision | Options | Who decided | Why | Evidence | What would change it |\n| --- | --- | --- | --- | --- | --- | --- |\n| 2026-12-01 | Step 17: first slice is bank-line categorizing | three slices | me | most painful | 6 interviews | a pilot says otherwise |\n")
        w("venture/product/package.json", json.dumps({"name": "ledger-desk", "scripts": {"dev": "cf dev", "deploy": "cf deploy", "typecheck": "cf workers types && tsc", "test": "vitest"}, "dependencies": {"zod": "^4.1.0", "agents": "0.35.0"}}))
        w("venture/product/package-lock.json", "{}")
        w("venture/product/cloudflare.config.ts", "export default { name: 'ledger-desk', compatibilityDate: '2026-12-15' }\n")
        w("venture/product/migrations/001.sql", "ALTER TABLE entries FORCE ROW LEVEL SECURITY;\nCREATE ROLE app NOLOGIN NOBYPASSRLS;\n")
        w("venture/evidence/interview-03.md", "Owner of a two-outlet bakery (role only). Contact: owner@example.com\n")
        commit("step-17: done"); tag("step-17-done")
        w("venture/docs/decision-log.md", read(os.path.join(root, "venture/docs/decision-log.md")) + "| 2026-12-10 | Step 18: approvals wait on a signed link for 72 hours | 24 h; 72 h | me | shops reply slowly | pilot replies | a sponsor objects |\n")
        commit("step-18: main decision")
        w("venture/product/src/worker.ts", "import { z } from 'zod'\nconst PLANS = new Map([['free', 1]])\nexport async function tx(sql: any) { await sql`select set_config('app.tenant_id', ${'x'}, true)` }\nexport const post = (api: any) => api.memo('post-entry', () => 1)\nexport const tools = [{ name: 'list_entries', inputSchema: z.object({ status: z.string() }) }]\nconst ctx = { userId: 'from-session' }\n")
        w("venture/product/test/door.test.ts", "// recorded model answers, no key\n")
        w("venture/docs/cost-report.md", "# Cost report\n")
        notes = ("Done when: a crash after posting never posts twice, and fifty jobs are priced.\n\n# Step 18 notes\n\nGilsdorf rounds: 7/10, then 9/10 after the approval tests.\n\n"
                 "Practice: 10 of 11 (1 D, 2 C)\nMissed: 7 (Domain 7, 7.2, re-read Key concepts)\n\n## Reflection\n\n- What I learned: replay safety comes from the key saved first\n- What was hard, and how I got past it: the approval wait, by reading 33.5\n- What I will learn next on my own: Workflows\n")
        w(f"{good}/NOTES.md", notes)
        commit("step-18: durable worker")
        w("venture/product/.dev.vars", "ANTHROPIC_API_KEY=" + "-".join(["sk", "ant", "api03"]) + "-" + "Qw7" * 10 + "\n")
        c, o = run("stepcheck", good)
        case("checks venture/CLAUDE.md when the checklist names it", "| `venture/CLAUDE.md` | yes |" in o)
        if has_git:
            case("a key in a git-ignored, untracked .dev.vars is not an exception", "`venture/product/.dev.vars` holds a key, git-ignored" in o)
        case("a clean step has no exceptions", "## Exceptions to look into (0)" in o)
        case("finds a file the checklist names inside venture/", "`cost-report.md` (found at `venture/docs/cost-report.md`)" in o)
        case("a placeholder email (owner@example.com) isn't flagged", "No email address or phone number" in o)
        case("a module-level constant Map isn't data", "No data kept in the Worker's memory between requests | yes" in o)
        case("a userId outside a tool's input isn't flagged", "No tool input takes a company or user ID | yes" in o)
        if has_git:
            case("finds the decision logged before the product code", "The step's decision was logged before its product code | yes" in o)
        c, o = run("stepcheck", ".", cwd=os.path.join(root, good))
        case("runs from inside the step folder: finds the fork root", f"step check of {good}" in o)
        c, o = run("stepcheck", "18", cwd=os.path.join(root, "venture", "product"))
        case("runs from venture/product with a step number", f"step check of {good}" in o)
        # A step with planted mistakes. Fake secrets are assembled at run time, so no
        # secret-shaped literal sits in this file (GitHub push protection would block it).
        FAKE_PG = "postgresql://owner:" + "Sup3r" + "S3cretPw" + "@ep-cool-1.neon.tech/db"
        FAKE_ANT = "-".join(["sk", "ant", "api03"]) + "-" + "Zx9" * 10
        FAKE_MAIL = "ayesha.k" + "@" + "gmail.com"
        FAKE_PHONE = "+92 300 " + "1234" + "567"
        bad = "step-24-security-review-before-any-user"
        w(f"{bad}/README.md", readme(24).replace("- [ ] Tagged", "- [ ] `threat-model.md` is written\n- [ ] Tagged"))
        w("venture/product/wrangler.jsonc", "{}")
        w("venture/product/package.json", json.dumps({"name": "ledger-desk", "scripts": {"dev": "wrangler dev", "deploy": "wrangler deploy", "test": "vitest"}, "dependencies": {"zod": "^3.23.0", "wrangler": "4.0.0", "@modelcontextprotocol/sdk": "1.0.0"}}))
        w("venture/product/cloudflare.config.ts", "export default { name: 'ledger-desk', compatibilityFlags: ['nodejs_compat'] }\n")
        w("venture/product/src/mcp.ts", "import { McpAgent } from 'agents/mcp'\nconst seen = new Map()\nseen.set('a', 1)\nconst url = '" + FAKE_PG + "'\nexport const tools = [{ name: 'post_entry', inputSchema: z.object({ companyId: z.string(), amount: z.string() }) }]\n")
        w("venture/product/migrations/001.sql", "ALTER TABLE entries ENABLE ROW LEVEL SECURITY;\nALTER ROLE app BYPASSRLS;\n")
        w("venture/product/.env", "ANTHROPIC_API_KEY=" + FAKE_ANT + "\n")
        w("venture/evidence/interview-04.md", f"Talked to Ayesha, {FAKE_MAIL}, {FAKE_PHONE}.\n")
        w(f"{bad}/NOTES.md", "# Step 24\n\nSome notes first.\n\nPractice: 7 of 10\n\n## Reflection\n\n- What I learned:\n")
        w(f"{bad}/step-check.md", "# Checker report: x\n\nbody\n\n" + SEAL + "0000000000000000\n")
        commit("step-24: everything at once")
        if has_git: subprocess.run(["git", "add", "-f", "venture/product/.env"], cwd=root); commit("step-24: env")
        c, o = run("stepcheck", "step 24")
        for label, needle in [("a missing file the checklist names", "`threat-model.md` is missing"), ("no Done when sentence first", "start with `Done when"),
                              ("no Gilsdorf grade", "no Gilsdorf round"), ("misses with no Missed line", "no `Missed:` line"),
                              ("a milestone step with no defence video", "needs its defence"), ("an empty reflection", "reflection line"),
                              ("no decision for the step", "names step 24"), ("a wrangler config left behind", "wrangler.jsonc"), ("a wrangler dependency", "wrangler is in"),
                              ("the nodejs_compat flag", "nodejs_compat"), ("no compatibilityDate", "no compatibilityDate"), ("Zod 3", "not Zod 4"),
                              ("no typecheck script", "`typecheck` script"), ("a deploy with wrangler", "deploy script runs wrangler"),
                              ("MCP SDK v1", "@modelcontextprotocol/sdk"), ("McpAgent", "McpAgent appears"), ("no createMcpHandler", "createMcpHandler isn't used"),
                              ("data kept in a Worker's memory", "`seen`"), ("a company ID in a tool's input", "`companyId`"), ("RLS not forced", "FORCE ROW LEVEL SECURITY"),
                              ("a BYPASSRLS grant", "grants BYPASSRLS"), ("a connection string with a password", "Postgres connection string"), ("an Anthropic key", "Anthropic API key"),
                              ("a real email address", "has an email address"), ("a real phone number", "has a phone number"), ("an edited checker report", "was changed after the checker saved it")]:
            case(f"catches {label}", needle in o)
        if has_git:
            case("catches .env committed", "`.env` (local secrets) is tracked" in o)
        ex = "step-54-timed-practice"
        w(f"{ex}/README.md", "# Step 54\n\n## Submission checklist\n\n- [ ] `work/exam-day.md`, written by you\n- [ ] `work/booking.md`: your decision\n\n## References\n")
        w(f"{ex}/mock-a/questions.md", "# Mock A\n\n**1.** A founder hears twelve compliments and no commitments at the idea gate. What should she decide? *Choose one.*\n")
        w(f"{ex}/work/exam-day.md", "My plan. I saw: a founder hears twelve compliments and no commitments at the idea gate. what should she decide\n")
        w(f"{ex}/NOTES.md", "Done when: the gate decides.\n")
        commit("step-54: plan")
        w(f"{ex}/mock-b/questions.md", "# Mock B (edited)\n")
        c, o = run("stepcheck", ex)
        case("exam step: catches a copied mock question", "record question numbers, domains and sections only" in o)
        case("exam step: catches a missing work file", "`work/booking.md` is missing" in o)
        if has_git: case("exam step: catches an edited mock folder", "a mock folder is never edited" in o)
        case("exam step: no product rules applied", "The product's stack and rails" not in o)
        if shutil.which("npm"):
            w("venture/product/node_modules/.keep", "")
            w("venture/product/package.json", json.dumps({"scripts": {"typecheck": "node -e \"process.exit(0)\"", "test": "node -e \"console.log('Tests 3 failed');process.exit(1)\""}}))
            c, o = run("stepcheck", good, "--run")
            case("--run reports a passing typecheck", "`npm run typecheck` passes | yes" in o)
            case("--run catches failing tests", "`npm test` in" in o and "exited with code" in o)
        # --live against a local stand-in server (no network needed)
        import http.server, threading
        class H(http.server.BaseHTTPRequestHandler):
            def log_message(self, *a): pass
            def send(self, code, body, ctype="application/json", extra=None):
                self.send_response(code); self.send_header("Content-Type", ctype)
                for k, v in (extra or {}).items(): self.send_header(k, v)
                self.end_headers(); self.wfile.write(body.encode())
            def do_GET(self):
                if self.path == "/auth/meta": self.send(200, json.dumps({"resource": "x", "authorization_servers": ["http://127.0.0.1/"]}))
                else: self.send(404, "{}")
            def do_POST(self):
                self.rfile.read(int(self.headers.get("Content-Length", 0)))
                tools = json.dumps({"jsonrpc": "2.0", "id": 1, "result": {"tools": [{"name": "list_entries"}]}})
                bearer = self.headers.get("Authorization", "")
                meta = {"WWW-Authenticate": f'Bearer resource_metadata="http://127.0.0.1:{port}/auth/meta"'}
                if self.path == "/auth/mcp": self.send(401, '{"error":"unauthorized"}', extra=meta)
                elif self.path == "/leaky/mcp": self.send(200, "event: message\ndata: " + tools + "\n\n", "text/event-stream")
                elif self.path == "/anytoken/mcp":
                    if bearer: self.send(200, tools)
                    else: self.send(401, "{}", extra=meta)
                else: self.send(500, "boom")
        srv = http.server.HTTPServer(("127.0.0.1", 0), H); port = srv.server_address[1]
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        env = {**os.environ, "NO_PROXY": "127.0.0.1,localhost", "no_proxy": "127.0.0.1,localhost"}
        def runl(*args):
            r = subprocess.run([sys.executable, "-I", me, *args], cwd=root, capture_output=True, text=True, env=env)
            return r.stdout + r.stderr
        base = f"http://127.0.0.1:{port}"
        o = runl("stepcheck", "step 24", "--live", "--url", base + "/auth/mcp")
        sec = o[o.find("The live connector (--live)"):]; sec = sec[:sec.find("\n\n**", 5) if "\n\n**" in sec[5:] else len(sec)]
        case("--live: a connector behind sign-in passes, with metadata", "**no**" not in sec and "names an authorization server | yes" in sec)
        o = runl("stepcheck", "step 24", "--live", "--url", base + "/leaky/mcp")
        case("--live: catches a connector open without sign-in", "anyone could reach your customers' work" in o)
        o = runl("stepcheck", "step 24", "--live", "--url", base + "/anytoken/mcp")
        case("--live: catches a connector that takes a made-up token", "It refuses a made-up token | **no**" in o)
        o = runl("stepcheck", "step 24", "--live", "--url", "http://127.0.0.1:9/mcp")
        case("--live: an unreachable connector is reported", "couldn't be reached" in o)
        srv.shutdown()
        c, o = run("secrets", "venture")
        case("secrets finds both planted secrets", o.count("looks like") >= 2)
        c, o = run("people", "venture")
        case("people finds the email and the phone, not the placeholder", "an email address" in o and "a phone number" in o and "interview-03" not in o)
        c, o = run("stepcheck", good, "--save", f"{good}/step-check.md")
        t = open(os.path.join(root, good, "step-check.md")).read()
        case("a saved report carries a valid seal", sealed_ok(t) is True)
        case("an edit above the seal is caught", sealed_ok(t.replace("Exceptions", "Exception")) is False)
    finally:
        shutil.rmtree(root, ignore_errors=True)
    print("# work-checker self-test\n\n| Test | Result |\n| --- | --- |")
    for name, ok in results: print(f"| {name} | {'passed' if ok else 'FAILED'} |")
    badn = sum(1 for _, ok in results if not ok)
    print(f"\n{len(results) - badn} of {len(results)} tests passed." + (" Don't trust the code half until this is fixed." if badn else ""))
    sys.exit(1 if badn else 0)

def main():
    ap = argparse.ArgumentParser(description="work-checker for The AI-Native Founders Academy: rule-based checks, no AI.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    def common(p): p.add_argument("--save", help="also save the report as this Markdown file")
    p = sub.add_parser("stepcheck"); p.add_argument("step"); p.add_argument("--run", action="store_true", help="also run the typecheck and tests in venture/product")
    p.add_argument("--live", action="store_true", help="also call the deployed MCP connector named in NOTES.md, without signing in")
    p.add_argument("--url", help="with --live: the connector's /mcp URL to call instead of the one in NOTES.md"); common(p); p.set_defaults(f=cmd_stepcheck)
    p = sub.add_parser("secrets"); p.add_argument("folder"); common(p); p.set_defaults(f=cmd_secrets)
    p = sub.add_parser("people"); p.add_argument("folder"); common(p); p.set_defaults(f=cmd_people)
    p = sub.add_parser("rules"); p.add_argument("step", nargs="?"); common(p); p.set_defaults(f=cmd_rules)
    p = sub.add_parser("selftest"); p.set_defaults(f=cmd_selftest)
    a = ap.parse_args()
    # Claude Code or Codex often runs from inside a step folder or venture/product: work from the fork's root.
    root = fork_root(os.getcwd())
    if root and a.cmd != "selftest":
        if getattr(a, "save", None): a.save = os.path.abspath(a.save)
        for k in ("step", "folder"):
            v = getattr(a, k, None)
            if v and os.path.isdir(v): setattr(a, k, os.path.relpath(os.path.abspath(v), root))
        os.chdir(root)
    a.f(a)

if __name__ == "__main__":
    main()

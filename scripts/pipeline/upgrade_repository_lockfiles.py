"""Upgrade owned-repo lockfiles and single-major Node pins before harvest.

Runs only with --apply --confirm-repo-write, and only when
config/context-optimization.toml allows other-repository writes. Third-party
reference repositories are skipped. The script does not commit.
"""

from __future__ import annotations

from pathlib import Path as _BootstrapPath
import sys as _BootstrapSys

_BOOTSTRAP_ROOT = _BootstrapPath(__file__).resolve().parents[2]
if str(_BOOTSTRAP_ROOT) not in _BootstrapSys.path:
    _BootstrapSys.path.insert(0, str(_BOOTSTRAP_ROOT))


import argparse
import json
import re
import shutil
import subprocess
import urllib.request
from pathlib import Path
from typing import Any, Callable

from scripts.lib.orchestrator_common import load_repository_registry, read_toml, utc_now
from scripts.publication.propagate_orchestrator_retrieval_hints import is_third_party_reference
from scripts.publication.synthesize_top_level_instructions import REPO_ROOT


SKIP_DIRS = {
    ".cache",
    ".git",
    ".next",
    ".venv",
    "__pycache__",
    "backups",
    "build",
    "coverage",
    "dist",
    "graphify-out",
    "node_modules",
    "site-packages",
    "target",
    "vendor",
    "venv",
}
DESCEND_DOT_DIRS = {".agents", ".codex", ".cursor"}
INSTRUCTION_NAMES = {"AGENTS.md", "README.md", "SKILL.md", "skills.md"}
JS_LOCKS = ("package-lock.json", "pnpm-lock.yaml", "yarn.lock", "bun.lock")
OTHER_LOCKS = ("uv.lock", "poetry.lock", "composer.lock", "Cargo.lock", "go.sum", "Pipfile.lock", "Gemfile.lock")
ENGINE_NODE = re.compile(r'("engines"\s*:\s*\{[^}]*?"node"\s*:\s*")([^"]+)(")', re.DOTALL)
RANGE_PIN = re.compile(r">=\s*(\d+)(?:\.\d+){0,2}\s*<\s*(\d+)")
Runner = Callable[[list[str], Path], tuple[int, str]]


def write_text(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content.rstrip() + "\n", encoding="utf-8")


def fetch_node_lts(timeout: float = 20) -> tuple[int, str]:
    with urllib.request.urlopen("https://nodejs.org/dist/index.json", timeout=timeout) as response:
        releases = json.loads(response.read().decode("utf-8"))
    lts_releases = [item for item in releases if item.get("lts") and item.get("version")]

    def version_key(item: dict[str, Any]) -> tuple[int, ...]:
        return tuple(int(part) for part in str(item["version"]).lstrip("v").split("."))

    best = max(lts_releases, key=version_key)
    version = str(best["version"]).lstrip("v")
    return int(version.split(".", 1)[0]), version


def rewrite_nvmrc(text: str, lts_major: int, lts_version: str) -> str | None:
    stripped = text.strip()
    major_only = re.fullmatch(r"v?(\d+)", stripped)
    if major_only:
        major = int(major_only.group(1))
        if major >= lts_major:
            return None
        return f"{lts_major}\n"
    full = re.fullmatch(r"v?(\d+)\.\d+\.\d+", stripped)
    if full:
        major = int(full.group(1))
        if major >= lts_major:
            return None
        return f"{lts_version}\n"
    return None


def rewrite_engine_spec(spec: str, lts_major: int, lts_version: str) -> str | None:
    stripped = spec.strip()
    if "||" in stripped:
        return None
    ranged = RANGE_PIN.fullmatch(stripped)
    if ranged:
        major = int(ranged.group(1))
        upper = int(ranged.group(2))
        if upper != major + 1 or major >= lts_major:
            return None
        return f">={lts_major} <{lts_major + 1}"
    minor = lts_version.split(".")[1]
    minor_x = re.fullmatch(r"(\d+)\.\d+\.x", stripped)
    if minor_x:
        major = int(minor_x.group(1))
        if major >= lts_major:
            return None
        return f"{lts_major}.{minor}.x"
    major_x = re.fullmatch(r"(\d+)\.x", stripped)
    if major_x:
        major = int(major_x.group(1))
        if major >= lts_major:
            return None
        return f"{lts_major}.x"
    return None


def rewrite_package_engines(text: str, lts_major: int, lts_version: str) -> str | None:
    match = ENGINE_NODE.search(text)
    if not match:
        return None
    updated = rewrite_engine_spec(match.group(2), lts_major, lts_version)
    if not updated or updated == match.group(2):
        return None
    return text[: match.start(2)] + updated + text[match.end(2) :]


def rewrite_instruction_text(text: str, old_majors: set[int], lts_major: int, lts_version: str) -> str:
    minor = lts_version.split(".")[1]
    lines: list[str] = []
    for line in text.splitlines(keepends=True):
        lowered = line.lower()
        if not any(token in lowered for token in ("node.js", "node ", "engines", ".nvmrc")):
            lines.append(line)
            continue
        updated = line
        for old in sorted(old_majors):
            if old >= lts_major:
                continue
            updated = re.sub(rf"\b{old}\.\d+\.x\b", f"{lts_major}.{minor}.x", updated)
            updated = re.sub(rf"\b{old}\.x\b", f"{lts_major}.x", updated)
            updated = re.sub(rf"\bNode\.js {old}\b", f"Node.js {lts_major}", updated)
            updated = updated.replace(f"Node.js `{old}", f"Node.js `{lts_major}")
            updated = re.sub(rf"\bNode {old}\b", f"Node {lts_major}", updated)
            updated = updated.replace(f">={old} <{old + 1}", f">={lts_major} <{lts_major + 1}")
            updated = updated.replace(f">={old}<{old + 1}", f">={lts_major}<{lts_major + 1}")
        lines.append(updated)
    return "".join(lines)


def is_registry_spec(spec: object) -> bool:
    if not isinstance(spec, str):
        return False
    lowered = spec.strip().lower()
    if not lowered or lowered in {"*", "latest"}:
        return False
    return not lowered.startswith(("file:", "link:", "workspace:", "git+", "github:", "http:", "https:", "npm:", "patch:"))


def direct_npm_packages(package_json: dict[str, Any]) -> list[str]:
    names: list[str] = []
    seen: set[str] = set()
    for section in ("dependencies", "devDependencies", "optionalDependencies"):
        values = package_json.get(section, {})
        if not isinstance(values, dict):
            continue
        for name, spec in values.items():
            if name not in seen and is_registry_spec(spec):
                seen.add(name)
                names.append(str(name))
    return names


def npm_commands(tool: str, packages: list[str]) -> list[list[str]]:
    if not packages:
        return [[tool, "update", "--ignore-scripts", "--package-lock-only", "--no-audit", "--no-fund"]]
    commands: list[list[str]] = []
    base = [tool, "install", "--ignore-scripts", "--package-lock-only", "--no-audit", "--no-fund"]
    chunk: list[str] = []
    for name in packages:
        chunk.append(f"{name}@latest")
        if len(chunk) == 30:
            commands.append([*base, *chunk])
            chunk = []
    if chunk:
        commands.append([*base, *chunk])
    return commands


def package_manager(package_json: Path) -> str:
    if not package_json.exists():
        return ""
    try:
        data = json.loads(package_json.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return ""
    manager = data.get("packageManager", "")
    return str(manager).split("@", 1)[0].strip().lower()


def choose_js_lock(directory: Path) -> Path | None:
    present = [directory / name for name in JS_LOCKS if (directory / name).exists()]
    if not present:
        return None
    if len(present) == 1:
        return present[0]
    preferred = {
        "npm": "package-lock.json",
        "pnpm": "pnpm-lock.yaml",
        "yarn": "yarn.lock",
        "bun": "bun.lock",
    }.get(package_manager(directory / "package.json"))
    if preferred:
        match = directory / preferred
        if match.exists():
            return match
    return present[0]


def lock_commands(lock_path: Path) -> list[list[str]]:
    directory = lock_path.parent
    name = lock_path.name
    if name == "package-lock.json":
        package_json = directory / "package.json"
        packages: list[str] = []
        if package_json.exists():
            try:
                packages = direct_npm_packages(json.loads(package_json.read_text(encoding="utf-8")))
            except (OSError, json.JSONDecodeError):
                packages = []
        return npm_commands("npm", packages)
    if name == "pnpm-lock.yaml":
        return [["pnpm", "update", "--latest", "--lockfile-only", "--ignore-scripts"]]
    if name == "yarn.lock":
        text = lock_path.read_text(encoding="utf-8", errors="replace")[:400]
        if "__metadata" in text:
            return [["yarn", "up", "--mode=update-lockfile"]]
        return [["yarn", "upgrade", "--latest", "--ignore-scripts"]]
    if name == "bun.lock":
        return [["bun", "update"]]
    if name == "uv.lock":
        return [["uv", "lock", "--upgrade"]]
    if name == "poetry.lock":
        return [["poetry", "update", "--lock", "--no-interaction", "--no-ansi"]]
    if name == "composer.lock":
        return [["composer", "update", "--no-install", "--no-interaction", "--no-scripts", "--ignore-platform-reqs"]]
    if name == "Cargo.lock":
        return [["cargo", "update"]]
    if name == "go.sum":
        return [["go", "get", "-u", "./..."]]
    if name == "Pipfile.lock":
        return [["pipenv", "update", "--dev"]]
    if name == "Gemfile.lock":
        return [["bundle", "lock", "--update"]]
    return []


def should_descend(directory: Path) -> bool:
    if directory.name in SKIP_DIRS:
        return False
    if directory.name.startswith(".") and directory.name not in DESCEND_DOT_DIRS:
        return False
    return True


def iter_repo_files(repo_path: Path) -> list[Path]:
    found: list[Path] = []

    def walk(directory: Path) -> None:
        try:
            children = sorted(directory.iterdir(), key=lambda item: item.name.lower())
        except OSError:
            return
        for child in children:
            if child.is_symlink():
                continue
            if child.is_dir():
                if should_descend(child):
                    walk(child)
                continue
            if child.is_file():
                found.append(child)

    walk(repo_path)
    return found


def pinned_node_major(spec: str) -> int | None:
    ranged = RANGE_PIN.fullmatch(spec.strip())
    if ranged and int(ranged.group(2)) == int(ranged.group(1)) + 1:
        return int(ranged.group(1))
    match = re.fullmatch(r"(\d+)(?:\.\d+\.x|\.x)", spec.strip())
    if match:
        return int(match.group(1))
    return None


def discover_jobs(repo_path: Path, lts_major: int, lts_version: str) -> list[dict[str, Any]]:
    jobs: list[dict[str, Any]] = []
    old_majors: set[int] = set()
    files = iter_repo_files(repo_path)
    for path in files:
        if path.name == ".nvmrc":
            original = path.read_text(encoding="utf-8", errors="replace")
            updated = rewrite_nvmrc(original, lts_major, lts_version)
            if updated and updated != original:
                major_match = re.search(r"\d+", original)
                if major_match:
                    old_majors.add(int(major_match.group(0)))
                jobs.append({"kind": "write", "path": path, "after": updated, "label": path.relative_to(repo_path).as_posix()})
        elif path.name == "package.json":
            original = path.read_text(encoding="utf-8", errors="replace")
            match = ENGINE_NODE.search(original)
            updated = rewrite_package_engines(original, lts_major, lts_version)
            if updated and updated != original and match:
                major = pinned_node_major(match.group(2))
                if major is not None:
                    old_majors.add(major)
                jobs.append({"kind": "write", "path": path, "after": updated, "label": path.relative_to(repo_path).as_posix()})
    if old_majors:
        for path in files:
            if path.name not in INSTRUCTION_NAMES:
                continue
            original = path.read_text(encoding="utf-8", errors="replace")
            updated = rewrite_instruction_text(original, old_majors, lts_major, lts_version)
            if updated != original:
                jobs.append({"kind": "write", "path": path, "after": updated, "label": path.relative_to(repo_path).as_posix()})
    seen_locks: set[Path] = set()
    for path in files:
        if path.name in JS_LOCKS:
            chosen = choose_js_lock(path.parent)
            if chosen is None or chosen in seen_locks or chosen != path:
                continue
            seen_locks.add(chosen)
            commands = lock_commands(chosen)
        elif path.name in OTHER_LOCKS:
            commands = lock_commands(path)
            chosen = path
        else:
            continue
        if not commands:
            jobs.append({"kind": "skip", "path": path, "label": path.relative_to(repo_path).as_posix(), "reason": "unsupported lockfile"})
            continue
        jobs.append(
            {
                "kind": "command",
                "path": chosen,
                "commands": commands,
                "cwd": chosen.parent,
                "label": chosen.relative_to(repo_path).as_posix(),
            }
        )
    return jobs


def default_runner(command: list[str], cwd: Path) -> tuple[int, str]:
    completed = subprocess.run(
        command,
        cwd=cwd,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=900,
        check=False,
    )
    output = ((completed.stdout or "") + (completed.stderr or ""))[-4000:]
    return int(completed.returncode), output


def default_tool(name: str) -> str | None:
    return shutil.which(name)


def apply_job(job: dict[str, Any], *, runner: Runner, tool: Callable[[str], str | None]) -> dict[str, Any]:
    label = str(job["label"])
    if job["kind"] == "skip":
        return {"label": label, "status": "skipped", "reason": job.get("reason", "skipped")}
    if job["kind"] == "write":
        Path(job["path"]).write_text(str(job["after"]), encoding="utf-8")
        return {"label": label, "status": "updated"}
    for command in job["commands"]:
        executable = tool(str(command[0]))
        if not executable:
            return {"label": label, "status": "failed", "reason": f"{command[0]} is not on PATH"}
        code, output = runner([executable, *command[1:]], Path(job["cwd"]))
        if code != 0:
            reason = output.strip().splitlines()[-1] if output.strip() else f"exit {code}"
            return {"label": label, "status": "failed", "reason": reason[:300]}
    return {"label": label, "status": "updated"}


def upgrade_repository_lockfiles(
    *,
    repositories_path: Path,
    reports_dir: Path,
    config_path: Path,
    apply: bool,
    confirm_repo_write: bool,
    strict: bool = False,
    runner: Runner = default_runner,
    tool: Callable[[str], str | None] = default_tool,
    node_lts: tuple[int, str] | None = None,
    lts_fetcher: Callable[[], tuple[int, str]] = fetch_node_lts,
    progress_live: bool | None = None,
) -> dict[str, Any]:
    config = read_toml(config_path)
    if apply and not confirm_repo_write:
        raise RuntimeError("--apply requires --confirm-repo-write")
    if apply and not bool(config.get("allow_other_repository_writes", False)):
        raise RuntimeError("other repository writes are disabled by config/context-optimization.toml")

    lts_error = ""
    if node_lts is None:
        try:
            node_lts = lts_fetcher()
        except (OSError, ValueError, KeyError, json.JSONDecodeError, TimeoutError) as exc:
            lts_error = str(exc)
            node_lts = None
    lts_major = node_lts[0] if node_lts else None
    lts_version = node_lts[1] if node_lts else ""

    from scripts.lib.operator_progress import OperatorProgress, emit

    repositories = load_repository_registry(repositories_path)
    planned: list[tuple[str, list[dict[str, Any]]]] = []
    for repo in repositories:
        repo_id = str(repo.get("id", ""))
        repo_path = Path(str(repo.get("path", "")))
        if is_third_party_reference(repo):
            planned.append((repo_id, [{"kind": "skip", "label": repo_id, "reason": "third-party reference"}]))
            continue
        if not repo_path.is_dir():
            planned.append((repo_id, [{"kind": "skip", "label": repo_id, "reason": "repository path missing"}]))
            continue
        if lts_major is None:
            jobs = [job for job in discover_jobs(repo_path, 0, "0.0.0") if job["kind"] == "command" or job.get("reason")]
        else:
            jobs = discover_jobs(repo_path, lts_major, lts_version)
        if not jobs:
            jobs = [{"kind": "skip", "label": repo_id, "reason": "no lockfiles"}]
        planned.append((repo_id, jobs))

    total = sum(len(jobs) for _, jobs in planned)
    results: list[dict[str, Any]] = []
    with OperatorProgress("lockfile upgrade", total, live=progress_live) as progress:
        if lts_version:
            emit(f"Node Active LTS used for single-major pins: {lts_version}", "phase")
        elif lts_error:
            emit(f"Node LTS lookup failed; runtime pins left unchanged: {lts_error}", "warn")
        for repo_id, jobs in planned:
            for job in jobs:
                label = f"{repo_id}: {job['label']}"
                progress.set_item(label)
                emit(f"Start {label}", "start")
                if not apply:
                    status = "preview"
                    reason = str(job.get("reason", ""))
                    results.append({"id": repo_id, "label": job["label"], "status": status, "reason": reason})
                    emit(f"Preview {label}", "phase")
                    progress.finish(saved=True)
                    continue
                if job["kind"] == "skip":
                    reason = str(job.get("reason", "skipped"))
                    intentional = reason in {"third-party reference", "no lockfiles", "repository path missing"}
                    results.append({"id": repo_id, "label": job["label"], "status": "skipped", "reason": reason})
                    if intentional:
                        emit(f"Skipped {label}: {reason}", "dim")
                        progress.finish(saved=True)
                    else:
                        emit(f"Deferred {label}: {reason}", "warn")
                        progress.finish(saved=False)
                    continue
                outcome = apply_job(job, runner=runner, tool=tool)
                outcome["id"] = repo_id
                results.append(outcome)
                if outcome["status"] == "updated":
                    emit(f"Saved {label}", "ok")
                    progress.finish(saved=True)
                else:
                    emit(f"Deferred {label}: {outcome.get('reason', outcome['status'])}", "warn")
                    progress.finish(saved=False)

    failed = [item for item in results if item["status"] == "failed"]
    report_lines = [
        "# Repository lockfile upgrade",
        "",
        f"Generated: {utc_now()}",
        "",
        f"- Apply mode: {str(apply).lower()}",
        f"- Node Active LTS: {lts_version or 'unavailable'}",
        f"- Updated: {sum(1 for item in results if item['status'] == 'updated')}",
        f"- Failed: {len(failed)}",
        f"- Skipped: {sum(1 for item in results if item['status'] == 'skipped')}",
        "",
    ]
    for item in results:
        reason = f" — {item['reason']}" if item.get("reason") else ""
        report_lines.append(f"- `{item['id']}` `{item['label']}`: {item['status']}{reason}")
    reports_dir.mkdir(parents=True, exist_ok=True)
    report_path = reports_dir / "lockfile-upgrade.md"
    write_text(report_path, "\n".join(report_lines))
    return {
        "generated_at": utc_now(),
        "apply": apply,
        "node_lts": lts_version,
        "results": results,
        "failed": len(failed),
        "report": str(report_path),
        "strict_failure": bool(strict and failed),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Upgrade lockfiles and single-major Node pins in owned registered repositories.")
    parser.add_argument("--repositories", type=Path, default=REPO_ROOT / "config" / "repositories.toml")
    parser.add_argument("--reports-dir", type=Path, default=REPO_ROOT / "reports")
    parser.add_argument("--config", type=Path, default=REPO_ROOT / "config" / "context-optimization.toml")
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--confirm-repo-write", action="store_true")
    parser.add_argument("--strict", action="store_true", help="Return failure when any lockfile command fails.")
    args = parser.parse_args()
    from scripts.lib.console_style import cprint

    try:
        result = upgrade_repository_lockfiles(
            repositories_path=args.repositories,
            reports_dir=args.reports_dir,
            config_path=args.config,
            apply=args.apply,
            confirm_repo_write=args.confirm_repo_write,
            strict=args.strict,
        )
    except RuntimeError as exc:
        cprint(f"ERROR: {exc}", "fail")
        return 2
    cprint(f"Lockfile upgrade mode: {'apply' if args.apply else 'preview'}", "phase")
    cprint(f"Report: {result['report']}", "dim")
    if result["strict_failure"]:
        cprint(f"ERROR: {result['failed']} lockfile upgrade(s) failed.", "fail")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

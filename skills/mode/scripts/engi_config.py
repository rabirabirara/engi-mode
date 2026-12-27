"""Sets up engi's config folder from the plugin's defaults, and lists what is in it."""

import argparse
import difflib
import hashlib
import os
import re
import sys
from collections.abc import Callable
from pathlib import Path

OK, ERROR = 0, 2

PLUGIN = Path(__file__).resolve().parents[3]
DEFAULTS = PLUGIN / "defaults"
SEEN = ".defaults"  # in the config folder: each default as setup last saw it

# For each kind of file, the fields it must have and those it may have.
FIELDS = {
    "roles": (("name", "kind", "does", "never"), ("when", "agent", "readOnly")),
    "playbooks": (("name", "description"), ()),
    "principles": (("name", "description"), ()),
}
FIELD = re.compile(r"([A-Za-z][\w-]*):(?:\s+(.*))?$")


class ConfigError(Exception):
    """An expected error. The message is shown to the user."""


class Parser(argparse.ArgumentParser):
    def error(self, message: str):
        self.exit(ERROR, f"engi_config: {message}\n")


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="backslashreplace", newline="\n")
    args = _parse(argv)
    config = Path(os.path.abspath(os.path.expanduser(os.environ.get("ENGI_CONFIG_DIR") or "~/.config/engi")))
    try:
        return args.run(config, args)
    except (ConfigError, OSError) as error:
        print(f"engi_config: {error}", file=sys.stderr)
        return ERROR


def _parse(argv: list[str] | None) -> argparse.Namespace:
    parser = Parser(prog="engi_config.py", description=__doc__)
    commands = parser.add_subparsers(metavar="command", required=True)

    setup = commands.add_parser("setup", help="install and update the defaults")
    setup.set_defaults(run=run_setup)

    resolve = commands.add_parser("resolve", help="settle a conflict that setup reported")
    resolve.add_argument("name", help="the file, such as roles/manager.md")
    resolve.add_argument("--version", required=True, help="the version of the new default, as setup printed it")
    choice = resolve.add_mutually_exclusive_group(required=True)
    choice.add_argument("--merged", metavar="path", help="put this merged file in place of the user's version")
    choice.add_argument("--keep", action="store_true", help="keep the user's version as it is")
    resolve.set_defaults(run=run_resolve)

    show = commands.add_parser("list", help="list roles, playbooks and principles, and any problem")
    show.add_argument("kinds", nargs="*", metavar="kind", help="roles, playbooks or principles (default: all)")
    show.add_argument("--defaults", action="store_true", help="list the plugin's defaults, not the config folder")
    show.set_defaults(run=run_list)

    return parser.parse_args(argv)


# Setup


def run_setup(config: Path, args: argparse.Namespace) -> int:
    new = _plugin_defaults()
    _check_folders(config)
    seen = config / SEEN
    old = _contents(seen)
    seen.mkdir(parents=True, exist_ok=True)
    unchanged = 0
    conflicts = []
    for name in sorted(new | old):
        path = config / name
        try:
            # A link that leads nowhere exists, but can't be read.
            mine = path.read_bytes() if os.path.lexists(path) else None
        except OSError as error:
            print(f"kept       {name}: can't be read ({error.strerror})")
            continue
        was, now = old.get(name), new.get(name)

        if now is None:
            if mine == was:
                path.unlink()
                print(f"removed    {name}: no longer a default, and you hadn't edited it")
            elif mine is not None:
                print(f"kept       {name}: no longer a default. You edited it, so it stays")
            (seen / name).unlink()
            continue

        if mine == now:
            unchanged += 1
        elif mine is None and was is None:
            _write(path, now)
            print(f"installed  {name}")
        elif mine is None:
            print(f"deleted    {name}: you deleted it, so it stays deleted")
        elif mine == was:
            _write(path, now)
            print(f"updated    {name}")
        elif was is None:
            print(f"kept       {name}: your own file has the name of a default, and is used instead")
        elif was == now:
            print(f"edited     {name}: your version stays")
        else:
            print(f"conflict   {name}: you edited it, and the default changed too. Your version stays until this is resolved")
            conflicts.append(name)
            continue  # seen only once it is resolved, so that the old default is still there to merge with
        if was != now:
            _write(seen / name, now)

    print(f"unchanged  {unchanged} files")
    print(f"Config: {config}")
    for name in conflicts:
        print(f"\nOld default: {seen / name}")
        print(f"New default: {DEFAULTS / name} (version {_version(new[name])})")
        print(f"Your version: {config / name}")
        print(_diff(name, old[name], new[name]))
    return OK


def run_resolve(config: Path, args: argparse.Namespace) -> int:
    new = _plugin_defaults()
    _check_folders(config)
    name, path = args.name, config / args.name
    was, now = _contents(config / SEEN).get(name), new.get(name)
    mine = _contents(config).get(name)
    if None in (was, now, mine) or was == now or mine in (was, now):
        raise ConfigError(f"no conflict to resolve in {name}. Run setup to see what there is")
    if args.version != _version(now):
        raise ConfigError(f"the default of {name} isn't version {args.version}. Run setup again. Nothing was changed")
    if not args.keep:
        merged = Path(args.merged)
        fields, faults = _check(merged, name.split("/")[0])
        if fields is None:
            raise ConfigError(f"{merged}: {'; '.join(faults)}. Nothing was changed")
        _write(path, merged.read_bytes())
    _write(config / SEEN / name, now)
    print(f"{'kept' if args.keep else 'merged'}  {name}")
    return OK


def _plugin_defaults() -> dict[str, bytes]:
    found = _contents(DEFAULTS)
    if "roles/manager.md" not in found:  # else every default would look as if it had been dropped
        raise ConfigError(f"the plugin's defaults are missing or incomplete: {DEFAULTS}. Nothing was changed")
    return found


def _check_folders(config: Path) -> None:
    """Stop if a folder can't be reached, else its files would look as if they never existed or were deleted.

    Only the config folder and those inside it may be absent, and `~/.config`, which setup creates.
    """
    for folder in reversed(config.parents):
        if not _reachable(folder, os.stat) and os.environ.get("ENGI_CONFIG_DIR"):
            raise _unreachable(folder, "it doesn't exist")
    for root in (config, config / SEEN):
        for folder in (root, *(root / kind for kind in FIELDS)):
            _reachable(folder, os.listdir)


def _reachable(folder: Path, look: Callable[[str], object]) -> bool:
    """False if the folder is absent. Any other reason why it can't be read is an error."""
    try:
        look(os.path.join(folder, "."))  # the "." also needs the right to open files in the folder
    except FileNotFoundError:
        if folder.is_symlink():
            raise _unreachable(folder, "a link that leads nowhere") from None
        return False
    except OSError as error:
        raise _unreachable(folder, error.strerror) from None
    return True


def _unreachable(folder: Path, reason: str) -> ConfigError:
    return ConfigError(f"can't be read as a folder: {folder} ({reason}). Nothing was changed")


def _contents(folder: Path) -> dict[str, bytes]:
    """The content of each file, by its short path, such as `roles/manager.md`."""
    return {f"{kind}/{path.name}": path.read_bytes() for kind in FIELDS for path in (folder / kind).glob("*.md")}


def _write(path: Path, content: bytes) -> None:
    """Replace a file in one step. A link is followed, so that it stays a link."""
    path = Path(os.path.realpath(path))
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(f".{path.name}.{os.getpid()}.tmp")
    temporary.write_bytes(content)
    temporary.replace(path)


def _version(content: bytes) -> str:
    return hashlib.sha256(content).hexdigest()[:12]


def _diff(name: str, was: bytes, now: bytes) -> str:
    before, after = (content.decode("utf-8", "replace").splitlines() for content in (was, now))
    return "\n".join(difflib.unified_diff(before, after, f"old default {name}", f"new default {name}", lineterm=""))


# List


def run_list(config: Path, args: argparse.Namespace) -> int:
    for kind in args.kinds:
        if kind not in FIELDS:
            raise ConfigError(f"no such kind: {kind}. Use roles, playbooks or principles")
    if not args.defaults:
        _check_folders(config)
    state = _setup_state(config)
    if args.defaults:
        root = DEFAULTS
        print(f"Defaults: {root}")
    else:
        root = config
        print(f"Config: {root}")
        print(f"Setup: {state}")

    problems = []
    for kind in args.kinds or FIELDS:
        print(f"\n## {kind}")
        folder = root / kind
        for path in sorted(folder.iterdir()) if folder.is_dir() else ():
            if path.name.startswith("."):
                continue
            fields, faults = _check(path, kind)
            problems += [f"{kind}/{path.name}: {fault}" for fault in faults]
            if fields is None:
                continue
            if kind == "roles":
                fields["agent"] = _agent(fields)
            print(f"- {fields.pop('name')}")
            for key, value in fields.items():
                print(f"  {key}: {value}")
            print(f"  file: {path}")
    if problems:
        print("\n## Problems")
        for problem in problems:
            print(f"- {problem}")
    return OK


def _setup_state(config: Path) -> str:
    old = _contents(config / SEEN)
    if "roles/manager.md" not in old:
        return "never run. Run setup before anything else"
    new = _plugin_defaults()
    changed = sorted(name for name in new | old if new.get(name) != old.get(name))
    return f"new defaults to take in: {', '.join(changed)}" if changed else "up to date"


def _agent(fields: dict[str, str]) -> str:
    """The agent definition to spawn a role with."""
    if fields.get("agent"):
        return fields["agent"]
    if fields["kind"] == "manager":
        return "engi:manager"
    name = fields["name"]
    # The manager's definition can spawn agents, so a drone never gets it.
    if name != "manager" and (PLUGIN / "agents" / f"{name}.md").is_file():
        return f"engi:{name}"
    return "engi:drone"


def _check(path: Path, kind: str) -> tuple[dict[str, str] | None, list[str]]:
    """The fields, or None if the file can't be used, and what is wrong with it."""
    if path.suffix != ".md" or path.is_dir():
        return None, [f"not used: only {kind}/<name>.md files are read"]
    try:
        fields = _frontmatter(path.read_bytes().decode("utf-8-sig"))
    except (ConfigError, OSError, UnicodeDecodeError) as error:
        return None, [f"not used: {error}"]
    required, optional = FIELDS[kind]
    faults = [f"`{key}:` is missing or empty" for key in required if not fields.get(key)]
    if fields.get("name") and fields["name"] != path.stem:
        faults.append(f"`name: {fields['name']}` differs from the file's name")
    if kind == "roles" and fields.get("kind") and fields["kind"] not in ("drone", "manager"):
        faults.append(f"`kind: {fields['kind']}` must be drone or manager")
    if faults:
        return None, [f"not used: {fault}" for fault in faults]
    unknown = [key for key in fields if key not in required + optional]
    return fields, [f"used, but the field `{key}` is unknown and ignored" for key in unknown]


def _frontmatter(text: str) -> dict[str, str]:
    lines = text.splitlines()
    if not lines or lines[0].rstrip() != "---":
        raise ConfigError("it doesn't start with frontmatter, a block between two `---` lines")
    fields = {}
    for number, line in enumerate(lines[1:], 2):
        if line.rstrip() == "---":
            return fields
        if not line.strip() or line.startswith("#"):
            continue
        match = FIELD.match(line)
        if not match:
            raise ConfigError(f"line {number} isn't `field: value` on one line")
        key, value = match[1], (match[2] or "").strip()
        if key in fields:
            raise ConfigError(f"`{key}:` is there twice")
        if value.startswith(('"', "'")):
            quoted = re.match(r"""(["'])(.*)\1\s*(#.*)?$""", value)
            if not quoted:
                raise ConfigError(f"line {number} has a quote that isn't closed")
            value = quoted[2]
        else:
            value = re.sub(r"(^|\s+)#.*$", "", value)
            if value.startswith((">", "|", "[", "{", "&", "*")):
                raise ConfigError(f"line {number}: write the value as plain text on one line")
        fields[key] = value
    raise ConfigError("the frontmatter has no closing `---` line")


if __name__ == "__main__":
    sys.exit(main())

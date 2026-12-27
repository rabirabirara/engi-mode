import hashlib
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

PLUGIN = Path(__file__).resolve().parent.parent
SCRIPT = "skills/mode/scripts/engi_config.py"

ROLE = "---\nname: {name}\nkind: drone\ndoes: Helps\nnever: Harms\n---\n\n# Role\n"
PLAYBOOK = "---\nname: {name}\ndescription: Do it\n---\n"


class TempCase(unittest.TestCase):
    """Gives each test its own config folder, and a copy of the plugin whose defaults it can change."""

    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.base = Path(os.path.realpath(temporary.name))
        self.config, self.plugin = self.base / "config", self.base / "plugin"
        self.defaults, self.seen = self.plugin / "defaults", self.config / ".defaults"
        for folder in ("defaults", "agents", "skills/mode/scripts"):
            shutil.copytree(PLUGIN / folder, self.plugin / folder)

    def run_script(self, *args, stdout=subprocess.PIPE, **env):
        env = os.environ | {"ENGI_CONFIG_DIR": str(self.config), "HOME": str(self.base)} | env
        return subprocess.run(
            [sys.executable, str(self.plugin / SCRIPT), *args],
            cwd=self.base, env=env, stdout=stdout, stderr=subprocess.PIPE, encoding="utf-8", timeout=60,
        )

    def output(self, *args, **env):
        result = self.run_script(*args, **env)
        self.assertEqual((result.returncode, result.stderr), (0, ""))
        return result.stdout

    def assert_error(self, result, text):
        self.assertEqual((result.returncode, result.stdout), (2, ""))
        self.assertRegex(result.stderr, r"\Aengi_config: .*\n\Z")
        self.assertIn(text, result.stderr)

    def put(self, name, text, root=None):
        path = (root or self.config) / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def assert_stops_on_unreadable_folder(self, command):
        """Put a link that leads nowhere, then a file, in the place of each folder in turn."""
        for name in (".", "roles", "playbooks", "principles", ".defaults", ".defaults/roles"):
            for fault in ("link", "file"):
                if fault == "link" and os.name == "nt":  # links need extra rights on Windows
                    continue
                with self.subTest(folder=name, fault=fault):
                    folder, away, gone = self.config / name, self.base / "away", self.base / "gone"
                    folder.rename(away)
                    if fault == "link":
                        folder.symlink_to(gone)
                        reason = "a link that leads nowhere"
                    else:
                        folder.write_text("x")
                        reason = ""  # the system's own words
                    try:
                        self.assert_error(self.run_script(command), f"can't be read as a folder: {folder} ({reason}")
                        self.assertFalse(gone.exists())
                    finally:
                        folder.unlink()
                        away.rename(folder)

    def names(self):
        """The short path of every default."""
        return sorted(path.relative_to(self.defaults).as_posix() for path in self.defaults.glob("*/*.md"))


def state(folder):
    """The content and modification time of every file."""
    return {p: (p.read_bytes(), p.stat().st_mtime_ns) for p in folder.rglob("*") if p.is_file()}


class Setup(TempCase):
    """The setup table: the user's file, the default, and the default as setup last saw it."""

    NAME = "roles/builder.md"

    def setUp(self):
        super().setUp()
        self.mine, self.default, self.copy = (root / self.NAME for root in (self.config, self.defaults, self.seen))

    def setup_reports(self, *lines, unchanged):
        """Run setup, and check every line up to the diffs."""
        report, _, diffs = self.output("setup").partition("\n\n")
        self.assertEqual(
            report.rstrip("\n").splitlines(), [*lines, f"unchanged  {unchanged} files", f"Config: {self.config}"]
        )
        return diffs

    def change_default(self, text="new default\n"):
        self.default.write_text(text, encoding="utf-8")

    def assert_seen_is_current(self):
        for name in self.names():
            self.assertEqual((self.seen / name).read_bytes(), (self.defaults / name).read_bytes(), name)

    def test_missing_and_never_seen_is_installed(self):
        names = self.names()
        self.assertEqual(len(names), 17)
        self.setup_reports(*(f"installed  {name}" for name in names), unchanged=0)
        for name in names:
            self.assertEqual((self.config / name).read_bytes(), (self.defaults / name).read_bytes(), name)
        self.assert_seen_is_current()
        self.assertEqual(len(state(self.config)), 34)

    def test_second_run_changes_nothing(self):
        self.output("setup")
        before = state(self.config)
        self.setup_reports(unchanged=17)
        self.assertEqual(state(self.config), before)

    def test_same_as_the_default_is_unchanged(self):
        self.output("setup")
        self.change_default()
        self.mine.write_bytes(self.default.read_bytes())
        self.setup_reports(unchanged=17)
        self.assert_seen_is_current()

    def test_untouched_file_is_updated(self):
        self.output("setup")
        self.change_default()
        self.setup_reports(f"updated    {self.NAME}", unchanged=16)
        self.assertEqual(self.mine.read_text(), "new default\n")
        self.assert_seen_is_current()

    def test_edited_file_stays(self):
        self.output("setup")
        self.mine.write_text("mine\n")
        before = state(self.config)
        self.setup_reports(f"edited     {self.NAME}: your version stays", unchanged=16)
        self.assertEqual(state(self.config), before)

    def resolve(self, name, *choice, version=None):
        path = self.defaults / name
        version = version or (hashlib.sha256(path.read_bytes()).hexdigest()[:12] if path.exists() else "none")
        return self.run_script("resolve", name, "--version", version, *choice)

    def assert_resolves(self, *choice, says):
        result = self.resolve(self.NAME, *choice)
        self.assertEqual((result.returncode, result.stdout, result.stderr), (0, f"{says}  {self.NAME}\n", ""))

    def make_conflict(self):
        self.change_default(ROLE.format(name="builder") + "old line\n")
        self.output("setup")
        self.mine.write_text(ROLE.format(name="builder") + "mine\n")
        self.change_default(ROLE.format(name="builder") + "new line\n")

    def test_conflict_is_shown_until_it_is_resolved(self):
        self.make_conflict()
        before = state(self.config)
        version = hashlib.sha256(self.default.read_bytes()).hexdigest()[:12]
        for _ in range(2):
            diffs = self.setup_reports(
                f"conflict   {self.NAME}: you edited it, and the default changed too. "
                "Your version stays until this is resolved",
                unchanged=16,
            )
            self.assertTrue(diffs.startswith(
                f"Old default: {self.copy}\nNew default: {self.default} (version {version})\nYour version: {self.mine}\n"
                f"--- old default {self.NAME}\n+++ new default {self.NAME}\n"
            ), diffs)
            self.assertTrue(diffs.endswith("-old line\n+new line\n"), diffs)
            self.assertEqual(state(self.config), before)
            self.assertIn(f"\nSetup: new defaults to take in: {self.NAME}\n", self.output("list"))

    def assert_resolved(self, text):
        self.assertTrue(self.mine.read_text().endswith(text))
        self.assert_seen_is_current()
        self.assertEqual(self.setup_reports(f"edited     {self.NAME}: your version stays", unchanged=16), "")
        self.assertIn("\nSetup: up to date\n", self.output("list"))

    def test_resolve_with_a_merged_file(self):
        self.make_conflict()
        merged = self.put("draft/builder.md", ROLE.format(name="builder") + "mine\nnew line\n", self.base)
        self.assert_resolves("--merged", str(merged), says="merged")
        self.assert_resolved("mine\nnew line\n")

    def test_resolve_by_keeping(self):
        self.make_conflict()
        self.assert_resolves("--keep", says="kept")
        self.assert_resolved("mine\n")

    def test_later_change_after_keeping_is_a_new_conflict(self):
        self.make_conflict()
        self.assert_resolves("--keep", says="kept")
        self.change_default(ROLE.format(name="builder") + "newer line\n")
        self.assertIn("\n-new line\n+newer line\n", self.output("setup"))

    def test_resolve_refuses_a_broken_merge(self):
        self.make_conflict()
        before = state(self.config)
        for name, text in (("builder.md", "no frontmatter\n"), ("other.md", ROLE.format(name="builder"))):
            with self.subTest(name=name):
                merged = self.put(f"draft/{name}", text, self.base)
                self.assert_error(self.resolve(self.NAME, "--merged", str(merged)), "Nothing was changed")
        for path in (str(self.base / "missing.md"), ""):
            self.assert_error(self.resolve(self.NAME, "--merged", path), "Nothing was changed")
        self.assertEqual(state(self.config), before)

    def test_resolve_refuses_a_default_that_setup_did_not_show(self):
        self.make_conflict()
        shown = hashlib.sha256(self.default.read_bytes()).hexdigest()[:12]
        self.change_default(ROLE.format(name="builder") + "newer line\n")
        before = state(self.config)
        self.assert_error(self.resolve(self.NAME, "--keep", version=shown), "Run setup again")
        self.assertEqual(state(self.config), before)
        self.assertIn("\n-old line\n+newer line\n", self.output("setup"))

    def test_resolve_needs_a_conflict_and_a_choice(self):
        self.output("setup")
        self.assert_error(self.resolve(self.NAME, "--keep"), "no conflict")
        self.assert_error(self.resolve("roles/none.md", "--keep"), "no conflict")
        self.mine.write_text("mine\n")
        self.assert_error(self.resolve(self.NAME, "--keep"), "no conflict")
        self.make_conflict()
        self.assert_error(self.resolve(self.NAME), "required")
        self.assert_error(self.run_script("resolve", self.NAME, "--keep"), "--version")
        self.mine.unlink()
        self.assert_error(self.resolve(self.NAME, "--keep"), "no conflict")

    def test_own_file_with_the_name_of_a_default_stays(self):
        self.put(self.NAME, "mine\n")
        report = self.output("setup")
        self.assertIn(f"kept       {self.NAME}: your own file has the name of a default", report)
        self.assertEqual(report.count("installed  "), 16)
        self.assertEqual(self.mine.read_text(), "mine\n")
        self.assert_seen_is_current()

    def test_deleted_file_stays_deleted(self):
        self.output("setup")
        self.mine.unlink()
        line = f"deleted    {self.NAME}: you deleted it, so it stays deleted"
        self.setup_reports(line, unchanged=16)
        self.change_default()
        self.setup_reports(line, unchanged=16)
        self.assertFalse(self.mine.exists())
        self.assert_seen_is_current()

    def test_untouched_file_that_is_no_longer_a_default_is_removed(self):
        self.output("setup")
        self.default.unlink()
        self.setup_reports(
            f"removed    {self.NAME}: no longer a default, and you hadn't edited it", unchanged=16
        )
        self.assertFalse(self.mine.exists())
        self.assertFalse(self.copy.exists())

    def test_edited_file_that_is_no_longer_a_default_stays(self):
        self.output("setup")
        self.mine.write_text("mine\n")
        self.default.unlink()
        self.setup_reports(
            f"kept       {self.NAME}: no longer a default. You edited it, so it stays", unchanged=16
        )
        self.assertEqual(self.mine.read_text(), "mine\n")
        self.assertFalse(self.copy.exists())
        self.setup_reports(unchanged=16)

    def test_deleted_file_that_is_no_longer_a_default_is_forgotten(self):
        self.output("setup")
        self.mine.unlink()
        self.default.unlink()
        self.setup_reports(unchanged=16)
        self.assertFalse(self.copy.exists())
        self.change_default("back\n")
        self.setup_reports(f"installed  {self.NAME}", unchanged=16)
        self.assertEqual(self.mine.read_text(), "back\n")

    def test_file_that_cannot_be_read_is_left_alone(self):
        self.output("setup")
        self.mine.unlink()
        self.mine.mkdir()  # fails for every user, also for root
        before = state(self.config)
        for change in (lambda: None, self.change_default, self.default.unlink):
            change()
            report = self.output("setup")
            self.assertRegex(report, rf"(?m)^kept       {self.NAME}: can't be read \(.+\)$")
            self.assertIn("unchanged  16 files", report)
            self.assertEqual(state(self.config), before)
        self.assertTrue(self.mine.is_dir())

    @unittest.skipIf(os.name == "nt", "links need extra rights on Windows")
    def test_link_that_leads_nowhere_is_left_alone(self):
        self.output("setup")
        target = self.base / "dotfiles.md"
        self.mine.rename(target)
        self.mine.symlink_to(target)
        away = target.rename(self.base / "away.md")
        self.change_default()
        before = state(self.config)
        report = self.output("setup")
        self.assertRegex(report, rf"(?m)^kept       {self.NAME}: can't be read \(.+\)$")
        self.assertEqual(state(self.config), before)
        self.assertFalse(target.exists())
        away.rename(target)
        self.setup_reports(f"updated    {self.NAME}", unchanged=16)

    def test_folder_that_cannot_be_read_stops_setup(self):
        self.output("setup")
        self.mine.write_text("mine\n")
        self.change_default()
        self.put("roles/reviewer.md", "new default\n", self.defaults)
        before = state(self.base)
        self.assert_stops_on_unreadable_folder("setup")
        self.assertEqual(state(self.base), before)
        self.setup_reports(
            f"conflict   {self.NAME}: you edited it, and the default changed too. Your version stays until this is resolved",
            "updated    roles/reviewer.md",
            unchanged=15,
        )

    @unittest.skipIf(os.name == "nt" or os.geteuid() == 0, "permissions don't stop this user")
    def test_folder_without_permission_stops_setup_and_list(self):
        self.output("setup")
        folder = self.config / "roles"
        self.addCleanup(folder.chmod, 0o700)
        for mode in (0o000, 0o400, 0o100):
            folder.chmod(mode)
            for command in ("setup", "list"):
                with self.subTest(mode=oct(mode), command=command):
                    self.assert_error(self.run_script(command), f"can't be read as a folder: {folder} (")

    def test_unreachable_place_for_the_config_folder_stops_setup_and_list(self):
        faults = {"absent": lambda path: None, "file": lambda path: path.write_text("x")}
        if os.name != "nt":  # links need extra rights on Windows
            faults["link"] = lambda path: path.symlink_to(self.base / "gone")
        for fault, make in faults.items():
            place = self.base / fault
            make(place)
            before = state(self.base)
            for config in (place / "engi", place / "deeper/engi"):
                for command in ("setup", "list"):
                    with self.subTest(fault=fault, config=config, command=command):
                        result = self.run_script(command, ENGI_CONFIG_DIR=str(config))
                        self.assert_error(result, f"can't be read as a folder: {place} (")
            self.assertEqual(state(self.base), before)

    @unittest.skipIf(os.name == "nt", "links need extra rights on Windows")
    def test_default_location_below_a_link_that_leads_nowhere(self):
        (self.base / ".config").symlink_to(self.base / "gone")
        for command in ("setup", "list"):
            with self.subTest(command=command):
                result = self.run_script(command, ENGI_CONFIG_DIR="")
                self.assert_error(result, f"can't be read as a folder: {self.base / '.config'} (a link that leads nowhere)")

    def test_folder_that_is_absent_counts_as_deleted(self):
        self.output("setup")
        shutil.rmtree(self.config / "roles")
        deleted = [name for name in self.names() if name.startswith("roles/")]
        self.setup_reports(
            *(f"deleted    {name}: you deleted it, so it stays deleted" for name in deleted), unchanged=12
        )
        self.assertFalse((self.config / "roles").exists())
        self.assertIn("Setup: up to date\n\n## roles\n\n## playbooks\n", self.output("list"))

    def test_file_is_replaced_in_one_step(self):
        self.output("setup")
        old = self.mine.read_bytes()
        os.link(self.mine, self.base / "old.md")  # writing into the file itself would change this one too
        self.change_default()
        self.setup_reports(f"updated    {self.NAME}", unchanged=16)
        self.assertEqual((self.base / "old.md").read_bytes(), old)

    def test_other_files_are_not_looked_at(self):
        own = [self.put("roles/mine.md", "x"), self.put("playbooks/notes.txt", "x"), self.put("other/a.md", "x")]
        before = state(self.config)
        report = self.output("setup")
        self.output("setup")
        for path in own:
            self.assertNotIn(path.name, report)
            self.assertEqual(state(self.config)[path], before[path])

    @unittest.skipIf(os.name == "nt", "links need extra rights on Windows")
    def test_link_is_followed(self):
        self.output("setup")
        target = self.base / "dotfiles.md"
        self.mine.rename(target)
        self.mine.symlink_to(target)
        self.change_default()
        self.setup_reports(f"updated    {self.NAME}", unchanged=16)
        self.assertTrue(self.mine.is_symlink())
        self.assertEqual(target.read_text(), "new default\n")

    def test_damaged_plugin_changes_nothing(self):
        (self.defaults / "roles/manager.md").unlink()
        self.assert_error(self.run_script("setup"), "defaults are missing or incomplete")
        self.assertFalse(self.config.exists())
        shutil.copy(PLUGIN / "defaults/roles/manager.md", self.defaults / "roles")
        self.output("setup")
        before = state(self.config)
        shutil.rmtree(self.defaults)
        self.assert_error(self.run_script("setup"), "defaults are missing or incomplete")
        self.assertEqual(state(self.config), before)

    def test_config_is_a_file(self):
        self.config.write_text("x")
        self.assert_error(self.run_script("setup"), str(self.config))

    def test_default_location(self):
        self.output("setup", ENGI_CONFIG_DIR="")
        self.assertTrue((self.base / ".config/engi/roles/manager.md").is_file())
        self.assertFalse(self.config.exists())


class List(TempCase):
    def problems(self):
        return self.output("list").partition("\n## Problems\n")[2].splitlines()

    def test_setup_state(self):
        never = f"Config: {self.config}\nSetup: never run. Run setup before anything else\n"
        self.put("roles/manager.md", ROLE.format(name="manager"))
        self.assertTrue(self.output("list").startswith(never))
        self.output("setup")
        self.assertTrue(self.output("list").startswith(f"Config: {self.config}\nSetup: up to date\n"))
        (self.defaults / "roles/builder.md").unlink()
        self.put("playbooks/design.md", "changed", self.defaults)
        self.put("principles/new.md", "new", self.defaults)
        self.assertIn(
            "\nSetup: new defaults to take in: "
            "playbooks/design.md, principles/new.md, roles/builder.md\n",
            self.output("list"),
        )

    def test_entries(self):
        self.put("roles/helper.md", ROLE.format(name="helper").replace("never:", "when: It fits: always\nnever:"))
        self.put("playbooks/tidy.md", PLAYBOOK.format(name="tidy"))
        self.put("principles/calm.md", PLAYBOOK.format(name="calm"))
        roles = (
            "\n## roles\n- helper\n  kind: drone\n  does: Helps\n  when: It fits: always\n  never: Harms\n"
            f"  agent: engi:drone\n  file: {self.config}/roles/helper.md\n"
        )
        playbooks = f"\n## playbooks\n- tidy\n  description: Do it\n  file: {self.config}/playbooks/tidy.md\n"
        principles = f"\n## principles\n- calm\n  description: Do it\n  file: {self.config}/principles/calm.md\n"
        head = f"Config: {self.config}\nSetup: never run. Run setup before anything else\n"
        self.assertEqual(self.output("list"), head + roles + playbooks + principles)
        self.assertEqual(self.output("list", "principles", "roles"), head + principles + roles)

    def test_defaults_are_valid(self):
        self.output("setup")
        listed = self.output("list")
        self.assertEqual(listed.count("\n  file: "), 17)
        self.assertNotIn("## Problems", listed)

    def test_agent(self):
        for name, change, agent in (
            ("own", "agent: engi-security", "engi-security"),
            ("lead", "kind: manager", "engi:manager"),
            ("boss", "kind: manager\nagent: my-boss", "my-boss"),
            ("reviewer", "kind: drone", "engi:reviewer"),
            ("manager", "kind: drone", "engi:drone"),
            ("helper", "agent:", "engi:drone"),
        ):
            with self.subTest(name):
                role = ROLE.format(name=name)
                if "kind:" in change:
                    role = role.replace("kind: drone", change)
                else:
                    role = role.replace("never:", f"{change}\nnever:")
                self.put(f"roles/{name}.md", role)
                entry = self.output("list", "roles").partition(f"- {name}\n")[2].partition("  file: ")[0]
                self.assertIn(f"  agent: {agent}\n", entry)

    def test_files_that_are_not_used(self):
        good = ROLE.format(name="x")
        for text, reason in (
            ("", "it doesn't start with frontmatter"),
            ("# Role\n", "it doesn't start with frontmatter"),
            ("---\nname: x\n", "the frontmatter has no closing `---` line"),
            (good.replace("does: Helps", "Helps"), "line 4 isn't `field: value` on one line"),
            (good.replace("does: Helps", "does: Helps\n  more"), "line 5 isn't `field: value` on one line"),
            (good.replace("never: Harms\n", ""), "`never:` is missing or empty"),
            (good.replace("Harms", ""), "`never:` is missing or empty"),
            (good.replace("Harms", "# nothing"), "`never:` is missing or empty"),
            (good.replace("Harms", "Harms\nnever: Harms"), "`never:` is there twice"),
            (good.replace("Harms", '"Harms'), "line 5 has a quote that isn't closed"),
            (good.replace("Harms", "'Harms"), "line 5 has a quote that isn't closed"),
            *((good.replace("Harms", f"{start} Harms"), "line 5: write the value as plain text on one line")
              for start in (">", "|", "[", "{", "&", "*")),
            (good.replace("name: x", "name: y"), "`name: y` differs from the file's name"),
            (good.replace("kind: drone", "kind: boss"), "`kind: boss` must be drone or manager"),
        ):
            with self.subTest(text):
                self.put("roles/x.md", text)
                (problem,) = self.problems()
                self.assertTrue(problem.startswith(f"- roles/x.md: not used: {reason}"), problem)
                self.assertNotIn("- x\n", self.output("list"))

    def test_every_fault_is_reported(self):
        self.put("playbooks/x.md", "---\nname: y\n---\n")
        self.assertEqual(
            self.problems(),
            [
                "- playbooks/x.md: not used: `description:` is missing or empty",
                "- playbooks/x.md: not used: `name: y` differs from the file's name",
            ],
        )

    def test_only_md_files_in_the_folder_are_used(self):
        self.put("roles/x.txt", ROLE.format(name="x"))
        self.put("roles/y.md/y.md", ROLE.format(name="y"))
        self.put("roles/.hidden.md", "")
        self.assertEqual(
            self.problems(),
            [
                "- roles/x.txt: not used: only roles/<name>.md files are read",
                "- roles/y.md: not used: only roles/<name>.md files are read",
            ],
        )

    def test_file_that_cannot_be_read(self):
        self.put("roles/x.md", "").write_bytes(b"---\nname: \xff\n---\n")
        (problem,) = self.problems()
        self.assertTrue(problem.startswith("- roles/x.md: not used: "), problem)

    @unittest.skipIf(os.name == "nt", "links need extra rights on Windows")
    def test_link_that_leads_nowhere(self):
        self.put("roles/x.md", "").unlink()
        (self.config / "roles/x.md").symlink_to(self.base / "gone")
        (problem,) = self.problems()
        self.assertTrue(problem.startswith("- roles/x.md: not used: "), problem)

    def test_folder_that_cannot_be_read_stops_list(self):
        self.output("setup")
        self.assert_stops_on_unreadable_folder("list")

    def test_unknown_field_is_reported_and_the_file_used(self):
        self.put("roles/x.md", ROLE.format(name="x").replace("never:", "whne: Always\nnever:"))
        self.assertEqual(self.problems(), ["- roles/x.md: used, but the field `whne` is unknown and ignored"])
        self.assertIn("- x\n", self.output("list"))

    def test_values(self):
        for written, value in (
            ("a # comment", "a"),
            ("a#b", "a#b"),
            ('"a # b"  # comment', "a # b"),
            ("'> a'", "> a"),
            ("a: b", "a: b"),
        ):
            with self.subTest(written):
                self.put("playbooks/x.md", PLAYBOOK.format(name="x").replace("Do it", written))
                self.assertIn(f"- x\n  description: {value}\n  file:", self.output("list", "playbooks"))

    def test_windows_line_ends_and_byte_order_mark(self):
        text = "\ufeff" + PLAYBOOK.format(name="x").replace("\n", "\r\n")
        self.put("playbooks/x.md", "").write_bytes(text.encode("utf-8"))
        self.assertIn("- x\n  description: Do it\n", self.output("list"))

    def test_plugin_defaults(self):
        listed = self.output("list", "--defaults")
        self.assertTrue(listed.startswith(f"Defaults: {self.defaults}\n\n## roles\n- builder\n"))
        files = [line.removeprefix("  file: ") for line in listed.splitlines() if line.startswith("  file: ")]
        self.assertEqual(sorted(files), [str(self.defaults / name) for name in self.names()])
        self.assertNotIn("Setup:", listed)
        self.assertNotIn("## Problems", listed)
        self.assertFalse(self.config.exists())
        self.assertNotIn("## roles", self.output("list", "principles", "--defaults"))

    def test_wrong_input(self):
        self.assert_error(self.run_script("list", "skills"), "no such kind: skills")
        self.assert_error(self.run_script("list", "--wrong"), "--wrong")
        self.assert_error(self.run_script(), "command")
        self.assertFalse(self.config.exists())


if __name__ == "__main__":
    unittest.main()

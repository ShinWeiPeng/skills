"""Linux desktop entries must launch under both ways launchers read Exec.

GLib unescapes the key-file string before shell parsing, as the Desktop Entry
specification requires; Thunar shell-parses the raw value. An Exec without
backslashes reads the same either way (SPEC-0074).
"""

import ctypes
import ctypes.util
import os
import shlex
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
ENTRIES = {
    "doc-coauthoring": ("Install Doc Coauthoring.desktop", "install-gui.sh"),
    "working-backwards": ("Install Working Backwards.desktop", "install-gui.sh"),
    "governed-engineering-skills": (
        "Install Governed Engineering Skills.desktop",
        "install-marketplace-gui.sh",
    ),
}


class GLib:
    def __init__(self):
        library = ctypes.util.find_library("glib-2.0")
        if not library:
            raise unittest.SkipTest("GLib unavailable")
        self.lib = glib = ctypes.CDLL(library)
        pointer, string = ctypes.c_void_p, ctypes.c_char_p
        glib.g_key_file_new.restype = pointer
        glib.g_key_file_load_from_file.argtypes = [pointer, string, ctypes.c_int, pointer]
        for name in ("g_key_file_get_string", "g_key_file_get_value"):
            getattr(glib, name).argtypes = [pointer, string, string, pointer]
            getattr(glib, name).restype = pointer
        glib.g_key_file_free.argtypes = [pointer]
        glib.g_free.argtypes = [pointer]
        glib.g_shell_parse_argv.argtypes = [
            string,
            ctypes.POINTER(ctypes.c_int),
            ctypes.POINTER(ctypes.POINTER(string)),
            pointer,
        ]
        glib.g_strfreev.argtypes = [ctypes.POINTER(string)]

    def exec_values(self, desktop):
        """Return (specification string, raw value) of Exec; None when GLib rejects it."""
        glib = self.lib
        keyfile = glib.g_key_file_new()
        try:
            if not glib.g_key_file_load_from_file(keyfile, os.fsencode(desktop), 0, None):
                raise AssertionError("GLib cannot load " + str(desktop))
            values = []
            for name in ("g_key_file_get_string", "g_key_file_get_value"):
                value = getattr(glib, name)(keyfile, b"Desktop Entry", b"Exec", None)
                if value:
                    values.append(ctypes.string_at(value).decode("utf-8"))
                    glib.g_free(value)
                else:
                    values.append(None)
            return tuple(values)
        finally:
            glib.g_key_file_free(keyfile)

    def argv(self, command, location):
        # Launchers expand field codes before shell parsing; %k becomes one quoted word.
        expanded = command.replace("%%", "\0").replace("%k", shlex.quote(location))
        expanded = expanded.replace("\0", "%")
        count = ctypes.c_int()
        values = ctypes.POINTER(ctypes.c_char_p)()
        if not self.lib.g_shell_parse_argv(
            expanded.encode("utf-8"), ctypes.byref(count), ctypes.byref(values), None
        ):
            raise AssertionError("g_shell_parse_argv rejected: " + expanded)
        try:
            return [values[i].decode("utf-8") for i in range(count.value)]
        finally:
            self.lib.g_strfreev(values)


@unittest.skipIf(os.name == "nt", "Linux desktop entries")
class LinuxDesktopEntryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.glib = GLib()
        if not shutil.which("python3"):
            raise unittest.SkipTest("python3 unavailable")

    def setUp(self):
        (ROOT / ".test-tmp").mkdir(exist_ok=True)
        temporary = tempfile.TemporaryDirectory(prefix="desktop-entry-", dir=ROOT / ".test-tmp")
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)

    def package_copy(self, package, desktop_name, wrapper_name):
        # A path with spaces, Unicode and shell characters, as SPEC-0065 REQ-011 requires.
        target = self.root / package / "package space 中文 & $value"
        (target / "scripts").mkdir(parents=True)
        shutil.copy2(ROOT / package / desktop_name, target / desktop_name)
        marker = self.root / package / "marker"
        wrapper = target / "scripts" / wrapper_name
        wrapper.write_text(
            '#!/bin/sh\nprintf "%s\\n" "$0" > "$WRAPPER_MARKER"\n', encoding="utf-8"
        )
        return target / desktop_name, wrapper, marker

    def run_entry(self, argv, marker, stdin=""):
        return subprocess.run(
            argv,
            check=False,
            cwd=self.root,
            input=stdin,
            text=True,
            capture_output=True,
            env=dict(os.environ, WRAPPER_MARKER=str(marker)),
            timeout=30,
        )

    def test_exec_reads_the_same_with_and_without_keyfile_unescaping(self):
        for package, (desktop_name, _) in ENTRIES.items():
            with self.subTest(package=package):
                specification, raw = self.glib.exec_values(ROOT / package / desktop_name)
                self.assertIsNotNone(specification, "GLib rejects the Exec escapes")
                self.assertNotIn("\\", raw)
                self.assertEqual(specification, raw)

    def test_entries_validate(self):
        validator = shutil.which("desktop-file-validate")
        if not validator:
            self.skipTest("desktop-file-validate unavailable")
        for package, (desktop_name, _) in ENTRIES.items():
            with self.subTest(package=package):
                result = subprocess.run(
                    [validator, str(ROOT / package / desktop_name)],
                    check=False,
                    text=True,
                    capture_output=True,
                )
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_both_readers_run_the_wrapper_from_a_path_or_file_uri(self):
        for package, (desktop_name, wrapper_name) in ENTRIES.items():
            desktop, wrapper, marker = self.package_copy(package, desktop_name, wrapper_name)
            specification, raw = self.glib.exec_values(desktop)
            locations = (
                str(desktop),
                desktop.as_uri(),
                desktop.as_uri().replace("file://", "file://localhost", 1),
            )
            for reader, command in (("specification", specification), ("raw", raw)):
                for location in locations:
                    with self.subTest(package=package, reader=reader, location=location):
                        marker.unlink(missing_ok=True)
                        result = self.run_entry(self.glib.argv(command, location), marker)
                        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                        self.assertEqual(
                            marker.read_text(encoding="utf-8").strip(), str(wrapper)
                        )

    def test_unresolvable_location_reports_and_keeps_failure(self):
        for package, (desktop_name, wrapper_name) in ENTRIES.items():
            desktop, _wrapper, marker = self.package_copy(package, desktop_name, wrapper_name)
            _, raw = self.glib.exec_values(desktop)
            missing = self.root / package / "missing-wrapper"
            missing.mkdir()
            shutil.copy2(desktop, missing / desktop_name)
            for location in (
                "",
                "relative/" + desktop_name,
                "file://remote-host/tmp/" + desktop_name,
                str(missing / desktop_name),
            ):
                with self.subTest(package=package, location=location):
                    marker.unlink(missing_ok=True)
                    # EOF must not turn the visible failure into a traceback.
                    result = self.run_entry(self.glib.argv(raw, location), marker)
                    self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
                    self.assertIn("Cannot locate the installation wrapper", result.stdout)
                    self.assertIn("Exit code: 1", result.stdout)
                    self.assertIn("Press Enter to close this window", result.stdout)
                    self.assertEqual(result.stderr, "")
                    self.assertFalse(marker.exists())


if __name__ == "__main__":
    unittest.main()

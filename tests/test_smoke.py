"""Exercise the public entry point with and without a terminal."""

from contextlib import contextmanager
import errno
import os
from pathlib import Path
import pty
import re
import select
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import termios
import time
import unittest


COMMAND = (sys.executable, "-m", "terminal_runner")
TIMEOUT = 5
ROOT = Path(__file__).resolve().parents[1]


class StartupSmokeTest(unittest.TestCase):
    def test_help_without_a_terminal(self):
        result = subprocess.run(
            (*COMMAND, "--help"), stdin=subprocess.DEVNULL,
            capture_output=True, text=True, timeout=TIMEOUT,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Press q to quit.", result.stdout)

    def test_noninteractive_launch_fails(self):
        terminal, slave = pty.openpty()
        try:
            for stdin, stdout in ((subprocess.DEVNULL, slave), (slave, subprocess.PIPE)):
                with self.subTest(stdin=stdin, stdout=stdout):
                    result = subprocess.run(
                        COMMAND, stdin=stdin, stdout=stdout, stderr=subprocess.PIPE,
                        text=True, timeout=TIMEOUT,
                    )
                    self.assertEqual(result.returncode, 1)
                    self.assertIn("requires an interactive terminal", result.stderr)
        finally:
            os.close(slave)
            os.close(terminal)

    def test_invalid_later_level_fails_before_curses(self):
        with TemporaryDirectory() as directory:
            copy = Path(directory) / "terminal_runner"
            shutil.copytree(ROOT / "terminal_runner", copy, ignore=shutil.ignore_patterns("__pycache__"))
            later_level = copy / "assets/levels/expedition-150.txt"
            later_level.write_text("P?CE\n", encoding="utf-8")
            for case in ("malformed", "missing"):
                with self.subTest(case=case):
                    if case == "missing":
                        later_level.unlink()
                    with launch(cwd=directory) as (process, terminal):
                        output = self.wait_for_output(terminal, b"Could not load level 'expedition-150'")
                        self.assertEqual(wait_for_exit(process, terminal), 1)
                        self.assertNotIn(b"\x1b", output)

    def test_interactive_session_quits_with_q(self):
        with launch() as (process, terminal):
            output = self.wait_for_output(terminal, b"Press q to quit.")
            self.assertIn(b"terraces", output)
            self.assertIn(b"Chests: 2", output)
            os.write(terminal, b"q")
            self.assertEqual(wait_for_exit(process, terminal), 0)

    def test_launch_undersized_then_resize(self):
        for size in ((24, 79), (23, 80)):
            with self.subTest(size=size), launch(size=size) as (process, terminal):
                self.wait_for_output(terminal, b"80x24")
                termios.tcsetwinsize(terminal, (24, 80))
                self.wait_for_output(terminal, b"terraces")
                os.write(terminal, b"q")
                self.assertEqual(wait_for_exit(process, terminal), 0)

    def test_quit_from_undersized_launch_restores_terminal(self):
        with launch(size=(6, 40)) as (process, terminal):
            self.wait_for_output(terminal, b"80x24")
            os.write(terminal, b"q")
            self.assertEqual(wait_for_exit(process, terminal), 0)

    def test_active_resize_pauses_guard_and_hole_and_accepts_quit(self):
        with first_level("G........P..CE\n##############\n") as directory:
            launch_started = time.monotonic()
            with launch(cwd=directory) as (process, terminal):
                self.wait_for_output(terminal, b"Press q to quit.")
                os.write(terminal, b"x")
                self.wait_for_output(terminal, b"o")
                termios.tcsetwinsize(terminal, (23, 80))
                notice = self.wait_for_output(terminal, b"Press q to quit.")
                self.assertIn(b"80x24", notice)
                time_before_pause = time.monotonic() - launch_started
                os.write(terminal, b"d")
                time.sleep(3.15)  # Longer than both the guard and the empty-hole timers.
                resume_started = time.monotonic()
                termios.tcsetwinsize(terminal, (24, 80))
                frame = self.wait_for_output(terminal, b"##########o###")
                active_time_bound = time_before_pause + time.monotonic() - resume_started
                guard = re.search(rb"(\.*)G\.*P\.\.CE(?=[\r\n])", frame)
                self.assertIsNotNone(guard, frame)
                self.assertLessEqual(len(guard[1]), int(active_time_bound / 0.4))
                self.assertIn(b"##########o###", frame)
                termios.tcsetwinsize(terminal, (24, 79))
                self.wait_for_output(terminal, b"80x24")
                os.write(terminal, b"q")
                self.assertEqual(wait_for_exit(process, terminal), 0)

    def test_locked_exit_and_later_level_relaunch(self):
        with first_level("PE.C\n####\n") as directory:
            for _ in range(2):
                with launch(cwd=directory) as (process, terminal):
                    self.wait_for_output(terminal, b"terraces | Chests: 1 | Exit locked")
                    os.write(terminal, b"d")
                    self.wait_for_output(terminal, b".P")
                    locked_frame = self.redraw(terminal, b".P.C")
                    self.assertIn(b"terraces | Chests: 1 | Exit locked", locked_frame)
                    self.assertIn(b".P.C", locked_frame)
                    os.write(terminal, b"dd")
                    self.wait_for_output(terminal, b"open")
                    frame = self.redraw(terminal, b".E.P")
                    self.assertIn(b"terraces | Chests: 0 | Exit open", frame)
                    self.assertIn(b".E.P", frame)
                    os.write(terminal, b"aa")
                    self.wait_for_output(terminal, b"longwalk")
                    os.write(terminal, b"q")
                    self.assertEqual(wait_for_exit(process, terminal), 0)

    def test_escape_keeps_guard_frames_and_arrow_keys_working(self):
        with first_level("G.....PCE\n#########\n") as directory:
            with launch(cwd=directory, environment={"ESCDELAY": "1000"}) as (process, terminal):
                self.wait_for_output(terminal, b"Press q to quit.")
                os.write(terminal, b"\x1b")
                self.wait_for_output(terminal, b".G", timeout=0.8)
                os.write(terminal, b"\x1bOC")  # xterm application-mode Right
                self.wait_for_output(terminal, b".P")
                os.write(terminal, b"q")
                self.assertEqual(wait_for_exit(process, terminal), 0)

    def redraw(self, terminal, map_text):
        termios.tcsetwinsize(terminal, (23, 80))
        notice = self.wait_for_output(terminal, b"Press q to quit.")
        self.assertIn(b"80x24", notice)
        termios.tcsetwinsize(terminal, (24, 80))
        return self.wait_for_output(terminal, map_text)

    def wait_for_output(self, terminal, text, timeout=TIMEOUT):
        deadline = time.monotonic() + timeout
        output = bytearray()
        while time.monotonic() < deadline:
            readable, _, _ = select.select([terminal], [], [], max(0, deadline - time.monotonic()))
            if not readable:
                break
            try:
                chunk = os.read(terminal, 4096)
            except OSError as error:
                if error.errno != errno.EIO:
                    raise
                break
            if not chunk:
                break
            output.extend(chunk)
            if text in output:
                return output
        self.fail(f"The session did not display {text!r}. Output: {bytes(output)!r}")


@contextmanager
def first_level(layout):
    with TemporaryDirectory() as directory:
        copy = Path(directory) / "terminal_runner"
        shutil.copytree(ROOT / "terminal_runner", copy, ignore=shutil.ignore_patterns("__pycache__"))
        (copy / "assets/levels/terraces.txt").write_text(layout, encoding="utf-8")
        yield directory


@contextmanager
def launch(cwd=ROOT, size=(24, 80), environment=None):
    terminal, slave = pty.openpty()
    process = None
    try:
        termios.tcsetwinsize(slave, size)
        # Keep the controlling terminal alive to compare settings after the game exits.
        # PENDIN reports pending input in the kernel, not a terminal setting.
        attach = (
            "import os, subprocess, sys, termios; os.login_tty(int(sys.argv[1])); "
            "original = termios.tcgetattr(0); status = subprocess.call(sys.argv[2:]); "
            "restored = termios.tcgetattr(0); pendin = getattr(termios, 'PENDIN', 0); "
            "original[3] &= ~pendin; restored[3] &= ~pendin; "
            "sys.exit(status if restored == original else 125)"
        )
        process = subprocess.Popen(
            (sys.executable, "-c", attach, str(slave), *COMMAND),
            pass_fds=(slave,), cwd=cwd,
            env={**os.environ, "TERM": "xterm", **(environment or {})},
        )
        yield process, terminal
    finally:
        if process is not None and process.poll() is None:
            process.kill()
            process.wait(TIMEOUT)
        os.close(slave)
        os.close(terminal)



def wait_for_exit(process, terminal):
    deadline = time.monotonic() + TIMEOUT
    while time.monotonic() < deadline:
        status = process.poll()
        if status is not None:
            return status
        readable, _, _ = select.select([terminal], [], [], 0.01)
        if readable:
            try:
                os.read(terminal, 4096)
            except OSError as error:
                if error.errno != errno.EIO:
                    raise
    raise AssertionError("The session did not exit after receiving q.")

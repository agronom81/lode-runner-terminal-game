"""Exercise the public entry point with and without a terminal."""

from contextlib import contextmanager
import errno
import os
from pathlib import Path
import pty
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
        result = subprocess.run(
            COMMAND, stdin=subprocess.DEVNULL, capture_output=True,
            text=True, timeout=TIMEOUT,
        )
        self.assertEqual(result.returncode, 1)
        self.assertIn("requires an interactive terminal", result.stderr)

    def test_invalid_later_level_fails_before_curses(self):
        with TemporaryDirectory() as directory:
            copy = Path(directory) / "terminal_runner"
            shutil.copytree(ROOT / "terminal_runner", copy, ignore=shutil.ignore_patterns("__pycache__"))
            (copy / "assets/levels/switchback.txt").write_text("P?CE\n", encoding="utf-8")
            with launch(cwd=directory) as (process, terminal):
                output = self.wait_for_output(terminal, b"switchback")
                self.assertEqual(wait_for_exit(process, terminal), 1)
                self.assertIn(b"Could not load level 'switchback'", output)
                self.assertNotIn(b"\x1b", output)

    def test_interactive_session_quits_with_q(self):
        with launch() as (process, terminal):
            output = self.wait_for_output(terminal, b"Press q to quit.")
            self.assertIn(b"terraces", output)
            self.assertIn(b"Chests: 2", output)
            os.write(terminal, b"q")
            self.assertEqual(wait_for_exit(process, terminal), 0)

    def test_launch_undersized_then_resize(self):
        with launch(size=(6, 40)) as (process, terminal):
            self.wait_for_output(terminal, b"80x24")
            termios.tcsetwinsize(terminal, (24, 80))
            self.wait_for_output(terminal, b"terraces")
            os.write(terminal, b"q")
            self.assertEqual(wait_for_exit(process, terminal), 0)

    def wait_for_output(self, terminal, text):
        deadline = time.monotonic() + TIMEOUT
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
def launch(cwd=ROOT, size=(24, 80)):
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
            pass_fds=(slave,), cwd=cwd, env={**os.environ, "TERM": "xterm"},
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

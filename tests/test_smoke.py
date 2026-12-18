"""Exercise the public entry point with and without a terminal."""

import errno
import os
import pty
import select
import signal
import subprocess
import sys
import termios
import time
import unittest


COMMAND = (sys.executable, "-m", "terminal_runner")
TIMEOUT = 5


class StartupSmokeTest(unittest.TestCase):
    def test_help_without_a_terminal(self) -> None:
        result = subprocess.run(
            (*COMMAND, "--help"),
            stdin=subprocess.DEVNULL,
            capture_output=True,
            text=True,
            timeout=TIMEOUT,
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Press q to quit.", result.stdout)

    def test_interactive_session_quits_with_q(self) -> None:
        environment = {**os.environ, "TERM": "xterm"}
        pid, terminal = pty.fork()
        if pid == 0:
            try:
                os.execve(sys.executable, COMMAND, environment)
            finally:
                os._exit(127)

        child_reaped = False
        try:
            termios.tcsetwinsize(terminal, (24, 80))
            self.wait_for_prompt(terminal)
            os.write(terminal, b"q")

            deadline = time.monotonic() + TIMEOUT
            while time.monotonic() < deadline:
                exited_pid, status = os.waitpid(pid, os.WNOHANG)
                if exited_pid == pid:
                    child_reaped = True
                    self.assertEqual(os.waitstatus_to_exitcode(status), 0)
                    return
                # Drain the terminal reset sequences while curses exits.
                readable, _, _ = select.select([terminal], [], [], 0.01)
                if readable and not read_terminal(terminal):
                    time.sleep(0.01)
            self.fail("The session did not exit after receiving q.")
        finally:
            if not child_reaped:
                os.kill(pid, signal.SIGKILL)
                os.waitpid(pid, 0)
            os.close(terminal)

    def wait_for_prompt(self, terminal: int) -> None:
        deadline = time.monotonic() + TIMEOUT
        output = bytearray()
        while time.monotonic() < deadline:
            remaining = max(0, deadline - time.monotonic())
            readable, _, _ = select.select([terminal], [], [], remaining)
            if not readable:
                break
            chunk = read_terminal(terminal)
            if not chunk:
                break

            output.extend(chunk)
            if b"Press q to quit." in output:
                return
        self.fail(f"The session did not display its quit prompt. Output: {bytes(output)!r}")


def read_terminal(terminal: int) -> bytes:
    try:
        return os.read(terminal, 4096)
    except OSError as error:
        if error.errno != errno.EIO:
            raise
        # Linux can report EIO when the child closes the terminal.
        return b""

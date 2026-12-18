# Terminal Runner

Terminal Runner is a terminal game for macOS and Linux. The scaffold opens a terminal session and exits when you press `q`.

## Run

Use Python 3.11 or later with the standard library module `curses` available. From the repository root, run this command in an interactive terminal.

```sh
python3 -m terminal_runner
```

For command-line help, run `python3 -m terminal_runner --help`.

## Verify

```sh
python3 -m compileall -q terminal_runner tests
python3 -m unittest discover -s tests
```

The smoke tests check command-line help and launch the session in a pseudoterminal to verify that `q` exits successfully.

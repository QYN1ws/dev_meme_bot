from configparser import ConfigParser
from pathlib import Path
import shlex
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.parametrize("service", ["systemd", "openrc"])
def test_service_starts_installed_module(service: str, tmp_path: Path) -> None:
	if service == "systemd":
		config = ConfigParser()
		config.read(ROOT / "riedlersdevbot.service")
		argv = shlex.split(config["Service"]["ExecStart"])
		directory = config["Service"]["WorkingDirectory"]
	else:
		settings = {}
		for line in (ROOT / "riedlersdevbot.rcservice").read_text().splitlines():
			key, sep, value = line.partition("=")
			if sep and key in {"command", "command_args", "directory"}:
				settings[key] = shlex.split(value)[0]
		argv = [settings["command"], *shlex.split(settings["command_args"])]
		directory = settings.get("directory")

	# Both templates should use the configured working directory for config.json
	# and launch the installed package with their Python interpreter.
	assert directory == "/path/to/dev_meme_bot/"
	args = [arg.replace("/path/to/dev_meme_bot/", f"{tmp_path}/") for arg in argv[1:]]
	subprocess.run(
		[sys.executable, *args],
		cwd=tmp_path,
		check=True,
		capture_output=True,
		text=True,
		timeout=15,
	)
	assert (tmp_path / "config.json").is_file()

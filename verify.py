from base64 import b64encode
from hashlib import file_digest
from pathlib import Path
import json
import os
import re
import stat
import subprocess
import sys
import tarfile
import zipfile


ROOT = Path(__file__).resolve().parent
ID = "catalog-review@giky-droid-catalog-review"


def stage(directory):
    bundle = directory / "giky.mcpb"
    with bundle.open("rb") as file:
        assert file_digest(file, "sha256").hexdigest() == "08036225d1f0f95648fcd6479ca9a2b5ff6ba179f2685071ba55e6954b8f07a2"
    with zipfile.ZipFile(bundle) as archive:
        for item in archive.infolist():
            assert not item.filename.startswith("/") and ".." not in Path(item.filename).parts
            assert not stat.S_ISLNK(item.external_attr >> 16)
        archive.extractall(directory / "review")
    for name, checksum in (
        ("previous.json", "7368e8633e1a53ca01b2e6e6868f69dad3df730ad9886889d4515ce3aab9cf62"),
        ("current.json", "ac3433c45d180bfcdcd4e18973d32be6c595f9535679ba0995ad424e2525738e"),
    ):
        with (directory / name).open("rb") as file:
            assert file_digest(file, "sha256").hexdigest() == checksum
    compressed = directory / "droid.tgz"
    with compressed.open("rb") as file:
        integrity = b64encode(file_digest(file, "sha512").digest()).decode()
    assert integrity == "ibz+Sd41yi1zZwDs/2EM4E9arinTjEvmolz8Kqbt9quRljWId8jlj42Wo+0hBY/KxOO2UmtMq8EPACE4E/q0IA=="
    with tarfile.open(compressed) as package:
        binary = package.getmember("package/bin/droid")
        assert binary.isfile()
        target = directory / "droid"
        with package.extractfile(binary) as source, target.open("wb") as output:
            while data := source.read(1024 * 1024):
                output.write(data)
        target.chmod(0o700)


def run(directory):
    config = ROOT / "catalog-review/mcp.json"
    assert list(json.loads(config.read_text())["mcpServers"]) == ["giky-catalog-review"]
    env = {
        **os.environ,
        "GIKY_REVIEW_ENTRY": str(directory / "review/server/index.mjs"),
        "GIKY_REVIEW_CURRENT": str(directory / "current.json"),
        "GIKY_REVIEW_PREVIOUS": str(directory / "previous.json"),
        "NO_COLOR": "1",
    }

    def droid(*args):
        process = subprocess.run(
            [str(directory / "droid"), *args], cwd=ROOT, env=env,
            check=False, capture_output=True, text=True, timeout=40,
        )
        output = process.stdout + process.stderr
        assert process.returncode == 0, (args, output[-2200:])
        return output

    version = droid("--version")
    assert "1.28.0" in version, version
    droid("plugin", "marketplace", "add", str(ROOT))
    droid("plugin", "install", ID, "--scope", "user")
    installed = droid("plugin", "list", "--scope", "user")
    assert ID in installed and "enabled" in installed.casefold(), installed
    connected = droid("mcp", "list")
    stripped = re.sub(r"\x1b\[[\d;]*m", "", connected)
    assert re.search(r"(?im)^.*giky-catalog-review.*\bconnected\b", stripped), stripped
    print("Factory Droid 1.28.0 installed the local plugin and connected to the packaged Giky stdio server with synthetic data.")


if __name__ == "__main__":
    action, path = sys.argv[1:]
    {"stage": stage, "run": run}[action](Path(path))

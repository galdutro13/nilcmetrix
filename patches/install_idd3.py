"""Install the Portuguese IDD3 revision into the active Python environment."""
import hashlib
from pathlib import Path
import subprocess
import sys
import tarfile
from tempfile import TemporaryDirectory
from urllib.request import urlopen

REV = "d83d4d7b0cd9121968c3d02afe7c9a7bbb2c166d"
SHA256 = "721ef775a1b82850de142ee39df8013932ce1fb389630f2c381f0b7c9149b7f7"
URL = "https://codeload.github.com/andrecunha/idd3/tar.gz/" + REV


def install():
    with TemporaryDirectory() as tmp:
        archive = Path(tmp) / "idd3.tar.gz"
        with urlopen(URL, timeout=60) as stream:
            archive.write_bytes(stream.read())
        if hashlib.sha256(archive.read_bytes()).hexdigest() != SHA256:
            raise RuntimeError("Unexpected IDD3 archive checksum")
        with tarfile.open(archive) as source:
            source.extractall(tmp, filter="data")
        package = Path(tmp) / ("idd3-" + REV)
        setup = package / "setup.py"
        # Upstream 0.1.0 declares a list instead of a dict for an optional extra.
        old = "extras_require = ['termcolor >= 1.1.0', ]"
        new = "extras_require = {'color': ['termcolor >= 1.1.0']}"
        code = setup.read_text(encoding="utf8")
        if code.count(old) != 1:
            raise RuntimeError("Unexpected IDD3 package metadata")
        setup.write_text(code.replace(old, new), encoding="utf8")
        subprocess.run([sys.executable, "-m", "pip", "install", "--no-deps",
                        "--force-reinstall", str(package)], check=True)


if __name__ == "__main__":
    install()

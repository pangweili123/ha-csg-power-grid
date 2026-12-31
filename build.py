"""Validate and package only the integration's reviewed source files."""
from hashlib import sha256
from pathlib import Path
import json
import zipfile

ROOT = Path(__file__).resolve().parent
DOMAIN = "csg_power_grid_plus"
COMPONENT = ROOT / "custom_components" / DOMAIN
FILES = {
    "__init__.py", "cache_data.py", "config_flow.py", "const.py",
    "csg_client/__init__.py", "csg_client/const.py", "manifest.json",
    "readings.py", "sensor.py", "strings.json", "translations/en.json",
    "translations/zh-Hans.json", "utils.py", "LICENSE", "NOTICE.md",
    "brand/icon.png", "brand/icon@2x.png",
}


def build():
    actual = {p.relative_to(COMPONENT).as_posix() for p in COMPONENT.rglob("*")
              if p.is_file() and "__pycache__" not in p.parts}
    if actual != FILES:
        raise ValueError("Unexpected component contents. Check the file list.")
    manifest = json.loads((COMPONENT / "manifest.json").read_bytes())
    if manifest["domain"] != DOMAIN or manifest["version"] != "2.1.0":
        raise ValueError("Unexpected domain or version")
    if (ROOT / "LICENSE").read_bytes() != (COMPONENT / "LICENSE").read_bytes():
        raise ValueError("Package and project licenses must match")
    output = ROOT / "dist"
    output.mkdir(exist_ok=True)
    target = output / f"{DOMAIN}-{manifest['version']}.zip"
    with zipfile.ZipFile(target, "w") as archive:
        for name in sorted(FILES):
            p = COMPONENT / name
            if p.is_symlink() or p.resolve() != p:
                raise ValueError("Symlinks are not allowed")
            data = p.read_bytes()
            if p.suffix == ".py":
                compile(data, name, "exec")
            elif p.suffix == ".json":
                json.loads(data)
            info = zipfile.ZipInfo(p.relative_to(ROOT).as_posix())
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            archive.writestr(info, data, compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
    with zipfile.ZipFile(target) as archive:
        if archive.testzip() or len(archive.infolist()) != len(FILES):
            raise ValueError("Failed ZIP integrity check")
    line = f"{sha256(target.read_bytes()).hexdigest()}  {target.name}\n"
    (output / "SHA256SUMS.txt").write_text(line, encoding="ascii", newline="\n")
    print(line, end="")


if __name__ == "__main__":
    build()

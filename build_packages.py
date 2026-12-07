#!/usr/bin/env python3
"""Build the TOS 7 Docker package for Yarr (dual-arch).

Standalone rebuild of the submitted package from src/yarr/:
  docker-compose.yml  - template; __APP_ID__ marks the id-bearing spots
                        (service name, container name, data paths). The
                        upstream image reference is never tokenized.
  yarr.lang        - 26-language file; __PUBLISHER__ filled at build time
  yarr.svg         - original icon artwork drawn for this package
  upstream-LICENSE.txt - upstream license text ("MIT License")

Produces, per platform (x86_64 / aarch64):
  dist/yarr/<platform>/yarr-fe2131art.tar.gz          - exactly 4 files
  dist/yarr/<platform>/yarr-fe2131art.tar.gz.sha256   - checksum
  dist/yarr/<platform>/unpacked/                      - same 4 files

The only per-platform difference is config.ini's "platform" field; the
upstream image is multi-arch (linux/amd64 + linux/arm64).

The build is deterministic (fixed mtime/uid/gid, sorted names, gzip
mtime 0): rebuilding the same sources reproduces the same sha256 for
both archives.

Usage:
  python3 build_packages.py [--publisher "Developer Name"]
The publisher MUST match the developer name registered on
https://developer.terra-master.com.
"""
from __future__ import annotations

import argparse
import gzip
import hashlib
import io
import json
import shutil
import tarfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE / "src"
DIST = HERE / "dist"
PLATFORMS = ("x86_64", "aarch64")

KEY = "yarr"
APP_ID = "yarr-fe2131art"
VERSION = "2.9"
HOST_PORT = 18113
HELP = "https://github.com/nkanaev/yarr"
OFFICIAL = "https://nkanaev.github.io/yarr/"


def config_ini(publisher: str, platform: str) -> str:
    cfg = {
        "id": APP_ID,
        "icon": f"/images/icons/{APP_ID}.svg",
        "publisher": publisher,
        "path": "http://${ip}:%d" % HOST_PORT,
        "exec": True,
        "open_path": True,
        "resize": True,
        "maxmin": True,
        "width": 0,
        "height": 0,
        "help": HELP,
        "version": VERSION,
        "beta": False,
        "low_version": "TOS7.0",
        "category": ["Utilities"],
        "depend": ["DockerEngine"],
        "relation": ["docker", "DockerEngine"],
        "platform": platform,
        "official": OFFICIAL,
        "application_type": "docker",
        "system_id": "",
        "package": "",
        "compose_project": APP_ID,
        "user": APP_ID,
        "allow_open_in_mobile": False,
    }
    return json.dumps(cfg, indent=2, ensure_ascii=False) + "\n"


def render_files(publisher: str, platform: str) -> dict:
    src = SRC / KEY
    lang_text = (src / f"{KEY}.lang").read_text(encoding="utf-8")
    lang_text = lang_text.replace("__PUBLISHER__", publisher)
    assert "__PUBLISHER__" not in lang_text
    compose_text = (src / "docker-compose.yml").read_text(encoding="utf-8")
    compose_text = compose_text.replace("__APP_ID__", APP_ID)
    assert "__APP_ID__" not in compose_text
    icon_text = (src / f"{KEY}.svg").read_text(encoding="utf-8")
    return {
        "config.ini": config_ini(publisher, platform),
        f"{APP_ID}.lang": lang_text,
        f"{APP_ID}.svg": icon_text,
        "docker-compose.yml": compose_text,
    }


def write_tar(tar_path: Path, files: dict) -> None:
    """Write files as a deterministic .tar.gz (reproducible bytes)."""
    with open(tar_path, "wb") as raw:
        with gzip.GzipFile(filename="", mode="wb", fileobj=raw,
                           mtime=0) as gz:
            with tarfile.open(fileobj=gz, mode="w") as tar:
                for name in sorted(files):
                    data = files[name].encode("utf-8")
                    info = tarfile.TarInfo(name)
                    info.size = len(data)
                    info.mtime = 0
                    info.uid = info.gid = 0
                    info.uname = info.gname = ""
                    info.mode = 0o644
                    tar.addfile(info, io.BytesIO(data))


def build(publisher: str) -> None:
    for platform in PLATFORMS:
        files = render_files(publisher, platform)
        plat_dir = DIST / KEY / platform
        if plat_dir.exists():
            shutil.rmtree(plat_dir)
        stage = plat_dir / "unpacked"
        stage.mkdir(parents=True)
        for name in ("config.ini", f"{APP_ID}.lang", f"{APP_ID}.svg",
                     "docker-compose.yml"):
            with open(stage / name, "w", encoding="utf-8",
                      newline="\n") as fh:
                fh.write(files[name])
        tar_path = plat_dir / f"{APP_ID}.tar.gz"
        write_tar(tar_path, files)
        digest = hashlib.sha256(tar_path.read_bytes()).hexdigest()
        (plat_dir / f"{APP_ID}.tar.gz.sha256").write_text(
            f"{digest}  {APP_ID}.tar.gz\n", encoding="utf-8")
        print(f"{KEY} {platform}: {tar_path}  sha256={digest}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--publisher", default="fe2131-art",
                        help="developer name as registered on the TOS "
                             "Developer Platform")
    args = parser.parse_args()
    build(args.publisher)

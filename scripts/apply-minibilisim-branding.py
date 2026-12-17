#!/usr/bin/env python3
"""Patch RustDesk 1.5.x sources for MiniBilisim branding and server settings."""

import os
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

RENDEZVOUS_SERVER = (os.environ.get("RENDEZVOUS_SERVER") or "88.248.180.233").strip()
API_SERVER = (os.environ.get("API_SERVER") or "https://rustdesk.minibilisim.com.tr:21443").strip()
RS_PUB_KEY = (
    os.environ.get("RS_PUB_KEY") or "g8W1DgjfvKNVg8rHBxm99qRY66XntHQ5rZFSkZ4JWEI="
).strip()
APP_NAME = (os.environ.get("APP_NAME") or "MiniBilisim").strip()
COMPANY_NAME = (os.environ.get("COMPANY_NAME") or "MiniBilisim").strip()
FILE_DESC = (os.environ.get("FILE_DESC") or "MiniBilisim Uzak Destek").strip()


def patch_config_rs() -> None:
    cfg_path = ROOT / "libs" / "hbb_common" / "src" / "config.rs"
    text = cfg_path.read_text(encoding="utf-8")

    # 1. Default rendezvous server
    text_new, n1 = re.subn(
        r'pub const RENDEZVOUS_SERVERS: &\[&str\] = &\["[^"]*"\];',
        f'pub const RENDEZVOUS_SERVERS: &[&str] = &["{RENDEZVOUS_SERVER}"];',
        text,
        count=1,
    )
    if n1 != 1:
        raise RuntimeError("Could not patch RENDEZVOUS_SERVERS in config.rs")

    # 2. Public encryption key
    text_new, n2 = re.subn(
        r'pub const RS_PUB_KEY: &str = "[^"]*";',
        f'pub const RS_PUB_KEY: &str = "{RS_PUB_KEY}";',
        text_new,
        count=1,
    )
    if n2 != 1:
        raise RuntimeError("Could not patch RS_PUB_KEY in config.rs")

    # 3. Application display/service name
    text_new, n3 = re.subn(
        r'pub static ref APP_NAME: RwLock<String> = RwLock::new\("RustDesk"\.to_owned\(\)\);',
        f'pub static ref APP_NAME: RwLock<String> = RwLock::new("{APP_NAME}".to_owned());',
        text_new,
        count=1,
    )
    if n3 != 1:
        raise RuntimeError("Could not patch APP_NAME in config.rs")

    cfg_path.write_text(text_new, encoding="utf-8")
    print(f"Patched {cfg_path}: server={RENDEZVOUS_SERVER}, app={APP_NAME}")


def patch_runner_rc() -> None:
    rc_path = ROOT / "flutter" / "windows" / "runner" / "Runner.rc"
    text = rc_path.read_text(encoding="utf-8")
    replacements = [
        ('"CompanyName", "Purslane Tech Pte. Ltd."', f'"CompanyName", "{COMPANY_NAME}"'),
        (
            '"FileDescription", "RustDesk Remote Desktop"',
            f'"FileDescription", "{FILE_DESC}"',
        ),
        ('"ProductName", "RustDesk"', f'"ProductName", "{APP_NAME}"'),
        ('"InternalName", "rustdesk"', f'"InternalName", "{APP_NAME}"'),
        ('"OriginalFilename", "rustdesk.exe"', f'"OriginalFilename", "{APP_NAME}.exe"'),
        (
            '"LegalCopyright", "Copyright © 2026 Purslane Tech Pte. Ltd. All rights reserved."',
            f'"LegalCopyright", "Copyright © 2026 {COMPANY_NAME}. All rights reserved."',
        ),
    ]
    for old, new in replacements:
        text = text.replace(old, new)
    rc_path.write_text(text, encoding="utf-8")
    print(f"Patched {rc_path}")


def apply_branding_icons() -> None:
    branding = ROOT / "branding"
    if not branding.exists():
        print("No branding/ folder found; keeping default icons.")
        return

    ico = branding / "icon.ico"
    if ico.exists():
        for dst in [
            ROOT / "res" / "icon.ico",
            ROOT / "res" / "tray-icon.ico",
            ROOT / "flutter" / "windows" / "runner" / "resources" / "app_icon.ico",
        ]:
            shutil.copy2(ico, dst)
            print(f"Copied {ico} -> {dst}")

    png = branding / "icon.png"
    if png.exists():
        for dst in [ROOT / "res" / "icon.png", ROOT / "res" / "128x128@2x.png"]:
            shutil.copy2(png, dst)
            print(f"Copied {png} -> {dst}")

    svg = branding / "icon.svg"
    if svg.exists():
        for dst in [
            ROOT / "flutter" / "assets" / "icon.svg",
            ROOT / "res" / "scalable.svg",
        ]:
            shutil.copy2(svg, dst)
            print(f"Copied {svg} -> {dst}")


def patch_common_rs() -> None:
    common_path = ROOT / "src" / "common.rs"
    text = common_path.read_text(encoding="utf-8")
    target = '"https://admin.rustdesk.com".to_owned()'
    if target not in text:
        raise RuntimeError("Could not find default API server in src/common.rs")
    text_new = text.replace(target, f'"{API_SERVER}".to_owned()', 1)
    common_path.write_text(text_new, encoding="utf-8")
    print(f"Patched {common_path}: api_server={API_SERVER}")


if __name__ == "__main__":
    patch_config_rs()
    patch_common_rs()
    patch_runner_rc()
    apply_branding_icons()

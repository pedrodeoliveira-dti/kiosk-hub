#!/usr/bin/env python3
"""Read, switch and restore the kiosk app's Mock Base URL on the Android emulator and the iPad simulator.

The value lives in each app's Developer Options store: Android `shared_prefs/dev_options.xml` (key `mock_base_url`),
iOS the app container's `Library/Preferences/com.isn.vms.kiosk.plist`. The app reads it at launch, so `set` and
`restore` stop the app, write the value and launch it again (it comes back on Landing with no session).

    python3 -I .claude/skills/figma-flow-parity/scripts/kiosk_mock_url.py get                        # both platforms
    python3 -I .claude/skills/figma-flow-parity/scripts/kiosk_mock_url.py save RUN/state.json        # record the current values before a run
    python3 -I .claude/skills/figma-flow-parity/scripts/kiosk_mock_url.py set --port 3004 [--android|--ios]
    python3 -I .claude/skills/figma-flow-parity/scripts/kiosk_mock_url.py set --url http://10.0.2.2:3002/v1 --android
    python3 -I .claude/skills/figma-flow-parity/scripts/kiosk_mock_url.py restore RUN/state.json     # put back exactly what `save` saw

`--port N` builds the platform's own URL: Android emulator http://10.0.2.2:N/v1 (the host alias), iPad simulator
http://localhost:N/v1. `--serial` / `--udid` pick a device (default: the only adb device, the booted simulator).
`--dry-run` prints the commands instead of running them. Standard library only; Python 3.9.

Two traps this avoids on iOS: `defaults write com.isn.vms.kiosk ...` (a domain name) writes a device-wide plist the
app never reads, and editing the plist file directly is reverted by cfprefsd. Only `simctl spawn ... defaults write
<full plist path>` sticks.
"""
import argparse
import base64
import json
import re
import subprocess
import sys
from xml.sax.saxutils import escape, unescape

APP_ID = "com.isn.vms.kiosk"
ANDROID_ACTIVITY = f"{APP_ID}/.MainActivity"
ANDROID_PREFS = "shared_prefs/dev_options.xml"
KEY = "mock_base_url"
EMPTY_PREFS = "<?xml version='1.0' encoding='utf-8' standalone='yes' ?>\n<map>\n</map>\n"
DRY = False


def run(cmd, check=True, mutate=False):
    if DRY and mutate:
        print("would run:", " ".join(cmd))
        return ""
    result = subprocess.run(cmd, capture_output=True, text=True)
    if check and result.returncode != 0:
        raise SystemExit(f"failed: {' '.join(cmd)}\n{result.stderr.strip() or result.stdout.strip()}")
    return result.stdout


# ---------- Android ----------

def adb(serial):
    return ["adb", "-s", serial] if serial else ["adb"]


def android_serial(serial):
    if serial:
        return serial
    lines = [l for l in run(["adb", "devices"]).splitlines()[1:] if l.strip().endswith("device")]
    if len(lines) != 1:
        raise SystemExit(f"need exactly one adb device, found {len(lines)}: pass --serial")
    return lines[0].split()[0]


def android_prefs(serial):
    out = subprocess.run(adb(serial) + ["shell", "run-as", APP_ID, "cat", ANDROID_PREFS],
                         capture_output=True, text=True)
    return out.stdout if out.returncode == 0 and "<map" in out.stdout else None


def android_get(serial):
    xml = android_prefs(serial)
    if xml is None:
        return None
    found = re.search(r'<string name="%s">(.*?)</string>' % KEY, xml)
    return unescape(found.group(1)) if found else None


def android_write(serial, value):
    xml = android_prefs(serial) or EMPTY_PREFS
    xml = re.sub(r'\s*<string name="%s">.*?</string>' % KEY, "", xml)
    if value is not None:
        xml = xml.replace("</map>", f'    <string name="{KEY}">{escape(value)}</string>\n</map>')
    blob = base64.b64encode(xml.encode()).decode()
    run(adb(serial) + ["shell", "am", "force-stop", APP_ID], mutate=True)
    run(adb(serial) + ["shell", f"run-as {APP_ID} sh -c 'echo {blob} | base64 -d > {ANDROID_PREFS}'"], mutate=True)
    run(adb(serial) + ["shell", "am", "start", "-n", ANDROID_ACTIVITY], mutate=True)


# ---------- iOS ----------

def ios_udid(udid):
    if udid:
        return udid
    booted = json.loads(run(["xcrun", "simctl", "list", "devices", "booted", "--json"]))
    ids = [d["udid"] for group in booted["devices"].values() for d in group if d.get("state") == "Booted"]
    if len(ids) != 1:
        raise SystemExit(f"need exactly one booted simulator, found {len(ids)}: pass --udid")
    return ids[0]


def ios_plist(udid):
    container = run(["xcrun", "simctl", "get_app_container", udid, APP_ID, "data"]).strip()
    return f"{container}/Library/Preferences/{APP_ID}.plist"


def ios_get(udid):
    out = subprocess.run(["xcrun", "simctl", "spawn", udid, "defaults", "read", ios_plist(udid), KEY],
                         capture_output=True, text=True)
    return out.stdout.strip() if out.returncode == 0 else None


def ios_write(udid, value):
    plist = ios_plist(udid)
    run(["xcrun", "simctl", "terminate", udid, APP_ID], check=False, mutate=True)
    if value is None:
        run(["xcrun", "simctl", "spawn", udid, "defaults", "delete", plist, KEY], check=False, mutate=True)
    else:
        run(["xcrun", "simctl", "spawn", udid, "defaults", "write", plist, KEY, value], mutate=True)
    run(["xcrun", "simctl", "launch", udid, APP_ID], mutate=True)


# ---------- commands ----------

def platforms(args):
    both = not args.android and not args.ios
    chosen = []
    if args.android or both:
        chosen.append("android")
    if args.ios or both:
        chosen.append("ios")
    return chosen


def device(platform, args):
    return android_serial(args.serial) if platform == "android" else ios_udid(args.udid)


def read(platform, dev):
    return android_get(dev) if platform == "android" else ios_get(dev)


def write(platform, dev, value):
    (android_write if platform == "android" else ios_write)(dev, value)
    if not DRY:
        now = read(platform, dev)
        if now != value:
            raise SystemExit(f"{platform}: wrote {value!r} but the store now reads {now!r}")


def url_for(platform, port):
    host = "10.0.2.2" if platform == "android" else "localhost"
    return f"http://{host}:{port}/v1"


def main():
    global DRY
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", choices=["get", "save", "set", "restore"])
    parser.add_argument("state", nargs="?", help="state file for save / restore")
    parser.add_argument("--android", action="store_true")
    parser.add_argument("--ios", action="store_true")
    parser.add_argument("--serial")
    parser.add_argument("--udid")
    parser.add_argument("--port", type=int)
    parser.add_argument("--url")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    DRY = args.dry_run

    if args.command == "get":
        for p in platforms(args):
            dev = device(p, args)
            print(f"{p} ({dev}): {read(p, dev) or '(not set: build default)'}")
    elif args.command == "save":
        if not args.state:
            parser.error("save needs a state file")
        state = {}
        for p in platforms(args):
            dev = device(p, args)
            state[p] = {"device": dev, KEY: read(p, dev)}
        with open(args.state, "w", encoding="utf-8") as handle:
            json.dump(state, handle, indent=2)
        print(json.dumps(state, indent=2))
    elif args.command == "set":
        if bool(args.port) == bool(args.url):
            parser.error("set needs exactly one of --port or --url")
        for p in platforms(args):
            dev = device(p, args)
            value = args.url or url_for(p, args.port)
            write(p, dev, value)
            print(f"{p} ({dev}): {value} (app relaunched)")
    elif args.command == "restore":
        if not args.state:
            parser.error("restore needs the state file written by save")
        with open(args.state, encoding="utf-8") as handle:
            state = json.load(handle)
        for p in platforms(args):
            if p not in state:
                continue
            dev = state[p]["device"]
            write(p, dev, state[p][KEY])
            print(f"{p} ({dev}): restored to {state[p][KEY] or '(not set)'} (app relaunched)")


if __name__ == "__main__":
    sys.exit(main())

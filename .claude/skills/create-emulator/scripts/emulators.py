#!/usr/bin/env python3
"""Create the kiosk's Android tablet emulator(s) and iPad simulator(s) from layered rules. Standard library only.

Rules, highest precedence first:
  1. constraints in .claude/skills/create-emulator/emulators.json  — project facts, never overridable (tablet, minSdk, iPad, min iOS)
  2. personal rules  .claude/emulator-rules.local.json (gitignored) — or the file in $KIOSK_EMULATOR_RULES
  3. team defaults   .claude/skills/create-emulator/emulators.json

Commands (run from the hub root):
  python3 -I .claude/skills/create-emulator/scripts/emulators.py status                 what exists, what is missing
  python3 -I .claude/skills/create-emulator/scripts/emulators.py plan   [--profile P] [--android|--ios]
  python3 -I .claude/skills/create-emulator/scripts/emulators.py create [--profile P] [--android|--ios]
  python3 -I .claude/skills/create-emulator/scripts/emulators.py verify [--profile P] [--android|--ios]   boot it, read the REAL screen/RAM, shut it down
  python3 -I .claude/skills/create-emulator/scripts/emulators.py infer-rules            propose personal rules from your existing AVDs

Personal rules file (every key optional):
{
  "android": {
    "config": { "hw.ramSize": "2048", "hw.cpu.ncore": "1" },   # any config.ini key, applied last
    "profiles": ["figma"],                                       # which profiles to create by default
    "namePrefix": "",                                            # prepended to AVD names
    "systemImage": "system-images;android-37.0;google_apis_playstore;arm64-v8a"
  },
  "ios": { "profiles": ["figma"], "runtime": "latest" | "26.5", "namePrefix": "" },
  "notes": "free text rules the skill must follow by hand (e.g. 'never more than one emulator running')"
}
"""
import argparse, glob, json, os, re, struct, subprocess, sys, tempfile, time

def _find_hub(start):
    d = start
    while d != os.path.dirname(d):
        if os.path.isfile(os.path.join(d, "workspace.config.json")):
            return d
        d = os.path.dirname(d)
    sys.exit("workspace.config.json not found above " + start)


SKILL_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HUB = _find_hub(SKILL_DIR)
TEAM = os.path.join(SKILL_DIR, "emulators.json")
PERSONAL = os.environ.get("KIOSK_EMULATOR_RULES") or os.path.join(HUB, ".claude", "emulator-rules.local.json")
SDK = os.environ.get("ANDROID_HOME") or os.environ.get("ANDROID_SDK_ROOT") or os.path.expanduser("~/Library/Android/sdk")
AVD_HOME = os.environ.get("ANDROID_AVD_HOME") or os.path.expanduser("~/.android/avd")
RESOURCE_KEYS = ["hw.ramSize", "vm.heapSize", "hw.cpu.ncore", "disk.dataPartition.size", "hw.gpu.mode",
                 "hw.camera.front", "hw.camera.back", "fastboot.forceFastBoot", "fastboot.forceColdBoot",
                 "hw.keyboard", "sdcard.size"]


def load(path):
    if not os.path.exists(path):
        return {}
    with open(path) as f:
        return json.load(f)


def vtuple(s):
    return tuple(int(x) for x in re.findall(r"\d+", s)[:3]) or (0,)


def host_ram_mb():
    try:
        return int(subprocess.check_output(["sysctl", "-n", "hw.memsize"]).strip()) // (1024 * 1024)
    except (OSError, subprocess.CalledProcessError, ValueError):
        return None


# ---------- Android ----------

def read_ini(path):
    d = {}
    with open(path, errors="replace") as f:
        for line in f:
            if "=" in line:
                k, v = line.rstrip("\n").split("=", 1)
                d[k.strip()] = v.strip()
    return d


def existing_avds():
    out = {}
    for ini in glob.glob(os.path.join(AVD_HOME, "*.avd", "config.ini")):
        out[os.path.basename(os.path.dirname(ini))[:-4]] = read_ini(ini)
    return out


def image_parts(spec):
    # "system-images;android-37.0;google_apis_playstore;arm64-v8a"
    _, platform, tag, abi = spec.split(";")
    return platform, tag, abi


def resolve_android(team, personal, profile_names):
    cons = team["constraints"]["android"]
    p_android = personal.get("android", {})
    image = p_android.get("systemImage") or team["android"]["systemImage"]
    platform, tag, abi = image_parts(image)
    issues, plans = [], []
    api = vtuple(platform)[0]
    if api < cons["minApi"]:
        issues.append(f"system image {platform} is below minSdk {cons['minApi']} (constraint) — refused")
    if abi != cons["abi"]:
        issues.append(f"ABI {abi} differs from {cons['abi']} (constraint) — refused")
    image_dir = os.path.join(SDK, "system-images", platform, tag, abi)
    sources = {}
    cfg = dict(team["android"]["config"]); sources.update({k: "team" for k in cfg})
    for k, v in p_android.get("config", {}).items():
        cfg[k] = str(v); sources[k] = "personal"
    ram = host_ram_mb()
    if ram and "hw.ramSize" in cfg and int(cfg["hw.ramSize"]) > ram // 2:
        issues.append(f"hw.ramSize {cfg['hw.ramSize']} MB is more than half the host RAM ({ram} MB) — warning")
    prefix = p_android.get("namePrefix", "")
    for pname in profile_names:
        prof = team["android"]["profiles"].get(pname)
        if not prof:
            issues.append(f"unknown android profile '{pname}'"); continue
        w, h, dens = prof["lcd"]["width"], prof["lcd"]["height"], prof["lcd"]["density"]
        sw = min(w, h) * 160 // dens
        if sw < cons["minSmallestWidthDp"]:
            issues.append(f"profile {pname}: smallest width {sw}dp < {cons['minSmallestWidthDp']}dp (constraint) — refused")
        name = prefix + prof["name"]
        c = {
            "AvdId": name, "avd.ini.displayname": prof["displayName"], "avd.ini.encoding": "UTF-8",
            "PlayStore.enabled": "true" if "playstore" in tag else "false",
            "abi.type": abi, "hw.cpu.arch": "arm64" if abi.startswith("arm64") else abi,
            "hw.device.manufacturer": "Google", "hw.device.name": "pixel_tablet",
            "hw.lcd.width": str(max(w, h)), "hw.lcd.height": str(min(w, h)), "hw.lcd.density": str(dens),
            "hw.initialOrientation": cons["orientation"], "hw.mainKeys": "no", "hw.dPad": "no", "hw.trackBall": "no",
            "hw.accelerometer": "yes", "hw.gyroscope": "yes", "hw.sensors.orientation": "yes", "hw.audioInput": "yes",
            "hw.battery": "yes", "hw.sdCard": "yes", "sdcard.size": "512M",
            "image.sysdir.1": f"system-images/{platform}/{tag}/{abi}/", "tag.id": tag, "tag.ids": tag,
            "target": platform, "showDeviceFrame": "no", "skin.dynamic": "yes",
            "skin.name": f"{max(w, h)}x{min(w, h)}", "runtime.network.latency": "none",
            "runtime.network.speed": "full",
        }
        c.update(cfg)  # team + personal resource rules
        # constraints re-applied last so a personal raw key can't break them
        c["hw.initialOrientation"] = cons["orientation"]; c["abi.type"] = abi
        plans.append({"profile": pname, "name": name, "exists": name in existing_avds(), "smallestWidthDp": sw,
                      "dp": f"{max(w, h) * 160 // dens}x{min(w, h) * 160 // dens}", "config": c})
    return {"image": image, "imageDir": image_dir, "imageInstalled": os.path.isdir(image_dir), "sources": sources,
            "plans": plans, "issues": issues, "avdHome": AVD_HOME}


def create_android(res):
    if any("refused" in i for i in res["issues"]):
        return ["refused: " + "; ".join(i for i in res["issues"] if "refused" in i)]
    if not res["imageInstalled"]:
        return [f"system image missing at {res['imageDir']}. Install it in Android Studio > SDK Manager > SDK Platforms "
                f"(show package details) or: sdkmanager \"{res['image']}\""]
    out = []
    os.makedirs(AVD_HOME, exist_ok=True)
    for p in res["plans"]:
        if p["exists"]:
            out.append(f"{p['name']}: already exists, left untouched"); continue
        avd_dir = os.path.join(AVD_HOME, p["name"] + ".avd")
        os.makedirs(avd_dir)
        with open(os.path.join(AVD_HOME, p["name"] + ".ini"), "w") as f:
            f.write(f"avd.ini.encoding=UTF-8\npath={avd_dir}\npath.rel=avd/{p['name']}.avd\n"
                    f"target={p['config']['target']}\n")
        with open(os.path.join(avd_dir, "config.ini"), "w") as f:
            for k in sorted(p["config"]):
                f.write(f"{k}={p['config'][k]}\n")
        out.append(f"{p['name']}: created ({p['dp']} dp, ram {p['config'].get('hw.ramSize')} MB, "
                   f"cores {p['config'].get('hw.cpu.ncore')})")
    return out


# ---------- iOS ----------

def simctl_json(*args):
    return json.loads(subprocess.check_output(["xcrun", "simctl", "list", "-j", *args]))


def resolve_ios(team, personal, profile_names):
    cons = team["constraints"]["ios"]
    p_ios = personal.get("ios", {})
    issues, plans = [], []
    try:
        runtimes = [r for r in simctl_json("runtimes")["runtimes"]
                    if r.get("platform") == "iOS" and r.get("isAvailable")]
        dtypes = {d["identifier"]: d for d in simctl_json("devicetypes")["devicetypes"]}
        devices = simctl_json("devices", "available")["devices"]
    except (OSError, subprocess.CalledProcessError) as e:
        return {"plans": [], "issues": [f"xcrun simctl unavailable: {e}"]}
    want = p_ios.get("runtime") or team["ios"].get("runtime", "latest")
    # Skip device-specific runtimes (e.g. ...SimRuntime.iOS-27-2-iPhone19-4): they don't run iPads.
    runtimes = [r for r in runtimes if vtuple(r["version"]) >= vtuple(cons["minRuntime"])
                and "iPhone" not in r["identifier"]]
    if want != "latest":
        runtimes = [r for r in runtimes if r["version"].startswith(want)]
    if not runtimes:
        issues.append(f"no available iOS runtime matching '{want}' and >= {cons['minRuntime']} — install one in "
                      f"Xcode > Settings > Components")
        return {"plans": [], "issues": issues}
    runtime = sorted(runtimes, key=lambda r: vtuple(r["version"]))[-1]
    existing = {d["name"]: d["udid"] for d in devices.get(runtime["identifier"], [])}
    prefix = p_ios.get("namePrefix", "")
    for pname in profile_names:
        prof = team["ios"]["profiles"].get(pname)
        if not prof:
            issues.append(f"unknown ios profile '{pname}'"); continue
        chosen = None
        for dt in prof["deviceTypes"]:
            d = dtypes.get(dt)
            if not d or d.get("productFamily") != cons["productFamily"]:
                continue
            lo, hi = vtuple(d.get("minRuntimeVersionString", "0")), vtuple(d.get("maxRuntimeVersionString", "999"))
            if lo <= vtuple(runtime["version"]) <= hi:
                chosen = d; break
        if not chosen:
            issues.append(f"profile {pname}: none of its iPad device types supports iOS {runtime['version']}"); continue
        name = prefix + prof["name"]
        plans.append({"profile": pname, "name": name, "deviceType": chosen["name"], "deviceTypeId": chosen["identifier"],
                      "runtime": runtime["name"], "runtimeId": runtime["identifier"], "exists": name in existing,
                      "udid": existing.get(name)})
    return {"plans": plans, "issues": issues}


def create_ios(res):
    out = []
    for p in res["plans"]:
        if p["exists"]:
            out.append(f"{p['name']}: already exists ({p['udid']}), left untouched"); continue
        udid = subprocess.check_output(["xcrun", "simctl", "create", p["name"], p["deviceTypeId"], p["runtimeId"]],
                                       text=True).strip()
        out.append(f"{p['name']}: created {udid} ({p['deviceType']}, {p['runtime']})")
    return out



# ---------- verify (boots the device, reports what it really got) ----------

def sh(*cmd, timeout=30):
    try:
        r = subprocess.run(list(cmd), capture_output=True, text=True, timeout=timeout)
        return (r.stdout + r.stderr).strip()
    except (OSError, subprocess.TimeoutExpired) as e:
        return f"error: {e}"


def free_port():
    adb = os.path.join(SDK, "platform-tools", "adb")
    used = set(re.findall(r"emulator-(\d+)", sh(adb, "devices")))
    return next(str(p) for p in range(5584, 5555, -2) if str(p) not in used)


def verify_android(plan):
    emulator = os.path.join(SDK, "emulator", "emulator")
    adb = os.path.join(SDK, "platform-tools", "adb")
    if not plan["exists"]:
        return {"name": plan["name"], "error": "AVD does not exist; run `create` first"}
    port = free_port(); serial = f"emulator-{port}"
    log = tempfile.NamedTemporaryFile(prefix="kiosk-emu-", suffix=".log", delete=False)
    proc = subprocess.Popen([emulator, "-avd", plan["name"], "-port", port, "-no-window", "-no-audio", "-no-snapshot",
                             "-no-boot-anim", "-read-only"], stdout=log, stderr=subprocess.STDOUT)
    booted, deadline = False, time.time() + 300
    try:
        while time.time() < deadline and proc.poll() is None:
            out = sh(adb, "-s", serial, "shell", "getprop", "sys.boot_completed")
            if "offline" in out:
                sh(adb, "-s", serial, "reconnect", "offline")
            elif out.strip() == "1":
                booted = True; break
            time.sleep(3)
        info = {}
        if booted:
            def gp(*a): return sh(adb, "-s", serial, "shell", *a)
            mem = re.search(r"MemTotal:\s+(\d+) kB", gp("cat", "/proc/meminfo"))
            info = {"wmSize": gp("wm", "size").replace("Physical size: ", ""),
                    "density": gp("wm", "density").replace("Physical density: ", ""),
                    "apiLevel": gp("getprop", "ro.build.version.sdk"),
                    "guestMemTotalMb": int(mem.group(1)) // 1024 if mem else None}
    finally:
        sh(adb, "-s", serial, "emu", "kill")
        try:
            proc.wait(timeout=20)
        except subprocess.TimeoutExpired:
            proc.terminate()
    text = open(log.name, errors="replace").read()
    bumped = re.search(r"Increasing RAM size to (\d+)MB", text)
    requested = int(plan["config"].get("hw.ramSize", 0))
    res = {"name": plan["name"], "booted": booted, "requestedRamMb": requested,
           "effectiveRamMb": int(bumped.group(1)) if bumped else requested, **info}
    if bumped and int(bumped.group(1)) > requested:
        res["warning"] = (f"the emulator raised RAM from {requested} MB to {bumped.group(1)} MB for this system image: "
                          f"a hw.ramSize rule below that floor has no effect. To go lower, use an older system image "
                          f"(>= minSdk) or accept the floor; verify again after changing it.")
    if not booted:
        res["error"] = "did not finish booting in 5 minutes; see " + log.name
    else:
        os.unlink(log.name)
    return res


def verify_ios(plan):
    if not plan["exists"]:
        return {"name": plan["name"], "error": "simulator does not exist; run `create` first"}
    udid = plan["udid"]
    was_booted = "(Booted)" in sh("xcrun", "simctl", "list", "devices", udid)
    if not was_booted:
        sh("xcrun", "simctl", "boot", udid)
    status = sh("xcrun", "simctl", "bootstatus", udid, "-b", timeout=240)
    shot = os.path.join(tempfile.gettempdir(), f"kiosk-sim-{udid}.png")
    sh("xcrun", "simctl", "io", udid, "screenshot", shot)
    size = None
    try:
        with open(shot, "rb") as f:
            head = f.read(24)
        size = list(struct.unpack(">II", head[16:24]))
        os.unlink(shot)
    except (OSError, struct.error):
        pass
    if not was_booted:
        sh("xcrun", "simctl", "shutdown", udid)
    return {"name": plan["name"], "udid": udid, "deviceType": plan["deviceType"], "runtime": plan["runtime"],
            "screenshotPx": size, "note": "native orientation (portrait for iPad); apps that lock landscape rotate at launch",
            "booted": size is not None, "status": status.splitlines()[-1] if status else ""}

# ---------- commands ----------

def profiles_for(team, personal, platform, arg):
    if arg:
        return [arg]
    pers = personal.get(platform, {}).get("profiles")
    if pers:
        return pers
    return [n for n, p in team[platform]["profiles"].items() if p.get("default")]


def infer_rules():
    avds = existing_avds()
    if not avds:
        return {"message": "no existing AVDs to infer from"}
    common = {}
    for k in RESOURCE_KEYS:
        vals = {c.get(k) for c in avds.values()}
        if len(vals) == 1 and None not in vals:
            common[k] = vals.pop()
    return {"inferredFrom": sorted(avds), "suggestedPersonalRules": {"android": {"config": common}},
            "saveTo": PERSONAL}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["status", "plan", "create", "verify", "infer-rules"])
    ap.add_argument("--profile")
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--android", action="store_true")
    g.add_argument("--ios", action="store_true")
    a = ap.parse_args()
    team, personal = load(TEAM), load(PERSONAL)

    if a.cmd == "infer-rules":
        print(json.dumps(infer_rules(), indent=2)); return
    do_android, do_ios = not a.ios, not a.android
    result = {"personalRulesFile": PERSONAL if personal else None, "personalNotes": personal.get("notes")}
    if do_android:
        res = resolve_android(team, personal, profiles_for(team, personal, "android", a.profile))
        if a.cmd == "status":
            result["android"] = {"wanted": [{"name": p["name"], "exists": p["exists"]} for p in res["plans"]],
                                 "imageInstalled": res["imageInstalled"], "otherAvds": sorted(existing_avds())}
        elif a.cmd == "plan":
            result["android"] = res
        elif a.cmd == "verify":
            result["android"] = {"verified": [verify_android(p) for p in res["plans"]], "issues": res["issues"]}
        else:
            result["android"] = {"created": create_android(res), "issues": res["issues"]}
    if do_ios:
        res = resolve_ios(team, personal, profiles_for(team, personal, "ios", a.profile))
        if a.cmd == "status":
            result["ios"] = {"wanted": [{"name": p["name"], "exists": p["exists"], "udid": p["udid"]}
                                        for p in res["plans"]], "issues": res["issues"]}
        elif a.cmd == "plan":
            result["ios"] = res
        elif a.cmd == "verify":
            result["ios"] = {"verified": [verify_ios(p) for p in res["plans"]], "issues": res["issues"]}
        else:
            result["ios"] = {"created": create_ios(res) if res["plans"] else [], "issues": res["issues"]}
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as e:
        print(json.dumps({"error": f"{type(e).__name__}: {e}"}))
        sys.exit(2)

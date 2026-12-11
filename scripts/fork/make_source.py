#!/usr/bin/env python3
"""Write fork-source.json, an AltStore-style source (SideStore, AltStore, LiveContainer) for this fork's Husk builds.

make_source.py IPA TAG REPO SHORT_SHA OUT

The newest release goes first, read from the IPA itself (bundle id, version, build, minimum iOS, size), so the source
always installs the latest build; the five before it stay listed.
"""
import datetime, json, os, plistlib, re, sys, zipfile

ipa, tag, repo, sha, out = sys.argv[1:6]
with zipfile.ZipFile(ipa) as z:
    name = next(n for n in z.namelist() if re.fullmatch(r"Payload/[^/]+\.app/Info\.plist", n))
    info = plistlib.loads(z.read(name))

owner = repo.split("/")[0]
raw = f"https://raw.githubusercontent.com/{repo}/main"
icon = f"{raw}/src/app/Husk/Assets.xcassets/AppIcon.appiconset/Icon-Default.png"
version = {
    "version": info["CFBundleShortVersionString"],
    "buildVersion": info["CFBundleVersion"],
    "date": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    "localizedDescription": f"{owner}'s fork, {tag} (commit {sha}).",
    "downloadURL": f"https://github.com/{repo}/releases/download/{tag}/{os.path.basename(ipa)}",
    "size": os.path.getsize(ipa),
    "minOSVersion": info.get("MinimumOSVersion", "15.0"),
}

old = []
if os.path.exists(out):
    try:
        old = [v for v in json.load(open(out))["apps"][0]["versions"] if v.get("downloadURL") != version["downloadURL"]]
    except (KeyError, IndexError, ValueError):
        old = []

source = {
    "name": f"Husk ({owner}'s fork)",
    "identifier": f"io.github.{owner.lower()}.husk.source",
    "subtitle": "Husk builds from this fork.",
    "description": f"Husk built from github.com/{repo}. Add this source in LiveContainer, SideStore or AltStore.",
    "iconURL": icon,
    "website": f"https://github.com/{repo}",
    "tintColor": "#5865F2",
    "featuredApps": [info["CFBundleIdentifier"]],
    "apps": [{
        "name": "Husk",
        "bundleIdentifier": info["CFBundleIdentifier"],
        "developerName": f"Leviidev ({owner}'s fork)",
        "subtitle": "Android apps and games on your iPhone.",
        "localizedDescription": f"Husk runs Android apps and games on iPhone. This is {owner}'s fork, built on GitHub Actions; each release is listed with the commit it was built from.",
        "iconURL": icon,
        "tintColor": "#5865F2",
        "category": "utilities",
        "versions": [version] + old[:5],
    }],
    "news": [],
}
with open(out, "w") as f:
    json.dump(source, f, indent=2, ensure_ascii=False)
    f.write("\n")
print(f"{out}: {tag} {version['version']} ({version['buildVersion']}), {version['size']} bytes")

"""Do the files that people get still carry the signs by which phone and watch find each other?  signs.py  (after the build)"""
import sys, zipfile

SIGNS = {"app": "dialed_phone_app", "wear": "dialed_wfp_install"}
bad = 0
for m, sign in SIGNS.items():
    for path in (f"{m}/build/outputs/apk/release/{m}-release.apk", f"{m}/build/outputs/bundle/release/{m}-release.aab"):
        z = zipfile.ZipFile(path)
        table = z.read("base/resources.pb" if path.endswith("aab") else "resources.arsc")
        for word in ("android_wear_capabilities", sign):
            there = word.encode() in table or word.encode("utf-16le") in table
            print("ok     " if there else "MISSING", word, path)
            bad += not there
if bad:
    print("::error::phone and watch cannot find each other: see res/raw/keep.xml")
sys.exit(bool(bad))

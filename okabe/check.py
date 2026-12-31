"""Looks into the finished APK: python -I check.py <apk> <build-tools folder>"""
import pathlib
import re
import subprocess
import sys
import zipfile

apk, tools = sys.argv[1], pathlib.Path(sys.argv[2])
PACKAGE = "org.fossify.voicerecorder.okabe"
ALLOWED = {
    "android.permission.WAKE_LOCK",
    "android.permission.RECORD_AUDIO",
    "android.permission.FOREGROUND_SERVICE",
    "android.permission.FOREGROUND_SERVICE_MICROPHONE",
    "android.permission.POST_NOTIFICATIONS",
    "android.permission.WRITE_EXTERNAL_STORAGE",
    "android.permission.READ_EXTERNAL_STORAGE",  # Android adds it by itself to the one above, same limit
    "org.fossify.android.permission.WRITE_GLOBAL_SETTINGS",
}
bad = []


def need(ok, text):
    print(("ok    " if ok else "WRONG ") + text)
    if not ok:
        bad.append(text)


def dump(*args):
    return subprocess.run([tools / "aapt2", "dump", *args, apk], check=True, capture_output=True, text=True).stdout


badging = dump("badging")
print("\n".join(l for l in badging.splitlines() if re.match(r"package:|minSdk|targetSdk|native-code|application-label:", l)))
need(f"package: name='{PACKAGE}'" in badging, "own package name")
need("versionName='1.7.5+okabe'" in badging, "version")
labels = set(re.findall(r"^application-label(?:-[^:]+)?:'([^']*)'", badging, flags=re.M))
need(labels == {"Voice Recorder Okabe"}, f"own label in every language: {labels}")
need("application-debuggable" not in badging, "not debuggable")

permissions = set(re.findall(r"uses-permission(?:-sdk-23)?: name='([^']+)'", badging))
print("\n".join("      " + p for p in sorted(permissions)))
need(permissions <= ALLOWED, f"only the expected permissions, extra: {sorted(permissions - ALLOWED)}")
need("android.permission.INTERNET" not in permissions, "no INTERNET permission")

manifest = dump("xmltree", "--file", "AndroidManifest.xml")
authorities = re.findall(r'authorities\(0x\w+\)="([^"]+)"', manifest)
need(authorities and all(a.startswith(PACKAGE + ".") for a in authorities), f"providers belong to this package: {authorities}")
declared = re.findall(r'E: permission \(line.*?name\(0x\w+\)="([^"]+)"', manifest, flags=re.S)
need(all(p.startswith(PACKAGE + ".") for p in declared), f"declares no permission of the original app: {declared}")
aliases = re.findall(r'E: activity-alias \(line.*?name\(0x\w+\)="([^"]+)"', manifest, flags=re.S)
need(len(aliases) == 19 and all(a.startswith(PACKAGE + ".activities.SplashActivity.") for a in aliases),
     f"{len(aliases)} launcher icons under the new package name")
need("#ff33d5ca" in dump("resources").lower(), "teal icon background")

with zipfile.ZipFile(apk) as z:
    names = z.namelist()
    dex = b"".join(z.read(n) for n in names if n.endswith(".dex"))
need(not [n for n in names if re.fullmatch(r"META-INF/.*\.(RSA|DSA|EC|SF)", n)], "no v1 signature")
need(b"APK Sig Block 42" not in pathlib.Path(apk).read_bytes(), "no v2 or v3 signature")
for text in (b"Ljava/net/HttpURLConnection;", b"Ljava/net/Socket;", b"Lokhttp3/", b"Landroid/webkit/WebView;",
             b"Ldalvik/system/DexClassLoader;", b"Lcom/google/firebase/", b"Lcom/google/android/gms/"):
    print(("note  has " if text in dex else "ok    no ") + text.decode())
print("web addresses in the code:")
print("\n".join("      " + u.decode() for u in sorted(set(re.findall(rb"https?://[\w./?=&%-]+", dex)))))
native = sorted(n for n in names if n.endswith(".so"))
print("native files:", native)
need("lib/arm64-v8a/libandroidlame.so" in native, "MP3 encoder for arm64 is there")
sys.exit(f"{len(bad)} checks failed" if bad else 0)

"""Changes to Fossify Voice Recorder 1.7.5 for the unofficial Okabe build.

Usage: python -I patch.py <Voice-Recorder folder>
Every edit names the exact text it expects and stops the build if that is not there.
"""
import pathlib
import re
import sys

NAME = "Voice Recorder Okabe"
APP = pathlib.Path(sys.argv[1])


def edit(path, *changes):
    """Each change is (old, new) or (old, new, how many times old must be there)."""
    target = APP / path
    text = target.read_bytes().decode("utf-8")
    if "\r\n" in text:
        sys.exit(f"{path}: Windows line ends, check out with core.eol=lf")
    for old, new, *count in changes:
        wanted = count[0] if count else 1
        found = text.count(old)
        if found != wanted:
            sys.exit(f"{path}: expected {wanted} of {old[:70]!r}, found {found}")
        text = text.replace(old, new)
    target.write_bytes(text.encode("utf-8"))


# --- 1. Own package, so it installs beside the original. The code's own namespace stays as it is -------
edit("app/build.gradle.kts",
     ('applicationId = project.property("APP_ID").toString()\n',
      'applicationId = project.property("APP_ID").toString() + ".okabe"\n'),
     ('versionName = project.property("VERSION_NAME").toString()\n',
      'versionName = project.property("VERSION_NAME").toString() + "+okabe"\n'))

# The shared library looks for the coloured launcher icons under the package name, so they must carry the new one
MANIFEST = "app/src/main/AndroidManifest.xml"
edit(MANIFEST,
     ('android:name=".activities.SplashActivity.', 'android:name="${applicationId}.activities.SplashActivity.', 19))

# --- 2. No network permission, even if a library asked for one one day ---------------------------------
edit(MANIFEST, (
    '    <uses-feature\n        android:name="android.hardware.faketouch"',
    '    <!-- Okabe build: stays offline -->\n'
    '    <uses-permission android:name="android.permission.INTERNET" tools:node="remove" />\n'
    '    <uses-permission android:name="android.permission.ACCESS_NETWORK_STATE" tools:node="remove" />\n\n'
    '    <uses-feature\n        android:name="android.hardware.faketouch"'))

# --- 3. A paused MP3 recording no longer keeps a processor core busy (upstream issue 324) ----------------
edit("app/src/main/kotlin/org/fossify/voicerecorder/recorder/Mp3Recorder.kt", (
    "                        }\n                    }\n                }\n            }\n        }\n    }\n",
    "                        }\n                    }\n                } else {\n"
    "                    Thread.sleep(PAUSE_CHECK_MS)\n"
    "                }\n            }\n        }\n    }\n"))
mp3 = APP / "app/src/main/kotlin/org/fossify/voicerecorder/recorder/Mp3Recorder.kt"
mp3.write_bytes(mp3.read_bytes().rstrip(b"\n") + b"\n\nprivate const val PAUSE_CHECK_MS = 20L\n")

# --- 4. Fewer places code can come from, and a checked Gradle ------------------------------------------
edit("settings.gradle.kts",
     ("        mavenLocal()\n", ""),
     ('        maven { setUrl("https://www.jitpack.io") }\n',
      '        maven {\n            setUrl("https://www.jitpack.io")\n            content {\n'
      '                includeGroupByRegex("com\\\\.github\\\\..*")\n'
      '                includeGroup("org.fossify")\n            }\n        }\n'))
edit("gradle/wrapper/gradle-wrapper.properties", (
    "gradle-9.9.4-bin.zip\n",
    "gradle-9.9.4-bin.zip\n"
    "distributionSha256Sum=b2e9488498a2495d12f499d55c9a16fc48b1961ef051d384e13276e333de9f9b\n"))

# --- 5. Own name and icon colour. The theme inside the app is untouched --------------------------------
edit("app/src/main/res/values/ic_launcher_background.xml", ("#106D20", "#33D5CA"))
edit("app/src/main/res/values/donottranslate.xml", (">Fossify Voice Recorder<", f">{NAME}<"))
changed = 0
for file in sorted((APP / "app/src/main/res").glob("values*/strings.xml")):
    text, n = re.subn(r'(<string name="app_launcher_name">)[^<]*(</string>)', rf"\g<1>{NAME}\g<2>",
                      file.read_bytes().decode("utf-8"))
    changed += n
    file.write_bytes(text.encode("utf-8"))
if changed != 59:
    sys.exit(f"launcher name changed in {changed} languages, expected 59")
print("patched")

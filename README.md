# Voice Recorder Okabe

An **unofficial**, modified Android build of [Fossify Voice Recorder](https://github.com/FossifyOrg/Voice-Recorder) by the
Fossify project. It is not made, checked, endorsed or supported by them. For the official app go to
[FossifyOrg/Voice-Recorder](https://github.com/FossifyOrg/Voice-Recorder/releases), and please don't report problems with this
build there.

This repo holds only the recipe: a patch script, checks and the workflow. The workflow fetches the source of version 1.7.5 at
commit `73fa718d201e0c07344505d281cc9bc71a65a8b5` and stops if it differs.

## What is different from upstream

- Package `org.fossify.voicerecorder.okabe`, so it installs beside the official app.
- Own name, and a teal (#33D5CA) background for the default launcher icon. The theme inside the app is the same.
- A paused MP3 recording no longer keeps a processor core busy
  ([upstream issue 324](https://github.com/FossifyOrg/Voice-Recorder/issues/324)).
- The internet permission is blocked in the manifest. Upstream does not ask for it either; this keeps it so.
- Build: no local Maven folder, JitPack only for `com.github.*` and `org.fossify`, and those files must match the hashes in
  `okabe/jitpack.sha256`. The Gradle download is checked too.

The app has no update check, upstream or here. Look here or at upstream now and then.

The privacy policy link in About leads to a page name that does not exist, because the package name is different. The policy of
the original app is at <https://www.fossify.org/policy/voicerecorder>.

## Releases

The workflow has no key and its APK is unsigned. The APK in the releases is that file, signed afterwards. Certificate SHA-256:
`5487bba655b75523bcbb0f235f5afeb76bc8c0cc85f0b212ad5fcfbbc436bd54`

## Licence

GPL-3.0, like the original. Copyright of the app stays with the Fossify contributors and, before them, the Simple Mobile Tools
contributors. The complete source is the commit above plus the `okabe` folder here.

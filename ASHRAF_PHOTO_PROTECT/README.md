# ASHRAF PHOTO PROTECT

Android app for local photo documentation.

## Build
Run `gradle assembleDebug` from this directory.
APK: `app/build/outputs/apk/debug/app-debug.apk`

## Privacy and evidence
- No account, network permission, or cloud backup.
- Original files and JSON proof records are kept in app-private storage.
- A fixed private identifier is generated once on the device and reused.
- A sequential ID is assigned to each imported image.
- SHA-256 is calculated over the imported original bytes.
- JPEG share copies receive an EXIF UserComment containing the private ID, serial, and original hash.
- Other image formats currently rely on the local JSON proof record.
- The archived original is not modified.

EXIF can be removed or edited. A hash proves file integrity only when compared with a previously preserved hash. A device-local timestamp is not an independent trusted timestamp. This app organizes evidence; it does not guarantee legal authorship or prove who physically took a photo.


Build pipeline trigger: Android APK build is configured in GitHub Actions.

Build retry after JVM target compatibility fix.

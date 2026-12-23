#!/bin/bash
# शहादा राइड का APK बनाता है। Ubuntu पर एक बार:  sudo apt install aapt apksigner zipalign dalvik-exchange android-sdk-platform-23 default-jdk
# चलाएँ:  ./build.sh key.jks पासवर्ड     (key.jks न हो तो नई बनती है; वही की हर अपडेट के लिए सँभालकर रखें)
set -e
cd "$(dirname "$0")"
KEY=$(realpath -m "${1:-test-key.jks}"); PASS=${2:-android}; JAR=${ANDROID_JAR:-/usr/lib/android-sdk/platforms/android-23/android.jar}
rm -rf build && mkdir -p build/assets/www/vendor build/classes build/dex
cp ../voices.js ../sounds.js ../music.js build/assets/www/ && cp vendor/* build/assets/www/vendor/
python3 - <<'P'
s=open('../index.html').read()
def r(a,b):
    global s
    assert s.count(a)==1,a
    s=s.replace(a,b)
f=''.join("@font-face{font-family:'Baloo 2';font-weight:400 800;font-display:swap;src:url(vendor/baloo-2-%s-wght-normal.woff2) format('woff2');unicode-range:%s}"%q for q in (
 ('devanagari','U+0900-097F,U+1CD0-1CF9,U+200C-200D,U+20A8,U+20B9,U+20F0,U+25CC,U+A830-A839,U+A8E0-A8FF'),('latin-ext','U+0100-02BA,U+1E00-1E9F,U+1EF2-1EFF'),('latin','U+0000-00FF,U+2000-206F,U+20AC,U+2191,U+2193,U+2212,U+2215')))
r('<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Baloo+2:wght@500;700;800&display=swap" media="print" onload="this.media=\'all\'">','<style>'+f+'</style>')
r('https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.min.js','vendor/three.min.js')
open('build/assets/www/index.html','w').write(s)
P
aapt package -f -m -J build -M AndroidManifest.xml -S res -I "$JAR"
javac -nowarn -Xlint:-options --release 8 -cp "$JAR" -d build/classes $(find java build -name '*.java')
dalvik-exchange --dex --min-sdk-version=24 --output=build/dex/classes.dex build/classes
aapt package -f -M AndroidManifest.xml -S res -A build/assets -I "$JAR" -0 arsc -0 woff2 -F build/raw.apk build/dex
zipalign -f -p 4 build/raw.apk build/aligned.apk
[ -f "$KEY" ] || keytool -genkeypair -keystore "$KEY" -storepass "$PASS" -keypass "$PASS" -alias shahada -keyalg RSA -keysize 2048 -validity 10000 -dname "CN=Shahada Ride" >/dev/null 2>&1
apksigner sign --ks "$KEY" --ks-pass "pass:$PASS" --ks-key-alias shahada --min-sdk-version 24 --out build/shahada-ride.apk build/aligned.apk
apksigner verify --verbose --min-sdk-version 24 build/shahada-ride.apk | head -5
ls -la build/shahada-ride.apk

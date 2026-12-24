#!/bin/bash
# haz.sh : compila P4SD.apk con las herramientas libres de Ubuntu sacadas en ./sdk (sin instalar nada). La clave de firma no va al repo. Antes: export CLAVE=una-clave-tuya
cd "$(dirname "$(readlink -f "$0")")"; K=$PWD/sdk; J=$K/usr/lib/jvm/java-17-openjdk-amd64/bin; A=$K/usr/lib/android-sdk/platforms/android-23/android.jar; export LD_LIBRARY_PATH=$K/usr/lib:$K/usr/lib/x86_64-linux-gnu:$K/usr/lib/x86_64-linux-gnu/android; set -e
rm -rf o; mkdir -p o/c o/gen; [ -f res/drawable/icono.png ] || { echo falta icono; exit 1; }
$K/usr/lib/android-sdk/build-tools/debian/aapt package -f -M AndroidManifest.xml -S res -A assets -I $A -J o/gen -F o/a.apk
$J/javac -nowarn -encoding UTF-8 -source 7 -target 7 -bootclasspath $A -d o/c $(find src o/gen -name "*.java") 2>&1 | grep -v "^warning\|^[0-9]* warn\|^Note" || true
$J/java -cp $K/usr/share/java/com.android.dx.jar com.android.dx.command.Main --dex --output=o/classes.dex o/c
(cd o; $K/usr/lib/android-sdk/build-tools/debian/aapt add a.apk classes.dex >/dev/null)
$K/usr/lib/android-sdk/build-tools/debian/zipalign -f 4 o/a.apk o/b.apk
[ -f clave.p12 ] || $J/keytool -genkeypair -keystore clave.p12 -storetype PKCS12 -storepass "$CLAVE" -alias p4 -keyalg RSA -keysize 2048 -validity 10000 -dname "CN=P4 a la SD (beta)" 2>/dev/null
S="$J/java -cp $K/usr/share/java/apksigner.jar:$K/usr/share/java/apksig.jar com.android.apksigner.ApkSignerTool"; $S sign --ks clave.p12 --ks-pass "pass:$CLAVE" --out P4SD.apk o/b.apk; $S verify -v P4SD.apk | head -5; ls -la P4SD.apk

"""Build a sideloadable Android test APK using the official Android SDK and a JDK."""

import os
import pathlib
import shutil
import subprocess
import tempfile
import zipfile

root = pathlib.Path(__file__).resolve().parents[1]
sdk = pathlib.Path(
    os.getenv("ANDROID_HOME")
    or os.getenv("ANDROID_SDK_ROOT")
    or pathlib.Path(os.environ["LOCALAPPDATA"]) / "Android/sdk"
)
jdk = pathlib.Path(
    os.getenv("JAVA_HOME") or "C:/Program Files/Android/Android Studio/jbr"
)
tools = sdk / "build-tools/36.0.0"
android = sdk / "platforms/android-36/android.jar"
os.environ["JAVA_HOME"] = str(jdk)
os.environ["PATH"] = str(jdk / "bin") + os.pathsep + os.environ["PATH"]
exe = ".exe" if os.name == "nt" else ""
bat = ".bat" if os.name == "nt" else ""


def run(*args):
    subprocess.run(list(map(str, args)), check=True)


output = root / "output/android/AshaSathi.apk"
output.parent.mkdir(parents=True, exist_ok=True)
key = pathlib.Path.home() / ".android/debug.keystore"
key.parent.mkdir(exist_ok=True)
if not key.exists():
    run(
        jdk / "bin" / ("keytool" + exe),
        "-genkeypair",
        "-keystore",
        key,
        "-storepass",
        "android",
        "-keypass",
        "android",
        "-alias",
        "androiddebugkey",
        "-dname",
        "CN=Android Debug",
        "-keyalg",
        "RSA",
        "-validity",
        "10000",
    )
with tempfile.TemporaryDirectory() as temp:
    work = pathlib.Path(temp)
    classes = work / "classes"
    classes.mkdir()
    generated = work / "generated"
    generated.mkdir()
    compiled = work / "resources.zip"
    apk = work / "unsigned.apk"
    aapt = tools / ("aapt2" + exe)
    run(aapt, "compile", "--dir", root / "mobile/res", "-o", compiled)
    run(
        aapt,
        "link",
        "-I",
        android,
        "--manifest",
        root / "mobile/AndroidManifest.xml",
        "--java",
        generated,
        "-o",
        apk,
        compiled,
    )
    sources = sorted((root / "mobile/src").glob("*.java")) + sorted(
        generated.rglob("*.java")
    )
    run(
        jdk / "bin" / ("javac" + exe),
        "--release",
        "8",
        "-encoding",
        "UTF-8",
        "-classpath",
        android,
        "-d",
        classes,
        *sources,
    )
    archive = shutil.make_archive(str(work / "classes"), "zip", classes)
    jar = work / "classes.jar"
    pathlib.Path(archive).rename(jar)
    run(
        tools / ("d8" + bat), "--lib", android, "--min-api", "26", "--output", work, jar
    )
    with zipfile.ZipFile(apk, "a") as z:
        z.write(work / "classes.dex", "classes.dex")
    aligned = work / "aligned.apk"
    run(tools / ("zipalign" + exe), "-f", "4", apk, aligned)
    run(
        tools / ("apksigner" + bat),
        "sign",
        "--ks",
        key,
        "--ks-pass",
        "pass:android",
        "--key-pass",
        "pass:android",
        "--out",
        output,
        aligned,
    )
    run(tools / ("apksigner" + bat), "verify", "--verbose", output)
print(output)

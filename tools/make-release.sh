#!/bin/sh
# SPDX-License-Identifier: GPL-3.0-or-later
#
# Builds an installable Obdaryn for macOS: dist/Obdaryn-<version>.dmg
#
#   tools/make-release.sh              ad-hoc signature, for your own Macs
#   tools/make-release.sh --notarize   signed with the Developer ID certificate and
#                                      notarized by Apple, for publishing
#
# Steps: Release build, unit tests, a self-contained Obdaryn.app (Qt copied
# in by macdeployqt), the signature, then a disk image with an Applications
# shortcut. Everything runs on this Mac; only --notarize uploads anything (the
# finished app and disk image, to Apple's notary service).
#
# --notarize needs a one-time setup (docs/RELEASE.md) and reads two optional variables:
#   OBDARYN_SIGN_IDENTITY    the certificate's name or SHA-1, when the keychain
#                            holds more than one Developer ID Application
#   OBDARYN_NOTARY_PROFILE   the notarytool keychain profile (default: obdaryn)
#
# The installer is built with the official Qt binaries, not Homebrew's: Homebrew
# builds Qt for the newest macOS only, the official Qt runs on macOS 14.4 and
# later, on Apple Silicon and Intel. Install it once (docs/RELEASE.md):
#   python3 -m venv /tmp/aqt && /tmp/aqt/bin/pip install aqtinstall
#   /tmp/aqt/bin/aqt install-qt mac desktop 6.12.0 clang_64 --outputdir ~/Qt
set -e

NOTARIZE=0
for arg in "$@"; do
    case "$arg" in
        --notarize) NOTARIZE=1 ;;
        *) echo "Unknown option: $arg" >&2; exit 2 ;;
    esac
done

DIR=$(cd "$(dirname "$0")/.." && pwd)
QT=${QT:-$HOME/Qt/6.12.0/macos}
# The oldest macOS the official Qt supports, and both Mac architectures.
MIN_MACOS=14.4
ARCHS="arm64;x86_64"
BUILD="$DIR/build-release"
DIST="$DIR/dist"
VERSION=$(sed -n 's/^ *VERSION \([0-9.]*\).*/\1/p' "$DIR/CMakeLists.txt" | head -1)

if [ ! -x "$QT/bin/macdeployqt" ]; then
    echo "No official Qt in $QT: install it (see the top of this script), or set QT=..." >&2
    exit 1
fi

# Sends a file to Apple's notary service and waits for the verdict. notarytool's
# exit code only says the upload worked, so the status itself is read.
notarize_file() {
    RESULT=$(xcrun notarytool submit "$1" --keychain-profile "$PROFILE" \
        --wait --timeout 1h --output-format json) || true
    STATUS=$(printf '%s' "$RESULT" | plutil -extract status raw - 2>/dev/null) || STATUS=unknown
    ID=$(printf '%s' "$RESULT" | plutil -extract id raw - 2>/dev/null) || ID=
    echo "$(basename "$1"): $STATUS ${ID:+($ID)}"
    [ "$STATUS" = Accepted ] && return 0
    if [ -n "$ID" ]; then
        xcrun notarytool log "$ID" --keychain-profile "$PROFILE" >&2 || true
    else
        printf '%s\n' "$RESULT" >&2
    fi
    echo "Apple did not notarize $(basename "$1")." >&2
    exit 1
}

PROFILE=${OBDARYN_NOTARY_PROFILE:-obdaryn}
if [ "$NOTARIZE" -eq 1 ]; then
    # Checked before the build, so a missing setup shows up at once.
    FOUND=$(security find-identity -v -p codesigning | grep '"Developer ID Application: ' || true)
    if [ -n "${OBDARYN_SIGN_IDENTITY:-}" ]; then
        FOUND=$(printf '%s\n' "$FOUND" | grep -F -e "$OBDARYN_SIGN_IDENTITY" || true)
    fi
    if [ -z "$FOUND" ]; then
        echo "No matching Developer ID Application certificate in the keychain (docs/RELEASE.md)." >&2
        exit 1
    fi
    if [ "$(printf '%s\n' "$FOUND" | wc -l)" -ne 1 ]; then
        echo "Several Developer ID Application certificates match; set OBDARYN_SIGN_IDENTITY to one SHA-1:" >&2
        echo "$FOUND" >&2
        exit 1
    fi
    IDENTITY=$(printf '%s\n' "$FOUND" | awk '{ print $2 }')
    if ! xcrun notarytool history --keychain-profile "$PROFILE" > /dev/null; then
        echo "The notary profile \"$PROFILE\" doesn't work (docs/RELEASE.md)." >&2
        exit 1
    fi
    echo "Signing with $FOUND"
fi

echo "Obdaryn $VERSION: building (Release, macOS $MIN_MACOS+, arm64 + x86_64)..."
# --fresh: a cached Qt location from an earlier build (Homebrew, say) must not carry over.
cmake --fresh -S "$DIR" -B "$BUILD" -G Ninja -DCMAKE_BUILD_TYPE=Release -DCMAKE_PREFIX_PATH="$QT" \
      -DCMAKE_OSX_DEPLOYMENT_TARGET="$MIN_MACOS" -DCMAKE_OSX_ARCHITECTURES="$ARCHS" > /dev/null
cmake --build "$BUILD"
ctest --test-dir "$BUILD" --output-on-failure -j 4

echo "Making the app self-contained..."
# Installers of other versions stay in dist/.
mkdir -p "$DIST"
rm -rf "$DIST/Obdaryn.app" "$DIST/stage" "$DIST/submit.zip" "$DIST/Obdaryn-$VERSION.dmg"
cp -R "$BUILD/src/app/Obdaryn.app" "$DIST/"
APP="$DIST/Obdaryn.app"
# macdeployqt reports unresolved libraries of QML plugins Obdaryn never loads
# (3D, virtual keyboard, PDF) and of database drivers (Mimer, ODBC, PostgreSQL)
# that the trim below removes; those messages are expected.
"$QT/bin/macdeployqt" "$APP" -qmldir="$DIR/src/app/qml" -libpath="$QT/lib" -no-codesign -verbose=0

# macdeployqt copies every QML module Qt might need, about 48 MB the app never
# loads. Tracing the packaged app through every screen and both report formats
# (DYLD_PRINT_LIBRARIES) showed these are never opened, so they're left out:
#   - the other Qt Quick Controls styles: the app draws with Controls.Basic and
#     its own theme (FluentWinUI3, Imagine, iOS, Material, Universal, Fusion,
#     macOS, Native);
#   - SQL and LocalStorage (no database), Particles, VectorImage, the Shapes and
#     Qt Design Studio helpers, XmlListModel, FolderListModel, the QML tooling;
#   - the network-status and SVG icon plugins, and the OpenSSL and certificate-only
#     TLS backends (the adapter is plain TCP; the opt-in update check's HTTPS uses
#     macOS's own TLS, the Secure Transport backend, which stays; the app draws its
#     icons itself).
# A named list, not a pattern, so a new Qt version can't quietly lose something
# the app needs. The checks below catch a mistake: a dangling link, or a screen
# that no longer opens.
C="$APP/Contents"
for fw in QtQuickControls2FluentWinUI3 QtQuickControls2FluentWinUI3StyleImpl \
          QtQuickControls2Imagine QtQuickControls2ImagineStyleImpl \
          QtQuickControls2IOS QtQuickControls2IOSStyleImpl \
          QtQuickControls2Material QtQuickControls2MaterialStyleImpl \
          QtQuickControls2Universal QtQuickControls2UniversalStyleImpl \
          QtQuickControls2Fusion QtQuickControls2FusionStyleImpl \
          QtQuickControls2Macos QtQuickControls2MacOSStyleImpl \
          QtQuickControls2Native QtQuickNativeStyle \
          QtQuickParticles QtQuickVectorImage QtQuickVectorImageGenerator QtQuickVectorImageHelpers \
          QtQuickShapesDesignHelpers QtQmlDesignSupport QtQmlXmlListModel QtLabsFolderListModel \
          QtQmlLocalStorage QtSql; do
    rm -rf "$C/Frameworks/$fw.framework"
done
rm -rf "$C/PlugIns/sqldrivers" "$C/PlugIns/networkinformation" "$C/PlugIns/iconengines"
rm -f "$C/PlugIns/tls/libqopensslbackend.dylib" "$C/PlugIns/tls/libqcertonlybackend.dylib"
for style in fluentwinui3 imagine ios material universal fusion macos; do
    rm -f "$C/PlugIns/quick/libqtquickcontrols2${style}styleplugin.dylib" \
          "$C/PlugIns/quick/libqtquickcontrols2${style}styleimplplugin.dylib"
done
for plugin in qtquicknativestyle qtquickcontrols2nativestyle particles qquickvectorimage qquickvectorimagehelpers \
              qtquickshapesdesignhelpers qmldesignsupport qmlxmllistmodel qmlfolderlistmodel qmllocalstorage quicktooling; do
    rm -f "$C/PlugIns/quick/lib${plugin}plugin.dylib"
done
for dir in QtQuick/Controls/FluentWinUI3 QtQuick/Controls/Imagine QtQuick/Controls/iOS QtQuick/Controls/Material \
           QtQuick/Controls/Universal QtQuick/Controls/Fusion QtQuick/Controls/macOS QtQuick/Controls/Native \
           QtQuick/Controls/designer QtQuick/NativeStyle QtQuick/Particles QtQuick/VectorImage \
           QtQuick/Shapes/DesignHelpers QtQuick/LocalStorage QtQuick/tooling \
           QtQml/DesignSupport QtQml/XmlListModel Qt/labs/folderlistmodel; do
    rm -rf "$C/Resources/qml/$dir"
done

# Every Qt library a remaining binary links to must still be in the app.
echo "Checking nothing links to a library that was left out..."
MISSING=$(find "$C" -type f \( -perm -u+x -o -name '*.dylib' \) | while IFS= read -r f; do
    otool -L "$f" 2>/dev/null | awk 'NR > 1 { print $1 }' | grep '^@rpath/Qt' | while IFS= read -r dep; do
        lib=${dep#@rpath/}
        [ -e "$C/Frameworks/$lib" ] || echo "${f#$C/} needs ${lib%%/*}"
    done
done | sort -u)
if [ -n "$MISSING" ]; then
    echo "$MISSING" >&2
    exit 1
fi
# The build's Qt search path would hide a missing library on this Mac.
install_name_tool -delete_rpath "$QT/lib" "$APP/Contents/MacOS/Obdaryn" 2>/dev/null || true

# Every binary in the app must run on MIN_MACOS: a library built for a newer
# macOS (a stray Homebrew one, say) would stop the app from opening there.
echo "Checking every binary runs on macOS $MIN_MACOS..."
TOO_NEW=$(find "$APP" -type f \( -perm -u+x -o -name '*.dylib' \) | while IFS= read -r f; do
    vtool -show-build "$f" 2>/dev/null | awk -v f="$f" -v min="$MIN_MACOS" '
        /minos/ { split($2, a, "."); split(min, b, ".")
                  if (a[1] + 0 > b[1] + 0 || (a[1] + 0 == b[1] + 0 && a[2] + 0 > b[2] + 0)) print f " needs " $2 }'
done | sort -u)
if [ -n "$TOO_NEW" ]; then
    echo "These need a newer macOS than $MIN_MACOS:" >&2
    echo "$TOO_NEW" >&2
    exit 1
fi

# Sign from the inside out: the plugins, then the Qt frameworks, then the app,
# whose signature seals everything in it.
if [ "$NOTARIZE" -eq 1 ]; then
    # Notarization requires the hardened runtime and Apple's secure timestamp.
    # The hardened runtime loads only libraries signed by the same team, so Qt's
    # are signed again with this certificate. No entitlements are needed: without
    # the one for JIT, QML runs in Qt's interpreter.
    echo "Signing with the Developer ID..."
    sign() { codesign --force --sign "$IDENTITY" --options runtime --timestamp "$@"; }
else
    # No hardened runtime here: an ad-hoc signature has no team, so it would
    # refuse to load the Qt libraries.
    echo "Signing (ad hoc)..."
    sign() { codesign --force --sign - "$@"; }
fi
find "$C/PlugIns" -type f -name '*.dylib' > "$DIST/to-sign"
while IFS= read -r f; do sign "$f"; done < "$DIST/to-sign"
rm "$DIST/to-sign"
for fw in "$C/Frameworks"/*.framework; do sign "$fw"; done
sign "$APP"
codesign --verify --deep --strict "$APP"

# Open every screen from the packaged app, signed as it ships and with its own
# libraries only: a module left out by mistake, or a library the signature keeps
# from loading, shows up as a screen that fails to load. The windows flash up for
# a moment, four at a time.
echo "Opening every screen of the packaged app..."
CHECK=$(mktemp -d)
open_screen() {
    OBDARYN_SETTINGS_DIR="$CHECK/settings-$1" OBDARYN_RECORDINGS_DIR="$CHECK/rec-$1" OBDARYN_REPORTS_DIR="$CHECK/rep-$1" \
    OBDARYN_DEMO=1 OBDARYN_PAGE=$1 OBDARYN_CAPTURE="$CHECK/page-$1.png" OBDARYN_DELAY_MS=2500 \
        "$C/MacOS/Obdaryn" > "$CHECK/page-$1.log" 2>&1 || true
}
for batch in "0 1 2 3" "4 5 6 7" "8 9 10"; do
    for page in $batch; do open_screen "$page" & done
    wait
done
for page in 0 1 2 3 4 5 6 7 8 9 10; do
    if [ ! -s "$CHECK/page-$page.png" ] || grep -qE "is not installed|Cannot load library|Library not loaded|failed to load component|Type .* unavailable" "$CHECK/page-$page.log"; then
        echo "Screen $page didn't open from the packaged app:" >&2
        grep -E "QML|qml|Library|library|module|plugin" "$CHECK/page-$page.log" | head -20 >&2
        exit 1
    fi
done
rm -rf "$CHECK"

if [ "$NOTARIZE" -eq 1 ]; then
    # The app goes first, on its own, so its ticket can be stapled to it before it
    # goes into the disk image: a stapled app opens on a Mac that is offline.
    echo "Notarizing the app (Apple usually answers in a few minutes)..."
    ditto -c -k --norsrc --noextattr --keepParent "$APP" "$DIST/submit.zip"
    notarize_file "$DIST/submit.zip"
    rm "$DIST/submit.zip"
    xcrun stapler staple "$APP"
    spctl --assess --type execute --verbose "$APP"
fi

echo "Making the disk image..."
STAGE="$DIST/stage"
mkdir -p "$STAGE"
mv "$APP" "$STAGE/"
ln -s /Applications "$STAGE/Applications"
hdiutil create -volname "Obdaryn $VERSION" -srcfolder "$STAGE" -ov -format UDZO "$DIST/Obdaryn-$VERSION.dmg" > /dev/null
mv "$STAGE/Obdaryn.app" "$DIST/"
rm -rf "$STAGE"

if [ "$NOTARIZE" -eq 1 ]; then
    echo "Signing and notarizing the disk image..."
    DMG="$DIST/Obdaryn-$VERSION.dmg"
    codesign --force --sign "$IDENTITY" --timestamp "$DMG"
    notarize_file "$DMG"
    xcrun stapler staple "$DMG"
    spctl --assess --type open --context context:primary-signature --verbose "$DMG"
fi

# The About window computes its copyright years from the build year; the
# README's line is plain text, so remind when it falls behind.
LAST=$(grep -o "Copyright © [0-9–-]*" "$DIR/README.md" | grep -o "[0-9]\{4\}$")
if [ -n "$LAST" ] && [ "$LAST" -lt "$(date +%Y)" ]; then
    echo "Note: README.md says Copyright © ...$LAST; make it end in $(date +%Y)."
fi
echo "Done: $DIST/Obdaryn-$VERSION.dmg ($(du -h "$DIST/Obdaryn-$VERSION.dmg" | cut -f1))"

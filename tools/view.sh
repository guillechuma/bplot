#!/bin/bash
# Builds or tests the window of `bplot view`. The main workspace leaves it out, because it needs C code and
# graphics libraries, so this puts the packages together in target/view.
#   tools/view.sh build        writes target/bplot-view, next to target/bplot
#   tools/view.sh test         needs no window
#   tools/view.sh check|lint
#   tools/view.sh lock         after a change to the dependencies or a new version of Blood
#
# As a downloaded package, `ui` can't use a wgpu-native in a home folder: Blood refuses headers from there
# (https://github.com/anomalyco/blood/issues/2922). It can as part of a workspace. So this fetches the version
# that tools/ui pins, which Blood verifies, and copies it into target/view/pkg.
#
# `color` isn't copied, because `lib` and `svg` download it, and Blood refuses a package that is both downloaded
# and in the workspace. The copy of `ui` names the downloaded one instead, which is its only change.
set -euo pipefail
cd "$(dirname "$0")/.."
root="$PWD"
verb="${1:-}"
export BLOOD_CC="$root/tools/view-cc"
prefix="${WGPU_NATIVE:-$HOME/.local/wgpu-native}"

# Where Blood keeps the packages it fetched.
packages="${BLOOD_CACHE_DIR:-${XDG_CACHE_HOME:-$HOME/.cache}/blood}/v1/pkgs"

mkdir -p target/ui target/view/pkg
cp tools/ui/package.blood tools/ui/package.lock target/ui/
if [ "$verb" = lock ]; then
    (cd target/ui && blood pkg lock && blood pkg update && cp package.lock "$root/tools/ui/")
fi

# Copies `ui` and what it needs, when the pinned version changed.
if ! cmp -s tools/ui/package.lock target/view/pkg/copied.lock; then
    (cd target/ui && blood pkg fetch)
    # A file that the new version doesn't have would stay, and could define a name twice.
    rm -rf target/view/pkg
    mkdir target/view/pkg
    # Each package in the lock file has its hash and then its path in Blood's repository, such as pkg/ui/app.
    sed -nE 's/^ *hash: "blake3:([0-9a-f]+)"$/\1/p; s/^ *path: "(pkg\/[a-z_\/]+)"$/\1/p' tools/ui/package.lock | paste - - |
        while read -r hash path; do
            if [ "$path" = pkg/color ]; then continue; fi
            mkdir -p "target/view/$path"
            rsync -a --chmod=u+w "$packages/$hash/" "target/view/$path/"
        done
    sed -i.bak 's/Dep { name: "color" }/Dep { name: "color", source: .Blood }/' target/view/pkg/ui/package.blood
    rm target/view/pkg/ui/package.blood.bak
    cp tools/ui/package.lock target/view/pkg/copied.lock
fi

rsync -a --delete lib cli view target/view/
cp view/workspace.blood view/package.lock target/view/
cd target/view
# Blood doesn't download packages by itself when it builds or tests.
if [ "$verb" != lock ] && ! cmp -s package.lock fetched.lock; then
    blood pkg fetch && cp package.lock fetched.lock
fi
case "$verb" in
    build)
        if [ ! -e "$prefix/include/webgpu/webgpu.h" ]; then
            echo "note: no wgpu-native in $prefix, so the window won't open. docs/viewer.md says how to get it." >&2
        fi
        blood build --release bplot_view.main -o ../bplot-view ;;
    test) blood test -k bplot_view ;;
    check | lint) blood "$verb" view ;;
    lock) blood pkg lock && blood pkg update && cp package.lock "$root/view/package.lock" ;;
    *) echo "use: tools/view.sh build|test|check|lint|lock" >&2; exit 2 ;;
esac

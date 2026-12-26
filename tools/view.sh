#!/bin/bash
# Builds or tests the window of `bplot view`. The main workspace leaves it out, because it needs C code and
# graphics libraries, so this puts the packages together in target/view.
#   tools/view.sh build        writes target/bplot-view, next to target/bplot
#   tools/view.sh test         needs no window
#   tools/view.sh check|lint
#   tools/view.sh lock         after a change to the dependencies or a new version of Blood
#
# `ui` doesn't build on Linux as a downloaded package: Blood compiles the C code of those without inline
# assembly (https://github.com/anomalyco/blood/issues/229) and refuses headers in a home folder
# (https://github.com/anomalyco/blood/issues/2922). It does build as part of a workspace. So this fetches the
# version that tools/ui pins, which Blood verifies, and copies it unchanged into target/view/pkg.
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
    # Each package in the lock file has its hash and then its path in Blood's repository, such as pkg/ui/app.
    sed -nE 's/^ *hash: "blake3:([0-9a-f]+)"$/\1/p; s/^ *path: "(pkg\/[a-z_\/]+)"$/\1/p' tools/ui/package.lock | paste - - |
        while read -r hash path; do
            mkdir -p "target/view/$path"
            rsync -a --chmod=u+w "$packages/$hash/" "target/view/$path/"
        done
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

#!/bin/sh
# Installs bplot, or updates it:
#   curl -fsSL https://github.com/guillechuma/bplot/releases/latest/download/install.sh | sh
#
# BPLOT_INSTALL_DIR  the folder for the program, ~/.local/bin if left out
# BPLOT_VERSION      a version such as 0.1.0, the latest if left out
# BPLOT_FROM         another address or file:// folder with the downloads
set -eu

stop() { echo "bplot: $*" >&2; exit 1; }

# In a function, so that a download that breaks off doesn't run half of this.
main() {
    case "$(uname -s)-$(uname -m)" in
        Linux-x86_64) name=bplot-linux-x86_64 ;;
        Linux-aarch64 | Linux-arm64) name=bplot-linux-arm64 ;;
        Darwin-arm64) name=bplot-macos-arm64 ;;
        *) stop "there is no download for $(uname -s) $(uname -m). The README says how to build it" ;;
    esac
    releases=https://github.com/guillechuma/bplot/releases
    if [ -n "${BPLOT_FROM:-}" ]; then from="$BPLOT_FROM"
    elif [ -n "${BPLOT_VERSION:-}" ]; then from="$releases/download/v${BPLOT_VERSION#v}"
    else from="$releases/latest/download"; fi
    folder="${BPLOT_INSTALL_DIR:-$HOME/.local/bin}"

    work="$(mktemp -d)"
    trap 'rm -rf "$work"' EXIT
    trap 'exit 1' HUP INT TERM
    curl -fsSL --retry 3 -o "$work/$name.tar.gz" "$from/$name.tar.gz" || stop "can't download $from/$name.tar.gz"
    curl -fsSL --retry 3 -o "$work/SHA256SUMS.txt" "$from/SHA256SUMS.txt" || stop "can't download $from/SHA256SUMS.txt"
    expected="$(awk -v f="$name.tar.gz" '$2 == f { print $1 }' "$work/SHA256SUMS.txt")"
    if command -v sha256sum >/dev/null; then actual="$(sha256sum "$work/$name.tar.gz")"; else actual="$(shasum -a 256 "$work/$name.tar.gz")"; fi
    if [ -z "$expected" ] || [ "${actual%% *}" != "$expected" ]; then stop "the download is damaged: its checksum is wrong"; fi
    tar xzf "$work/$name.tar.gz" -C "$work"

    # An old bplot stays if the new one doesn't run here.
    version="$("$work/$name/bplot" --version)" || stop "the program doesn't run on this system. Linux needs glibc 2.34 or newer, as in Ubuntu 22.04, Debian 12 and RHEL 9"
    mkdir -p "$folder"
    cp "$work/$name/bplot" "$folder/.bplot.new"
    chmod 755 "$folder/.bplot.new"
    mv -f "$folder/.bplot.new" "$folder/bplot"
    echo "installed bplot $version in $folder"
    case ":$PATH:" in
        *":$folder:"*) echo "start with: bplot guide quick" ;;
        *) echo "add it to your PATH, in ~/.bashrc or ~/.zshrc: export PATH=\"$folder:\$PATH\"" ;;
    esac
}
main

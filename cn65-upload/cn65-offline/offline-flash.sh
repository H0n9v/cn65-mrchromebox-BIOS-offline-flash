#!/bin/bash
# CN65 (TEEMO / fizz) offline MrChromebox firmware flash helper
# Run inside a Linux Live USB session, from the copied cn65-offline folder.
set -euo pipefail

DIR="$(cd "$(dirname "$0")" && pwd)"

echo "==> Staging offline utilities into /tmp"
for pair in "flashrom:flashrom_ups_int_20260927.tar.gz" "cbfstool:cbfstool.tar.gz" "gbb_utility:gbb_utility.tar.gz"; do
  name="${pair%%:*}"
  pkg="${pair##*:}"
  if [ ! -f "/tmp/$name" ]; then
    tar -xzf "$DIR/$pkg" -C /tmp "$name"
    chmod +x "/tmp/$name"
  fi
  echo "    /tmp/$name ready"
done

ROM="coreboot_edk2-fizz-mrchromebox_20261220.rom"
if [ ! -f "$DIR/$ROM" ]; then
  # Repo stores a single ROM copy in ../firmware/; stage it next to the scripts.
  if [ -f "$DIR/../firmware/$ROM" ]; then
    cp "$DIR/../firmware/$ROM" "$DIR/$ROM"
    echo "    staged $ROM from ../firmware/"
  else
    echo "ERROR: firmware ROM missing in $DIR (and ../firmware/$ROM)" >&2
    exit 1
  fi
fi

# Ubuntu 26.04 Desktop Live ships wget but NOT curl.
# firmware-util.sh line 57 probes mrchromebox.tech via curl unconditionally.
# Install a silent offline stub in /tmp (FAT32 uses showexec, so never put
# executables on the USB partition) to avoid 'curl: command not found'.
if ! command -v curl >/dev/null 2>&1; then
  mkdir -p /tmp/offline-bin
  printf '#!/bin/sh\n# Offline stub: block accidental network calls\nexit 22\n' > /tmp/offline-bin/curl
  chmod +x /tmp/offline-bin/curl
  export PATH="/tmp/offline-bin:$PATH"
  echo "    curl absent -> offline stub installed at /tmp/offline-bin/curl"
fi

echo
echo "==> Starting MrChromebox Firmware Utility (offline)"
echo "    When prompted 'Use local sources? [y/N]' -> answer y"
echo "    Then select: 4) Flash Custom Firmware -> 1) Flash from local filesystem"
echo "    ROM path: $DIR/coreboot_edk2-fizz-mrchromebox_20261220.rom"
echo

# firmware-util.sh enables "Use local sources? [y/N]" only when ./.git exists.
# Git cannot track a nested .git dir, so recreate it on the Live USB.
mkdir -p "$DIR/.git"

cd "$DIR"
exec sudo env PATH="$PATH" bash firmware-util.sh

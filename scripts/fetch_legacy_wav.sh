#!/bin/sh
# download the 2020 recordings removed from git history and verify checksums
set -e
url=https://github.com/buha/flautomata/releases/download/legacy-wav-2020/legacy-wav-2020.zip
root=$(cd "$(dirname "$0")/.." && pwd)
cd "$root/data/legacy"
curl -L -o /tmp/legacy-wav-2020.zip "$url"
unzip -o -q /tmp/legacy-wav-2020.zip
(cd wav && shasum -a 256 -c ../wav.sha256)

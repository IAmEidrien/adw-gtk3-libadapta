#!/usr/bin/env bash
# SPDX-License-Identifier: LGPL-2.1-or-later
set -euo pipefail
MODE=$1
mkdir -p output
tools='python3 python3-gi dbus-x11 libglib2.0-bin dconf-gsettings-backend xvfb xauth x11-utils xdotool imagemagick openbox librsvg2-common'
desktop='gnome-control-center gsettings-desktop-schemas gir1.2-adw-1 gstreamer1.0-plugins-base gstreamer1.0-plugins-good'
if [ "$MODE" = modern ]; then
  docker run --rm -e DEPS="$tools $desktop" -e OWNER="$(id -u):$(id -g)" -v "$PWD:/work" -w /work ubuntu:26.04 bash -ec '
    export DEBIAN_FRONTEND=noninteractive
    trap "chown -R $OWNER /work/output" EXIT
    timeout 120 apt-get -o Acquire::Retries=1 -o Acquire::http::Timeout=20 update -qq
    timeout 220 apt-get -o Acquire::Retries=1 -o Acquire::http::Timeout=20 install -y -qq --no-install-recommends $DEPS
    gnome-control-center --version
    for scale in 1 2; do
      dbus-run-session -- xvfb-run -a -s "-screen 0 2400x1800x24" bash tests/native/session.sh modern "/work/output/modern-$scale" "$scale"
    done
  '
  exit 0
fi
sudo apt-get update -qq
sudo env DEBIAN_FRONTEND=noninteractive apt-get install -y -qq --no-install-recommends $tools $desktop
export XDG_DATA_HOME="$RUNNER_TEMP/theme/share"
mkdir -p "$XDG_DATA_HOME"
if [ "$MODE" != stock ]; then
  sudo env DEBIAN_FRONTEND=noninteractive apt-get install -y -qq --no-install-recommends \
    meson ninja-build sassc libgtk-4-dev gobject-introspection libgirepository1.0-dev libappstream-dev libfribidi-dev gettext
  npm install --prefix "$RUNNER_TEMP/sass" sass@1.98.0
  export PATH="$RUNNER_TEMP/sass/node_modules/.bin:$PATH"
  meson setup "$RUNNER_TEMP/theme-build" --prefix "$RUNNER_TEMP/theme"
  meson install -C "$RUNNER_TEMP/theme-build"
  if [ "$MODE" = mint ]; then
    repo=linuxmint/libadwaita
    revision=$MINT_ADW
  else
    repo=xapp-project/libadapta
    revision=$ADAPTA
  fi
  git init -q "$RUNNER_TEMP/library"
  git -C "$RUNNER_TEMP/library" fetch --depth=1 "https://github.com/$repo.git" "$revision"
  git -C "$RUNNER_TEMP/library" checkout -q FETCH_HEAD
  meson setup "$RUNNER_TEMP/library-build" "$RUNNER_TEMP/library" \
    --prefix "$RUNNER_TEMP/library-install" --libdir lib -Dtests=false -Dvapi=false
  meson install -C "$RUNNER_TEMP/library-build"
  export PATH="$RUNNER_TEMP/library-install/bin:$PATH"
  export LD_LIBRARY_PATH="$RUNNER_TEMP/library-install/lib"
  export GI_TYPELIB_PATH="$RUNNER_TEMP/library-install/lib/girepository-1.0"
  export XDG_DATA_DIRS="$RUNNER_TEMP/library-install/share:/usr/local/share:/usr/share"
fi
if [ "$MODE" = adapta ]; then
  git init -q "$RUNNER_TEMP/examples"
  git -C "$RUNNER_TEMP/examples" fetch --depth=1 https://github.com/xapp-project/libadapta-examples.git "$EXAMPLES"
  git -C "$RUNNER_TEMP/examples" checkout -q FETCH_HEAD
  git init -q "$RUNNER_TEMP/xapp-icons"
  git -C "$RUNNER_TEMP/xapp-icons" fetch --depth=1 https://github.com/xapp-project/xapp-symbolic-icons.git 50f47ee6ec0e754449c7fc8923a014e5eb0868d9
  git -C "$RUNNER_TEMP/xapp-icons" checkout -q FETCH_HEAD
  meson setup "$RUNNER_TEMP/icons-build" "$RUNNER_TEMP/xapp-icons" --prefix "$RUNNER_TEMP/theme"
  meson install -C "$RUNNER_TEMP/icons-build"
fi
for scale in 1 2; do
  dbus-run-session -- xvfb-run -a -s "-screen 0 2400x1800x24" \
    bash tests/native/session.sh "$MODE" "$PWD/output/$MODE-$scale" "$scale" "$RUNNER_TEMP/examples"
done

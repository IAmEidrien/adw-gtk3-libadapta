#!/usr/bin/env bash
# SPDX-License-Identifier: LGPL-2.1-or-later
set -euo pipefail

mode=$1
output=$2
scale=$3
refs=${4:-}
here=$(cd "$(dirname "$0")" && pwd)
mkdir -p "$output"
export XDG_CONFIG_HOME="$output/config" XDG_CACHE_HOME="$output/cache"
mkdir -p "$XDG_CONFIG_HOME" "$XDG_CACHE_HOME"
dbus-update-activation-environment XDG_CONFIG_HOME XDG_CACHE_HOME XDG_DATA_HOME
export XDG_SESSION_TYPE=x11 XDG_CURRENT_DESKTOP=GNOME GDK_BACKEND=x11 GSK_RENDERER=cairo GTK_A11Y=none
export GDK_SCALE="$scale" GDK_DPI_SCALE=1
unset GTK_THEME GTK_DEBUG ADW_DEBUG_THEME_NAME ADAP_DEBUG_THEME_NAME

openbox >"$output/window-manager.log" 2>&1 &
wm=$!
child=
system_bus=
if [[ $mode == modern ]]; then
    export ADW_DEBUG_ACCENT_COLOR=blue
    export DBUS_SYSTEM_BUS_ADDRESS="unix:path=$output/system-bus"
    dbus-daemon --session --nofork --address="$DBUS_SYSTEM_BUS_ADDRESS" >"$output/system-bus.log" 2>&1 &
    system_bus=$!
fi
trap 'kill "$wm" ${child:+"$child"} ${system_bus:+"$system_bus"} 2>/dev/null || true' EXIT
sleep 0.3
gsettings set org.gnome.desktop.interface gtk-theme Adwaita
gsettings set org.gnome.desktop.interface color-scheme default
if gsettings list-keys org.gnome.desktop.interface | grep -qx accent-color; then
    gsettings set org.gnome.desktop.interface accent-color blue
fi

appearance() {
    export PROBE_DARK=0 PROBE_THEME=Adwaita
    if [[ $mode != stock && $mode != modern ]]; then
        PROBE_THEME=adw-gtk3
    fi
    local scheme=default
    if [[ $1 == dark ]]; then
        if [[ $PROBE_THEME == adw-gtk3 ]]; then PROBE_THEME=adw-gtk3-dark; fi
        PROBE_DARK=1
        scheme=prefer-dark
    fi
    gsettings set org.gnome.desktop.interface gtk-theme "$PROBE_THEME"
    export ADW_DEBUG_COLOR_SCHEME="$scheme" ADAP_DEBUG_COLOR_SCHEME="$scheme"
    gsettings set org.gnome.desktop.interface color-scheme "$scheme"
}

capture() {
    local name=$1 title=$2 report=$3
    shift 3
    printf 'Capturing %s at %s×\n' "$name" "$scale"
    "$@" >"$output/$name.log" 2>&1 &
    child=$!
    local id=
    for _ in {1..100}; do
        id=$(xdotool search --onlyvisible --name "$title" 2>/dev/null | tail -1 || :)
        if [[ -n $id && ( -z $report || -s $report ) ]]; then break; fi
        if ! kill -0 "$child" 2>/dev/null; then break; fi
        sleep 0.12
    done
    if [[ -z $id || ( -n $report && ! -s $report ) ]]; then
        cat "$output/$name.log"
        echo "Window or test report missing for $name" >&2
        return 1
    fi
    xdotool windowraise "$id"
    info=$(xwininfo -id "$id")
    x=$(awk '/Absolute upper-left X:/ {print $NF}' <<< "$info")
    y=$(awk '/Absolute upper-left Y:/ {print $NF}' <<< "$info")
    width=$(awk '/^ *Width:/ {print $NF}' <<< "$info")
    height=$(awk '/^ *Height:/ {print $NF}' <<< "$info")
    for _ in {1..12}; do
        sleep 0.35
        import -window root -crop "${width}x${height}+$x+$y" "$output/$name.png"
        if [[ $(identify -format '%k' "$output/$name.png") -gt 20 ]]; then break; fi
    done
    if [[ $(identify -format '%k' "$output/$name.png") -le 20 ]]; then
        printf 'Window remained blank for %s\n%s\n' "$name" "$info" >&2
        cat "$output/$name.log"
        return 1
    fi
    kill "$child" 2>/dev/null || true
    for _ in {1..10}; do
        if ! kill -0 "$child" 2>/dev/null; then break; fi
        sleep 0.1
    done
    kill -KILL "$child" 2>/dev/null || true
    wait "$child" 2>/dev/null || true
    child=
    if grep -E 'Theme parser error|CSS parser error|Failed to (import|load.*(svg|png|\.css))|Unable to load resource' \
            "$output/$name.log"; then
        echo "CSS or asset failure in $name" >&2
        return 1
    fi
}

library=Adw minor=5 case=baseline
if [[ $mode == modern ]]; then minor=9; fi
if [[ $mode == mint ]]; then case=themed; fi
if [[ $mode == adapta ]]; then library=Adap case=themed; fi

for scheme in light dark; do
    appearance "$scheme"
    report="$output/probe-$scheme.json"
    capture "probe-$scheme" '^Adwaita style probe$' "$report" \
        /usr/bin/python3 "$here/probe.py" "$library" "$case" "$minor" "$report"
    cat "$report"
    if [[ $mode != adapta ]]; then
        capture "settings-$scheme" 'Settings' '' gnome-control-center mouse
    fi
    if [[ $mode == mint ]]; then
        capture "demo-$scheme" 'Adwaita' '' adwaita-1-demo
    elif [[ $mode == adapta ]]; then
        capture "example-$scheme" 'Python libAdapta example' '' /usr/bin/python3 "$refs/apps/python_app.py"
    fi
done
if [[ $case == themed ]]; then
    for scheme in light dark; do
        appearance "$scheme"
        report="$output/probe-contrast-$scheme.json"
        ADW_DEBUG_HIGH_CONTRAST=1 ADAP_DEBUG_HIGH_CONTRAST=1 capture "probe-contrast-$scheme" '^Adwaita style probe$' "$report" \
            /usr/bin/python3 "$here/probe.py" "$library" contrast "$minor" "$report"
        cat "$report"
    done
fi

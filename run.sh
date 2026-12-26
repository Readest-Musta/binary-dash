#!/usr/bin/env bash
set -euo pipefail

GAME_DIR="/home/theechostar/Projects/binary-game"
GAME_BIN="./game"

if [[ -z "${XDG_RUNTIME_DIR:-}" ]]; then
    echo "Error: XDG_RUNTIME_DIR is not set. Binary Thief requires a Wayland session." >&2
    exit 1
fi

if [[ -z "${WAYLAND_DISPLAY:-}" ]]; then
    echo "Error: WAYLAND_DISPLAY is not set. Binary Thief requires a running Wayland compositor." >&2
    exit 1
fi

if [[ "${WAYLAND_DISPLAY}" == /* ]]; then
    WAYLAND_SOCKET="${WAYLAND_DISPLAY}"
else
    WAYLAND_SOCKET="${XDG_RUNTIME_DIR}/${WAYLAND_DISPLAY}"
fi

if [[ ! -S "${WAYLAND_SOCKET}" ]]; then
    echo "Error: Wayland socket not found at '${WAYLAND_SOCKET}'. Binary Thief requires an active Wayland compositor." >&2
    exit 1
fi

cd "${GAME_DIR}"

if [[ ! -x "${GAME_BIN}" ]]; then
    echo "Error: Game binary not found or not executable at '${GAME_DIR}/game'." >&2
    exit 1
fi

exec "${GAME_BIN}" "$@"

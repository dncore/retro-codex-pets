#!/usr/bin/env bash
# Install Codex pets from dncore/retro-codex-pets into $CODEX_HOME/pets.
#
#   curl -fsSL https://raw.githubusercontent.com/dncore/retro-codex-pets/main/install.sh | bash
#   bash install.sh nw-ninja x4-fourth-armor      # only these two
#   bash install.sh --list
#   bash install.sh --v1                          # standalone V1 fallback builds
#
# Run it from a checkout and it copies from that checkout; run it from a pipe
# and it downloads from GitHub. CODEX_HOME picks the Codex data directory
# (default ~/.codex; on native Windows use install.ps1). PET_REF picks the
# branch or tag to download from.

set -euo pipefail

REPO="dncore/retro-codex-pets"
RAW="https://raw.githubusercontent.com/$REPO/${PET_REF:-main}"
CODEX_DIR="${CODEX_HOME:-$HOME/.codex}"
PETS_DIR="$CODEX_DIR/pets"
KNOWN=(nw-kunoichi nw-ninja x4-fourth-armor x4-ultimate-armor mega-man-x)

usage() {
  cat <<EOF
Install Codex pets into $PETS_DIR

Usage: install.sh [pet ...]        install every pet, or only the ones named
       install.sh --list           print the available pet ids
       install.sh --v1             install the standalone V1 fallback builds (<id>-v1)
       install.sh --help           print this message

Available pets: ${KNOWN[*]}
EOF
}

# A checkout next to this script wins over the network, but only when the
# script arrived as a file. Piped in through curl, BASH_SOURCE is unset and the
# working directory belongs to the caller, which is not a source for anything.
SELF="${BASH_SOURCE[0]:-}"
SELF_DIR=""
if [ -n "$SELF" ] && [ -f "$SELF" ]; then
  SELF_DIR="$(cd "$(dirname "$SELF")" && pwd)"
fi
VARIANT="v2"
wanted=()
# ${@+"$@"} rather than "$@": macOS ships bash 3.2, where an empty "$@" is an
# unbound variable under set -u.
for arg in ${@+"$@"}; do
  case "$arg" in
    -h|--help) usage; exit 0 ;;
    -l|--list) printf '%s\n' "${KNOWN[@]}"; exit 0 ;;
    --v1) VARIANT="v1" ;;
    -*)
      echo "install.sh: unknown option $arg" >&2
      usage >&2
      exit 2
      ;;
    *) wanted+=("$arg") ;;
  esac
done
[ ${#wanted[@]} -gt 0 ] || wanted=("${KNOWN[@]}")

for id in "${wanted[@]}"; do
  case " ${KNOWN[*]} " in
    *" $id "*) ;;
    *)
      echo "install.sh: unknown pet '$id'" >&2
      usage >&2
      exit 2
      ;;
  esac
done

LOCAL_PETS=""
if [ "$VARIANT" = "v1" ]; then
  if [ -n "$SELF_DIR" ] && [ -d "$SELF_DIR/pets-v1" ]; then
    LOCAL_PETS="$SELF_DIR/pets-v1"
    SOURCE="local $LOCAL_PETS"
  else
    SOURCE="remote $RAW/pets-v1"
  fi
else
  if [ -n "$SELF_DIR" ] && [ -d "$SELF_DIR/pets" ]; then
    LOCAL_PETS="$SELF_DIR/pets"
    SOURCE="local $LOCAL_PETS"
  else
    SOURCE="remote $RAW"
  fi
fi

echo "Installing ${#wanted[@]} pet(s) into $PETS_DIR  (from $SOURCE)"
mkdir -p "$PETS_DIR"

staging=""
cleanup() {
  if [ -n "$staging" ]; then rm -rf "$staging"; fi
}
trap cleanup EXIT

for id in "${wanted[@]}"; do
  if [ "$VARIANT" = "v1" ]; then
    # The standalone V1 fallback lives beside the V2 package instead of
    # replacing it, so a build that reads V2 and one that only reads V1 can
    # both find a working pet.
    dest="$PETS_DIR/$id-v1"
  else
    dest="$PETS_DIR/$id"
  fi
  # Staged outside the pets directory: an abandoned half-package in there
  # would be picked up as a pet.
  staging="$(mktemp -d "${TMPDIR:-/tmp}/retro-codex-pets.XXXXXX")"

  if [ -n "$LOCAL_PETS" ]; then
    cp "$LOCAL_PETS/$id/pet.json" "$LOCAL_PETS/$id/spritesheet.webp" "$staging/"
    # The V2 package carries the optional V1 export for ChatGPT web's Upload
    # pet picker (1536x1872); the standalone V1 package has no extra file.
    if [ "$VARIANT" = "v2" ] && [ -f "$LOCAL_PETS/$id/spritesheet-v1.webp" ]; then
      cp "$LOCAL_PETS/$id/spritesheet-v1.webp" "$staging/"
    fi
  elif [ "$VARIANT" = "v1" ]; then
    curl -fsSL "$RAW/pets-v1/$id/pet.json" -o "$staging/pet.json"
    curl -fsSL "$RAW/pets-v1/$id/spritesheet.webp" -o "$staging/spritesheet.webp"
  else
    curl -fsSL "$RAW/pets/$id/pet.json" -o "$staging/pet.json"
    curl -fsSL "$RAW/pets/$id/spritesheet.webp" -o "$staging/spritesheet.webp"
    # Optional so a PET_REF pointing at an older tag still installs.
    curl -fsSL "$RAW/pets/$id/spritesheet-v1.webp" -o "$staging/spritesheet-v1.webp" ||
      rm -f "$staging/spritesheet-v1.webp"
  fi

  # Swap only once the files are in place, so a failed download cannot
  # replace a working pet with half of one.
  [ -d "$dest" ] && was="replaced" || was="installed"
  rm -rf "$dest"
  mv "$staging" "$dest"
  staging=""
  if [ "$VARIANT" = "v1" ]; then
    echo "  $was $id-v1"
  else
    echo "  $was $id"
  fi
done

echo
if [ "$VARIANT" = "v1" ]; then
  echo "Installed standalone V1 fallback builds as <id>-v1 (nine standard animations, no look directions)."
  echo "Pick one under Settings -> Pets; the V1 builds are the '<name> (V1)' entries."
else
  echo "Open Codex and pick one under Settings -> Pets, or type /pet."
fi

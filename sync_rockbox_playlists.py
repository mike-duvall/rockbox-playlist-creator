#!/usr/bin/env python3
"""Sync Rockbox playlists from MUSIC folders.

Behavior:
- For each direct subfolder in MUSIC containing .mp3 files, create/overwrite
  Playlists/<folder_name>.m3u8
- Each playlist contains exactly the .mp3 files from that folder
- Delete .m3u/.m3u8 files in Playlists that do not map to a folder-with-mp3-files
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List

PLAYLIST_SUFFIXES = {".m3u", ".m3u8"}


@dataclass
class SyncResult:
    created_or_updated: int = 0
    deleted: int = 0
    skipped_no_mp3: int = 0


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Sync Rockbox playlists from MUSIC folder contents."
    )
    parser.add_argument(
        "--music-root",
        default=r"F:\MUSIC",
        help="Path to MUSIC directory (default: F:\\MUSIC)",
    )
    parser.add_argument(
        "--playlists-root",
        default=r"F:\Playlists",
        help="Path to Playlists directory (default: F:\\Playlists)",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Show planned changes without writing/deleting files.",
    )
    return parser.parse_args()


def collect_music_folders(music_root: Path) -> Dict[str, List[Path]]:
    folders_to_tracks: Dict[str, List[Path]] = {}

    for entry in sorted(music_root.iterdir(), key=lambda p: p.name.lower()):
        if not entry.is_dir():
            continue

        mp3_files = sorted(
            [
                f
                for f in entry.iterdir()
                if f.is_file() and f.suffix.lower() == ".mp3"
            ],
            key=lambda p: p.name.lower(),
        )

        if mp3_files:
            folders_to_tracks[entry.name] = mp3_files

    return folders_to_tracks


def to_rockbox_path(music_root: Path, folder_name: str, track_file: Path) -> str:
    # Rockbox playlist entries are best written as absolute-on-device POSIX paths.
    return f"/{music_root.name}/{folder_name}/{track_file.name}".replace("\\", "/")


def write_playlist(
    playlist_path: Path,
    music_root: Path,
    folder_name: str,
    tracks: List[Path],
    dry_run: bool,
) -> None:
    content = "\n".join(
        to_rockbox_path(music_root, folder_name, track) for track in tracks
    ) + "\n"

    if dry_run:
        print(f"[DRY RUN] WRITE {playlist_path}")
        return

    playlist_path.write_text(content, encoding="utf-8", newline="\n")
    print(f"WRITE {playlist_path}")


def sync_playlists(music_root: Path, playlists_root: Path, dry_run: bool) -> SyncResult:
    result = SyncResult()

    if not music_root.exists() or not music_root.is_dir():
        raise FileNotFoundError(f"MUSIC path does not exist or is not a directory: {music_root}")

    if not playlists_root.exists():
        if dry_run:
            print(f"[DRY RUN] MKDIR {playlists_root}")
        else:
            playlists_root.mkdir(parents=True, exist_ok=True)
            print(f"MKDIR {playlists_root}")

    folders_to_tracks = collect_music_folders(music_root)
    desired_playlist_names = set(folders_to_tracks.keys())

    for folder_name, tracks in folders_to_tracks.items():
        playlist_path = playlists_root / f"{folder_name}.m3u8"
        write_playlist(
            playlist_path=playlist_path,
            music_root=music_root,
            folder_name=folder_name,
            tracks=tracks,
            dry_run=dry_run,
        )
        result.created_or_updated += 1

    for playlist_file in playlists_root.iterdir():
        if not playlist_file.is_file():
            continue

        if playlist_file.suffix.lower() not in PLAYLIST_SUFFIXES:
            continue

        if playlist_file.stem in desired_playlist_names:
            continue

        if dry_run:
            print(f"[DRY RUN] DELETE {playlist_file}")
        else:
            playlist_file.unlink()
            print(f"DELETE {playlist_file}")

        result.deleted += 1

    return result


def main() -> int:
    args = parse_args()

    music_root = Path(args.music_root)
    playlists_root = Path(args.playlists_root)

    try:
        result = sync_playlists(
            music_root=music_root,
            playlists_root=playlists_root,
            dry_run=args.dry_run,
        )
    except Exception as exc:  # pragma: no cover
        print(f"ERROR: {exc}")
        return 1

    print(
        "Done. "
        f"created/updated={result.created_or_updated}, "
        f"deleted={result.deleted}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

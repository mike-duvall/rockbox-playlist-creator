# rockbox-playlist-creator

Sync Rockbox playlists from folder contents.

This utility scans folders inside `MUSIC` and keeps matching playlists in `Playlists` up to date.

Rules:
- If a folder exists in `MUSIC` and has `.mp3` files, create or overwrite a playlist with the same folder name.
- The playlist contains exactly those `.mp3` files from that folder.
- If a playlist file exists in `Playlists` but there is no matching folder-with-mp3-files in `MUSIC`, delete that playlist.

## Usage

Run with defaults (`F:\MUSIC` and `F:\Playlists`):

```powershell
python sync_rockbox_playlists.py
```

Run with custom paths:

```powershell
python sync_rockbox_playlists.py --music-root "F:\MUSIC" --playlists-root "F:\Playlists"
```

Dry run (show what would change without writing/deleting files):

```powershell
python sync_rockbox_playlists.py --dry-run
```
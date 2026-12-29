# Minecraft world backup

Create one ZIP from one or more stopped Minecraft Java world directories. The tool checks each top-level level.dat and reads every archive member back through ZIP CRC verification. Python 3.12+ recommended. No dependencies.

## Back up a server

Stop the server cleanly and wait for the Java process to exit. The flag below records your confirmation. It cannot detect a live server. Use trusted local folders and keep the destination outside the world directories.

```sh
python3 worldzip.py create --stopped survival-001.zip world
python3 worldzip.py verify survival-001.zip
```

If your server stores dimensions as separate world folders with their own level.dat, pass all of them together.

```sh
python3 worldzip.py create --stopped survival-002.zip world world_nether world_the_end
```

Existing archives are never overwritten. The tool skips each world's session.lock. It rejects symlinks, duplicate world names and nested destinations. Use Python 3.12+ for Windows junction detection. Empty directories and filesystem ownership are omitted.

## Restore drill

1. Copy the ZIP off-host and verify the copy. Use only archives you trust. CRC detects accidental corruption and provides no authenticity guarantee.
2. Extract into a new empty staging directory with `python3 -m zipfile -e survival-001.zip staging`.
3. Use a separate private server with the same game version, loader and plugins. Match level-name and the original folder layout.
4. Check known player inventory, builds and portals across dimensions before reopening access.

This covers world data only. Back up plugins, external databases, mods and configuration separately. A valid ZIP can still contain damaged game data.

[Paper migration notes](https://docs.papermc.io/paper/migration/) · [CrateHost Minecraft hosting](https://cratehost.in/minecraft)

## Tests

Run `python -m unittest -v` from the repository root.

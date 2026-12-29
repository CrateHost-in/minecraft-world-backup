# Minecraft world backup

Archive one or more Minecraft Java worlds in a single ZIP. The tool checks for a nonempty `level.dat` in each world and reads the archive back to verify file checksums.

Use Python 3.12+ for Windows junction detection. The script uses only the standard library.

## Create a backup

Stop the server cleanly and wait for Java to exit. The `--stopped` flag records your confirmation. The script cannot detect a running server.

From the directory containing your world folders, run the script using its actual path.

```sh
python3 /path/to/worldzip.py create --stopped survival-001.zip world
python3 /path/to/worldzip.py verify survival-001.zip
```

If the Nether and End have their own top-level folders and `level.dat` files, include them in the same archive.

```sh
python3 /path/to/worldzip.py create --stopped survival-002.zip world world_nether world_the_end
```

Use a new filename outside the source folders. The tool refuses existing destinations, duplicate world names and symbolic links. It skips each world's top-level `session.lock` and omits empty directories and filesystem ownership.

## Rehearse a restore

Copy the archive off the server. On a separate machine, verify the copy and extract it into a new directory. Only extract archives you trust.

```sh
python3 /path/to/worldzip.py verify survival-001.zip &&
mkdir restore-test &&
python3 -m zipfile -e survival-001.zip restore-test
```

1. Match the original server version, loader, plugins and `level-name`.
2. Start a private test instance with the restored worlds. Isolate any plugin databases from production.
3. Check a known build, a player's inventory and a portal round trip. Restart once to verify that changes persist.

ZIP checksums detect accidental corruption. A world can pass verification and still contain damaged game data. Back up configuration, plugins, mods and databases separately.

## Development

Run `python3 -m unittest -v` from the repository root. Tests cover a multi-world restore, checksum failure, invalid paths and overwrite protection.

[World recovery guide](https://github.com/CrateHost-in/hosting-guides/blob/main/minecraft.md) · [Paper migration notes](https://docs.papermc.io/paper/migration/) · [CrateHost Minecraft hosting](https://cratehost.in/minecraft)

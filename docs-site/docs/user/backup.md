---
icon: lucide/archive
---

# Backup and updating

Everything you put into the app is in one data folder: the `data` folder, or the `/data` volume in Docker. A copy of that folder is a complete backup.

!!! warning "Versions are not a backup"
    [Versions](shelves.md#versions) keep where your albums stood, nothing else, and they are in the same folder. When that folder is lost, so are they.

## 🧳 What to keep

Keep the whole folder if you can. When space is short, this is what you lose by leaving something out:

| What | When it is lost |
| --- | --- |
| The `.json` files, other than the Discogs cache below | Your collection and layout. **Cannot be made again** |
| `artist_pictures/`, `album_covers/` | The pictures and covers you added. **Cannot be made again** |
| `placements/` | The versions of your layout. **Cannot be made again** |
| `config.yaml` | Your settings, Discogs token and password: you enter them again |
| `discogs_releases.json`, `discogs_masters.json`, `discogs_artists.json`, `discogs_musicians.json` | Fetched again from Discogs, which can take hours |
| `covers/` | Fetched and worked out again by a round with Discogs |
| `session_key` | Made again; every device logs in again |

A backup holds your Discogs token and the hash of your password. Keep it where only you can read it. The commands below put it in your home folder, outside the repository, so it is never committed by accident.

## 📥 Make a backup

Stop the app first: one change can touch several files, and a copy made halfway would hold some from before and some from after.

=== "With uv"

    Stop the app with Ctrl+C, then:

    ```sh
    new=$(mktemp ~/sleeve-shelf-unfinished.XXXXXX) &&
      tar czf "$new" -C data . &&
      mv -f "$new" ~/sleeve-shelf-backup.tar.gz &&
      echo "Backup made"
    ```

=== "With Docker"

    ```sh
    docker stop sleeve-shelf
    new=$(mktemp ~/sleeve-shelf-unfinished.XXXXXX) &&
      docker run --rm --volumes-from sleeve-shelf ghcr.io/mark-me/sleeve-shelf:latest \
      tar czf - --exclude=./.before --exclude=./.restore -C /data . > "$new" &&
      mv -f "$new" ~/sleeve-shelf-backup.tar.gz &&
      echo "Backup made"
    docker start sleeve-shelf
    ```

    `--volumes-from` finds the data whatever the volume is called, so this works for Compose too.

The backup takes the place of the one before only when it is complete, and only you can read it. Without **Backup made** the one before is still there; remove what was not finished, the file whose name starts with `~/sleeve-shelf-unfinished`.

Check that the backup can be read, and keep a copy on another device:

```sh
tar tzf ~/sleeve-shelf-backup.tar.gz > /dev/null && echo "The backup can be read"
```

Make one before every update, and whenever you did much by hand. These commands are for Linux and macOS; on Windows, copy the data folder while the app is stopped.

## 📤 Put a backup back

This **replaces everything** in the data folder. Make a backup of what is there now first, under another name, unless it is of no use any more.

=== "With uv"

    Stop the app. The backup is unpacked beside your data first, and only then takes its place; your data is set aside in `~/sleeve-shelf-before`.

    ```sh
    test ! -e ~/sleeve-shelf-before &&
      mkdir ~/sleeve-shelf-restored &&
      tar xzf ~/sleeve-shelf-backup.tar.gz -C ~/sleeve-shelf-restored &&
      mv data ~/sleeve-shelf-before &&
      mv ~/sleeve-shelf-restored data &&
      echo "Backup put back"
    ```

    Without **Backup put back**: is there no `~/sleeve-shelf-before`, your data is as it was. If there is, move it back to `data`. Remove `~/sleeve-shelf-restored`, or a `~/sleeve-shelf-before` of an earlier time that you no longer need, before trying again.

=== "With Docker"

    The backup is unpacked in the volume beside your data first, and only then takes its place; your data is set aside in `/data/.before`. There has to be room for both.

    ```sh
    docker stop sleeve-shelf
    docker run --rm -i --volumes-from sleeve-shelf ghcr.io/mark-me/sleeve-shelf:latest sh -c '
      set -e
      cd /data
      test ! -e .before
      rm -rf .restore
      mkdir .restore
      tar xzf - -C .restore
      mkdir .before
      find . -mindepth 1 -maxdepth 1 ! -name .before ! -name .restore -exec mv {} .before/ \;
      find .restore -mindepth 1 -maxdepth 1 -exec mv {} . \;
      rmdir .restore
    ' < ~/sleeve-shelf-backup.tar.gz &&
      docker start sleeve-shelf &&
      echo "Backup put back"
    ```

    Without **Backup put back** the app stays stopped. Look whether your data was set aside:

    ```sh
    docker run --rm --volumes-from sleeve-shelf ghcr.io/mark-me/sleeve-shelf:latest ls -A /data
    ```

    Without `.before` in that list your data is as it was: `docker start sleeve-shelf`. With `.before` and `.restore` it stopped while changing places: don't start the app, as your data is in `.before` and what was unpacked in `.restore`. With `.before` from an earlier time, remove that first, as below.

    Once you have seen that all is well, remove the data that was set aside:

    ```sh
    docker run --rm --volumes-from sleeve-shelf ghcr.io/mark-me/sleeve-shelf:latest rm -rf /data/.before
    ```

Start the app and look at a shelf you know. To move to another machine, put the backup back there.

## ⏫ Update the app

Make a backup first. The version you run is shown under **Settings**; what changed is on the [releases page](https://github.com/mark-me/sleeve-shelf/releases).

The image `latest` is the newest release. A tag such as `0.12` follows the fixes of that version only, and `0.12.0` is that release and no other. `latest` and `0.12` are built again every Monday with the newest security fixes; `0.12.0` stays as it was released.

=== "With uv"

    ```sh
    git pull
    uv run python -m sleeve_shelf
    ```

=== "With Docker"

    Your data is in the volume, so the container can be replaced:

    ```sh
    docker pull ghcr.io/mark-me/sleeve-shelf:latest
    docker stop sleeve-shelf
    docker rm sleeve-shelf
    ```

    Then run it again with the same command you started it with, such as the one under [With Docker](getting-started.md#with-docker).

=== "With Compose"

    Set the version you want behind `image:` in your Compose file, then, in its folder:

    ```sh
    docker compose pull
    docker compose up -d
    ```

## 🧯 Go back to an older version

Put back the backup you made **with that version**, or an older one, and run that version. Don't let an older version work on data a newer one saved: it doesn't know what was added since, and drops it when it saves.

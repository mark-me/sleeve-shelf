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
    (umask 077; tar czf ~/sleeve-shelf-backup.tar.gz -C data .)
    ```

=== "With Docker"

    ```sh
    docker stop sleeve-shelf
    (umask 077; docker run --rm --volumes-from sleeve-shelf \
      ghcr.io/mark-me/sleeve-shelf:latest tar czf - -C /data . > ~/sleeve-shelf-backup.tar.gz)
    docker start sleeve-shelf
    ```

    `--volumes-from` finds the data whatever the volume is called, so this works for Compose too.

Check that the backup can be read, and keep a copy on another device:

```sh
tar tzf ~/sleeve-shelf-backup.tar.gz > /dev/null && echo "The backup can be read"
```

Make one before every update, and whenever you did much by hand. These commands are for Linux and macOS; on Windows, copy the data folder while the app is stopped.

## 📤 Put a backup back

This **replaces everything** in the data folder. Make a backup of what is there now first, under another name, unless it is of no use any more.

=== "With uv"

    Stop the app, and set the folder aside rather than removing it:

    ```sh
    mv data ~/sleeve-shelf-before
    mkdir data
    tar xzf ~/sleeve-shelf-backup.tar.gz -C data
    ```

=== "With Docker"

    The data is only emptied when the backup can be read:

    ```sh
    docker stop sleeve-shelf
    tar tzf ~/sleeve-shelf-backup.tar.gz > /dev/null &&
      docker run --rm -i --volumes-from sleeve-shelf ghcr.io/mark-me/sleeve-shelf:latest \
      sh -c 'find /data -mindepth 1 -delete && tar xzf - -C /data' < ~/sleeve-shelf-backup.tar.gz
    docker start sleeve-shelf
    ```

Start the app and look at a shelf you know. To move to another machine, put the backup back there.

## ⏫ Update the app

Make a backup first. The version you run is shown under **Settings**; what changed is on the [releases page](https://github.com/mark-me/sleeve-shelf/releases).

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

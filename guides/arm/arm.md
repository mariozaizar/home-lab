---
title: Automatic Ripping Machine (ARM)
category: Media & Books
summary: Automatically rip and transcode DVDs, Blu-rays, and audio CDs with Intel QuickSync (QSV) hardware acceleration and Apprise notifications.
tags: docker, dvd, bluray, qsv, handbrake
---

# Automatic Ripping Machine (ARM)

[Automatic Ripping Machine (ARM)](https://github.com/automatic-ripping-machine/automatic-ripping-machine) detects optical discs, rips them with MakeMKV, transcodes with HandBrake, fetches OMDb/TMDb or MusicBrainz metadata, and sends notifications via Apprise.

## Host Prerequisites & Intel QuickSync (QSV)

Add the host user to the `video` and `render` groups for hardware transcoding:

```sh
sudo usermod -a -G video <user>
sudo usermod -a -G render <user>
```

Verify that `HandBrakeCLI` detects `qsv_h264` and `qsv_h265`:

```sh
docker exec -it arm-rippers HandBrakeCLI --help | grep -A12 "Select video encoder"
```

If QSV encoders are missing, uncomment the startup `command:` in `arm.yaml` or install the Intel VA-API packages inside the container (`intel-media-va-driver-non-free`, `vainfo`, `libmfx1`, `libmfx-tools`).

## Notes

- Copy `config.example.yaml` to `config.yaml` and add your `OMDB_API_KEY` ([omdbapi.com](https://www.omdbapi.com/)) and `TMDB_API_KEY` ([themoviedb.org](https://www.themoviedb.org/documentation/api)).
- Copy `apprise.example.yaml` to `apprise.yaml` to enable `ntfy`, Discord, or Telegram alerts.
- Adjust `ARM_UID`, `ARM_GID`, and volume paths directly in `arm.yaml` for hosts like OpenMediaVault or ZimaBlade.

## References

- [ARM Intel QSV Wiki](https://github.com/automatic-ripping-machine/automatic-ripping-machine/wiki/intel-qsv)
- [ARM Setup Walkthrough (YouTube)](https://www.youtube.com/watch?v=wPWx6GISIhY)

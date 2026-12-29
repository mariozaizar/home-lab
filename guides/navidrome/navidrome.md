---
title: Navidrome
category: Media & Books
summary: Lightweight self-hosted music streaming server compatible with Subsonic and OpenSubsonic clients.
tags: docker, music, streaming, subsonic
---

# Navidrome

[Navidrome](https://www.navidrome.org/) indexes your local music library and streams it to web browsers and Subsonic/OpenSubsonic mobile apps.

## Notes

- Your music folder is mounted read-only (`:ro`) at `/music` so Navidrome never modifies your audio files.

## References

- [Navidrome Documentation](https://www.navidrome.org/docs/)

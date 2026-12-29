---
title: Ollama & Open WebUI
category: Local AI
summary: Run local large language models with Ollama and a browser chat interface via Docker Compose or a Linux systemd service.
tags: docker, linux, llm, ollama, systemd
---

# Ollama & Open WebUI

Run local Large Language Models (LLMs) with [Ollama](https://ollama.com/) and a browser chat UI via [Open WebUI](https://docs.openwebui.com/).

## Notes

- **Pulling models in Docker**: Run `docker exec -it ollama ollama pull deepseek-r1:8b` after starting the stack.
- **Single-container option**: Use `ollama-open-webui.bundled.yaml` if you prefer the all-in-one `ghcr.io/open-webui/open-webui:ollama` image.
- **NVIDIA GPU**: Uncomment the `deploy.resources.reservations.devices` block in `ollama-open-webui.yaml` on hosts with the NVIDIA Container Toolkit.

## Native Linux systemd Alternative

### CLI Commands

```sh
ollama serve
ollama list
ollama pull deepseek-r1:8b
ollama pull deepseek-r1:14b
ollama pull gpt-oss:20b
ollama run gpt-oss:20b   # Type /bye to exit
```

### systemd Unit (`/etc/systemd/system/ollama.service`)

```ini
[Unit]
Description=Ollama Service
After=network.target

[Service]
ExecStart=/usr/local/bin/ollama serve
Restart=always
User=ollama
Environment=PATH=/usr/local/bin:/usr/bin:/bin
WorkingDirectory=/var/lib/ollama
Environment="OLLAMA_HOST=0.0.0.0"

[Install]
WantedBy=multi-user.target
```

```sh
sudo systemctl daemon-reload
sudo systemctl enable --now ollama
systemctl status ollama
sudo journalctl -u ollama.service -xe
```

## References

- [Ollama Downloads](https://ollama.com/download)
- [Ollama Model Library](https://ollama.com/search)
- [Ollama Linux Documentation](https://github.com/ollama/ollama/blob/main/docs/linux.md)
- [Ollama Android Client](https://github.com/JHubi1/ollama-app)

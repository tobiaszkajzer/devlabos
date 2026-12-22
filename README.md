# DevLabOS v1.1

[![Debian 12](https://img.shields.io/badge/base-Debian%2012%20Bookworm-A81D33?logo=debian&logoColor=white)](https://www.debian.org/releases/bookworm/)
[![Architecture](https://img.shields.io/badge/architecture-amd64-4ade80)](#vanguard-specifications)
[![License: MIT](https://img.shields.io/badge/license-MIT-10b981.svg)](LICENSE)
[![Website](https://img.shields.io/badge/website-devlabos.devlabstudy.ovh-111827)](https://devlabos.devlabstudy.ovh)

**DevLabOS** is an independent Linux distribution project by DevLabStudy. Version **1.0 Vanguard** is based on Debian 12 Bookworm and is designed around a lightweight XFCE desktop, a straightforward Calamares installer, and a clean starting point for everyday use, homelab work, and development.

> **Release status:** v1.1 is a source release of the website, updater, and system overlay. The available ISO remains **1.0 Vanguard**, published with its checksum in [the v1.0.0 release](https://github.com/tobiaszkajzer/devlabos/releases/tag/v1.0.0). No v1.1 ISO or OTA patch is published; the OTA manifest continues to advertise 1.0. This repository does not contain the `live-build` configuration and hooks.

## Table of contents

- [Project overview](#project-overview)
- [Vanguard specifications](#vanguard-specifications)
- [Repository contents](#repository-contents)
- [Run the website locally](#run-the-website-locally)
- [Deploy with Cloudflare Pages](#deploy-with-cloudflare-pages)
- [Download and verify an ISO](#download-and-verify-an-iso)
- [Create a bootable USB](#create-a-bootable-usb)
- [Test with QEMU/KVM](#test-with-qemukvm)
- [Contributing and support](#contributing-and-support)
- [License](#license)

## Project overview

DevLabOS is intended to provide a familiar Debian foundation with a focused desktop and minimal preinstalled extras:

- **Lightweight XFCE Dark desktop**, using the `Adwaita-dark` theme and Vanguard visual identity.
- **Debian 12 Bookworm base** for access to Debian's package ecosystem.
- **Calamares graphical installer** and a Live session for trying the system before installation.
- **Homelab and development focus**, including diagnostic tools and the `devlabos-welcome` terminal greeting.
- **No telemetry by design** and no Snap or Flatpak store forced to run in the background; package management is through APT.
- **An independent DevLabStudy project** whose website and project updates are maintained here.

The website is [devlabos.devlabstudy.ovh](https://devlabos.devlabstudy.ovh). The current gallery images are concept previews, not screenshots captured from a released ISO.

## Vanguard specifications

| Component | Version 1.0 Vanguard |
| --- | --- |
| Base system | Debian GNU/Linux 12 Bookworm |
| Architecture | `amd64` / `x86_64` |
| Kernel | Linux 6.1 LTS |
| Desktop | XFCE 4.18, `Adwaita-dark` theme |
| Installer | Calamares |
| APT repository components | `main`, `contrib`, `non-free`, `non-free-firmware` |
| Package management | APT |

These are the published specifications for Vanguard 1.0. Check the release notes for details about the current ISO.

## Repository contents

```text
.
├── assets/
│   ├── screen-boot.png       # Concept preview for the boot screen
│   ├── screen-desktop.png    # Concept preview for the XFCE desktop
│   └── screen-installer.png  # Concept preview for Calamares
├── CNAME                     # Custom-domain configuration
├── index.html                # System showcase, release status, hardware check, and roadmap
├── LICENSE                   # MIT license for this repository's original work
├── polityka-prywatnosci      # Privacy policy page
├── updates/manifest.json     # OTA release metadata
├── config/includes.chroot/   # Updater, launcher, release identity, and autostart notifier
└── README.md
```

The website includes an architecture overview, live release-manifest status, a local hardware-readiness check, and filters for released versus planned roadmap work. The repository also contains the OTA updater source and manifest. It does **not** contain the configuration and hooks needed to build an ISO with `live-build`.

## Run the website locally

No package installation or build step is required. With Python 3 installed, run:

```bash
python3 -m http.server 8000
```

Then open [http://localhost:8000](http://localhost:8000). Stop the server with `Ctrl+C`.

## Deploy with Cloudflare Pages

The site is static HTML, CSS, JavaScript, and image assets; it does not need a framework or build command.

1. In Cloudflare, create a **Pages** project and connect this GitHub repository.
2. Select `main` as the production branch.
3. Leave the build command empty and set the build output directory to `.` (the repository root).
4. Deploy the project, then add `devlabos.devlabstudy.ovh` under the Pages project's **Custom domains**.
5. Follow the DNS instructions Cloudflare provides for that domain and wait for DNS/TLS provisioning to finish.

The repository's `CNAME` file was originally used for GitHub Pages; Cloudflare Pages custom-domain and DNS settings are managed in Cloudflare.

## Download and verify an ISO

Download `devlabos-1.0-vanguard-amd64.iso` and its matching `.sha256` file from [GitHub Releases v1.0.0](https://github.com/tobiaszkajzer/devlabos/releases/tag/v1.0.0). Keep both files in the same directory and verify the checksum before writing the image:

```bash
sha256sum -c devlabos-1.0-vanguard-amd64.iso.sha256
```

Do not install an image if verification fails.

## Create a bootable USB

Use a USB drive of at least 4 GB. **Writing an image erases the selected drive**; back up its contents and confirm the device name before continuing.

- **Ventoy:** install Ventoy on the USB drive, then copy the ISO file onto it.
- **Rufus:** select the ISO and use the ISO or DD write mode when prompted.
- **Linux terminal:** identify the whole USB device first (`lsblk`), unmount its partitions, replace `/dev/sdX` with the correct device, and run:

```bash
sudo dd if=devlabos-1.0-vanguard-amd64.iso of=/dev/sdX bs=4M status=progress oflag=sync
```

Never use a partition name such as `/dev/sdX1` as the output target. The `dd` command overwrites the specified device.

## Test with QEMU/KVM

With QEMU, KVM, and the ISO in the current directory, start a Live session with 4 GB of memory and four virtual CPUs:

```bash
qemu-system-x86_64 \
  -enable-kvm \
  -m 4096 \
  -smp 4 \
  -cdrom devlabos-1.0-vanguard-amd64.iso \
  -boot d \
  -nic user,model=virtio
```

Remove `-enable-kvm` if hardware virtualization is unavailable (the VM may run more slowly).

## Contributing and support

Bug reports, corrections, and improvements are welcome. For website changes, open a pull request against `main` and describe how the change was checked. For issues with the distribution, include the Vanguard version, hardware or virtual-machine details, and relevant error messages.

- **Contact:** [devlabstudy.ovh/kontakt](https://www.devlabstudy.ovh/kontakt)
- **DevLabStudy:** [www.devlabstudy.ovh](https://www.devlabstudy.ovh)
- **Repository:** [github.com/DevLabStudy/devlabos-vanguard](https://github.com/DevLabStudy/devlabos-vanguard)
- **ISO release:** [v1.0.0](https://github.com/tobiaszkajzer/devlabos/releases/tag/v1.0.0)

The `live-build` configuration and hooks are not part of this repository at this time. If they are published separately, use their own repository instructions to build a custom image.

## License

The MIT license in [`LICENSE`](LICENSE) applies to the original website source and original project scripts or artwork in this repository. Debian, Linux, XFCE, Calamares, firmware, and other software distributed in a future ISO are separate works and remain subject to their own copyright notices and licenses. The repository's MIT license does not replace or relicense those components.


---

## System aktualizacji punktowych OTA (`devlabos-update`) i struktura strony

### Struktura plików
- `index.html` — strona główna DevLabOS 1.0 „Vanguard” z osobnym rozdzieleniem ISO, kodu v1.1, manifestu OTA i relacji z opcjonalnym `dinstall`.
- `updates/manifest.json` — zdalny manifest OTA serwowany pod `https://devlabos.devlabstudy.ovh/updates/manifest.json`.
- `config/includes.chroot/etc/devlabos-release` — plik identyfikacji wersji systemu (`/etc/devlabos-release`).
- `config/includes.chroot/usr/local/bin/devlabos-update` — narzędzie aktualizacyjne w Pythonie 3 (GTK 3 GUI + tryby `--check`, `--cli`, `--notify`).
- `config/includes.chroot/usr/share/applications/devlabos-update.desktop` — aktywator w menu XFCE (`System;Settings;`).
- `config/includes.chroot/etc/xdg/autostart/devlabos-update-notifier.desktop` — lekki notifier w tle po zalogowaniu.

### Jak działa `devlabos-update`
1. Odczytuje bieżącą wersję z `/etc/devlabos-release`.
2. Pobiera i waliduje `https://devlabos.devlabstudy.ovh/updates/manifest.json`. Błąd sieci lub niepoprawny manifest jest zgłaszany; wydania GitHub mogą dotyczyć tylko źródeł lub ISO i nie są traktowane jako łatki OTA.
3. Po autoryzacji (`pkexec` w GUI / `sudo` w CLI) wykonuje:
   - `apt-get update && apt-get upgrade -y`
   - `dinstall --update` (jeśli `dinstall` jest zainstalowany)
   - Jeśli w manifeście jest wyższa wersja punktowa, wymaga adresu paczki `.deb` i poprawnej sumy SHA256. Pobiera ją do prywatnego katalogu tymczasowego, weryfikuje, instaluje przez APT i dopiero po powodzeniu aktualizuje `VERSION` w `/etc/devlabos-release`. Brak paczki lub sumy przerywa operację bez zmiany wersji.

Wersja `1.1` w `config/includes.chroot/etc/devlabos-release` dotyczy przyszłego obrazu z tym overlayem; sama zmiana kodu ani tag nie aktualizuje istniejących instalacji. Manifest pozostaje przy `1.0`, dopóki rzeczywista łatka OTA nie zostanie przygotowana i opublikowana.
Wersję samego narzędzia można sprawdzić poleceniem `devlabos-update --version`.

Testy aktualizatora (bez instalowania pakietów lub uprawnień administratora):

```bash
python3 -m unittest discover -s tests -v
```

### Jak wydać kolejną aktualizację punktową (np. `1.0.1`)
1. Zbuduj paczkę `.deb` zawierającą łatkę (np. doinstalowującą `policykit-1-gnome`, `gdebi` oraz konfigurującą grupę `sudo` w istniejących instalacjach) i wgraj ją do GitHub Releases.
2. Oblicz sumę kontrolną paczki: `sha256sum devlabos-patch-1.0.1.deb`.
3. Zaktualizuj `updates/manifest.json`: ustaw `"latest_version": "1.0.1"` i dodaj wpis w tablicy `"releases"` z polami `"patch_deb_url"` oraz `"patch_sha256"`.
4. Wypchnij zmiany na `main` — strona oraz manifest OTA opublikują się automatycznie, a użytkownicy otrzymają powiadomienie przez `devlabos-update --notify`.

Manifest musi być obiektem JSON z numerycznym `latest_version` (np. `1.0.1`)
oraz tablicą `releases` zawierającą dokładnie jeden wpis o tej samej wartości
`version`. Aktualna wersja bez łatki może mieć puste pola `patch_deb_url` i
`patch_sha256`; publikowana łatka wymaga adresu HTTPS i 64 znaków SHA-256.
Suma musi odpowiadać rzeczywistemu plikowi `.deb`, a nie obrazowi ISO.

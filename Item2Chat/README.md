> **Download:** [Item2Chat 7.9.0](https://github.com/vk2gpz/mc-plugins/releases/tag/Item2Chat-7.9.0) · [always-latest jar](https://github.com/vk2gpz/mc-plugins/releases/download/Item2Chat-latest/Item2Chat-latest.jar) · [all versions](https://github.com/vk2gpz/mc-plugins/releases?q=Item2Chat-&expanded=true)

# Item2Chat

Item2Chat now uses **elmer-mc** instead of vkmc, and `{i}` (the item in the player's hand, shown in chat with its details on hover) works on Minecraft **1.8 – 26.3**, on Paper and Spigot.

## Fixes
- **1.21.5+** — the item hover was missing; it now uses the new `hover_event` format.
- **26.x** — chat is read and written in the new packet layout.
- **1.19 – 1.19.2** — `{i}` was not replaced at all.
- **1.17 – 1.19.2** — messages sent as translated text no longer fail.
- **Paper 1.20 – 1.20.4 on Java 17** — the plugin failed to enable (via elmer-mc).
- **1.13 – 1.19** — no more "Unsupported class file major version 65" stack traces at startup (via elmer-mc).

## Requirements
- ProtocolLib for your server version. On **1.21.6 – 1.21.8**, ProtocolLib 5.4.0 cannot send the item hover; the item name is still shown. Use the ProtocolLib dev build there for the full hover.

Tested with a bot client on Paper 1.8.8 – 26.3 and Spigot 1.8.8 – 1.17.1, 1.21.1, 1.21.5 – 1.21.7, 1.21.11 and 26.x (1.7.10: startup only).

SHA-256 of `Item2Chat-7.9.0.jar`: `5f41686e48ff2bf62c02813d2065f5d294babd3a6b8422adfdd61d051d9ca550`

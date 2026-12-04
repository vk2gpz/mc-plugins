> **Download:** [MineResetLite 6.1.0](https://github.com/vk2gpz/mc-plugins/releases/tag/MineResetLite-6.1.0) · [always-latest jar](https://github.com/vk2gpz/mc-plugins/releases/download/MineResetLite-latest/MineResetLite-latest.jar) · [all versions](https://github.com/vk2gpz/mc-plugins/releases?q=MineResetLite-&expanded=true)

MineResetLite
=============

Lightweight implementation for automatic mine resets on Spigot/Paper servers.

## Features

- It supports current Minecraft versions (tested on Paper 26.3) as well as older versions.
- It supports non-cuboid shape mines such as Polygon2D, Cylinder, Ellipsoid in addition to a traditional cuboid.  You can use WorldEdit to specify such complex shape mines.
  [Polygon shape Mine](https://youtu.be/71dxuIUpRb4?si=g2oJilb-ZwlAAxyL)

- It works with v6, v7 and new-v7 WorldEdit (including FastAsyncWorldEdit).
- This version also supports 1.13 style block specification, it supports all the following formats:
    - STONE
    - 1
    - STONE:2
    - GRANITE
    - 1:2
    - <custom_block_name_ID> (if you have custom blocks from a plugin like ItemsAdder, you can put the custom block's ID).
- Mines can reset when a percentage of their blocks has been mined, count broken blocks, run commands for
  lucky blocks, and give players potion effects while they are inside (see `/mrl help` for the commands).
- To show mine information on signs or holograms, use PlaceholderAPI. MineResetLite comes with a built-in
  PlaceholderAPI expansion (no separate expansion to install), and its placeholders work with plugins such as
  HolographicExtension, PAPISign (its overview page has an example MineResetLite sign) and DynamicSigns.


## Building

Requirements: JDK 21 or newer (the build compiles against the Spigot 26.x and Nexo APIs; the
plugin itself is compiled to Java 8 bytecode so it still loads on older servers).

```sh
./gradlew build
```

The plugin jar is written to `build/libs/MineResetLite-<version>.jar`. All dependencies are
downloaded from public Maven repositories; nothing needs to be installed locally first.

## Testing on a local server

```sh
./gradlew runServer
```

This builds the plugin and starts a local Paper server in `run/` with MineResetLite and WorldEdit
installed (the first run downloads Paper, Minecraft and WorldEdit). On the very first run the server
stops and asks you to accept the Minecraft EULA: set `eula=true` in `run/eula.txt` and run again.
Then connect to `localhost` and `op` yourself from the server console.

Optional properties (`-P...` or in `~/.gradle/gradle.properties`):

| Property | Default | |
| --- | --- | --- |
| `testServerVersion` | `26.3` | Paper version to run |
| `testServerDir` | `run` | Server directory, e.g. to keep it outside a synced folder |

## Optional integrations

MineResetLite works on its own. If these plugins are installed it uses them; none are required
at runtime and none are bundled into the jar:

| Plugin | Used for |
| --- | --- |
| WorldEdit 6 / 7 | Creating mines from a selection (cuboid, polygon, cylinder, ellipsoid) |
| PlaceholderAPI | `%mineresetlite_...%` placeholders |
| ItemsAdder, Oraxen, Nexo | Custom blocks in mine compositions |
| TokenEnchant | Handling TokenEnchant explosions and potion effects inside mines |

TokenEnchant is not open source, so the build compiles against small stand-in classes in
`src/stubs/java`. They declare only the events MineResetLite listens to and are never packaged.

## Project layout

| Path | Contents |
| --- | --- |
| `src/main/java` | The plugin |
| `src/worldedit6/java` | WorldEdit 6 support, compiled separately because WorldEdit 6 and 7 share class names |
| `src/stubs/java` | Compile-only TokenEnchant API stubs |

## License

Apache License 2.0; see [LICENSE](LICENSE).

MineResetLite was originally written by jjkoletar and is maintained by vk2gpz. jjkoletar released
the original MineResetLite under the Apache License 2.0, as stated on its project page
(<https://dev.bukkit.org/projects/mineresetlite>; source: <https://github.com/jjkoletar/MineResetLite>).
The code under `com.koletar.jj.mineresetlite` is based on it and has been modified. The utility classes
under `com.vk2gpz.mineresetlite.util`, `.hook` and `.update` are adapted from vk2gpz's
elmer / elmer-mc libraries (Apache-2.0). The elmer-debug, elmer-mc-material and elmer-mc-sound
libraries (Apache-2.0, from `https://repo.vk2gpz.com/releases`) are bundled into the plugin jar
under `com.vk2gpz.mineresetlite.lib.elmer`.

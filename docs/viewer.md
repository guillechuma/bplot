# The viewer

`bplot view plot.json` opens a window that follows changes to the spec and its data. The window is a second program,
`bplot-view`, so that `bplot` itself needs no graphics libraries. `bplot` looks for it next to itself and on the `PATH`.

From the repository's folder:

```sh
tools/view.sh test     # needs no window
tools/view.sh build    # writes target/bplot-view
```

On Linux it needs:

- a Vulkan driver
- the development packages for Wayland, XCB, xkbcommon, FreeType, HarfBuzz and Fontconfig
- [wgpu-native](https://github.com/gfx-rs/wgpu-native/releases) v29, unpacked into `~/.local/wgpu-native` or the folder
  in `WGPU_NATIVE`

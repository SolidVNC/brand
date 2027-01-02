# Brand details

## Colors

The source of all color values is `tokens/colors.json`. The build writes the same values to `tokens/colors.css`.

| Name | Value | Use |
| --- | --- | --- |
| Navy | `#17215C` | Screen, text |
| Pale blue | `#D3E4FF` | App icon tile, light backgrounds |
| Coral | `#FF7A59` | Right stroke of the V on navy |
| Deep coral | `#E4532F` | Right stroke of the V on pale blue |
| White | `#FFFFFF` | Left stroke of the V on navy |

Navy text on pale blue has a contrast ratio of 11.6:1. Do not use coral for text on white. The contrast is too low.

### State colors

| State | On a light bar | On a dark bar |
| --- | --- | --- |
| Ready | `#2459E0` | `#3B7BFF` |
| Connected | `#D9142B` | `#FF3B3F` |
| Problem | `#E3A000` | `#EDAC00` |

The V is white in all states. Only the screen color changes, so a change of color always shows a change of state.

The yellow is dark, because white on a bright yellow is difficult to see. Do not make it lighter.

Do not use coral in a state icon. Coral is too similar to the red of the connected state.

## Type

The name uses Familjen Grotesk Bold. The letters in the logo files are outlines, so you do not need the font to show the logo. The font has the SIL Open Font License. The license is in `fonts/OFL.txt`.

## Logo rules

- Keep a clear space around the logo. Make the space equal to the height of the stand.
- Use the full logo at 32 px and larger. Below 32 px, use the tray icons or the favicon.
- Use `color` on light backgrounds and `color-on-dark` on dark backgrounds.
- Use `black` or `white` when you can print or show only one color.
- Do not stretch, rotate or change the color of the logo.

## App icons

| Platform | Files |
| --- | --- |
| Windows | `app-icons/windows/solidvnc.ico`, 16 px to 256 px |
| macOS | `app-icons/macos/solidvnc.icns` |
| Linux | `app-icons/linux/hicolor`, in the freedesktop icon theme layout |
| iOS | `app-icons/ios/solidvnc-1024.png`. The system applies the corner shape. |
| Android | Foreground and monochrome layers. Set the background layer to `#D3E4FF`. |
| Web | `app-icons/web`, with a favicon, a touch icon and two manifest icons |

## Tray icons

A state must be clear without color. In the one-color icons, the shape shows the state.

| State | One-color shape |
| --- | --- |
| Ready | An outlined screen with a V |
| Connected | A filled screen with a V |
| Problem | A filled screen with an exclamation mark |

### Windows

Use the `.ico` files in `tray/windows`. Select the `light` or `dark` file to match the theme of the taskbar. Change the file when the theme changes.

### macOS

Use the files in `tray/macos`. These are template images. macOS uses only the transparency of the image and applies the correct color. Keep `Template` at the end of the file name.

### Linux

Use the `symbolic` files when the desktop changes the color of the icons. Use the `color` files for other desktops. Some desktops, such as GNOME, do not show tray icons by default. Thus, always show the state in the app window also.

## Installer pictures

The files in `installers/macos` are for the disk images. The `@2x` files are for Retina displays. The window has 680 x 440 points.

| File | Use | Center of the icons |
| --- | --- | --- |
| `client` | Two programs that go to Applications | (135, 232), (305, 232) and (555, 232) |
| `server` | One installer | (340, 232) |
| `installer.png` | The left side of the installer window | |

Keep the background light. Finder writes the file names in black on a picture.

## Social images

`social/repositories` has one image for each repository. GitHub and chat programs show it for a link to the repository. Each image is 1280 x 640 px. `github.png` is for the repository `.github`.

GitHub does not read these files from the repository. To use an image, upload it in the settings of the repository, below **Social preview**. Do this again after each change.

The tags are topics of the repository on GitHub. Keep the two the same.

## Build the files

The files in `logo`, `app-icons`, `social`, `tray` and `installers` are build output. Do not edit them. Change the source, then build again.

| Source | Contents |
| --- | --- |
| `tools/marks.py` | Shape of the logo and the tray icons |
| `tokens/colors.json` | Color values |
| `tools/shapes.py` | SVG documents and text |
| `tools/social.py` | Text, tags and drawings of the social images |
| `tools/build.py` | Sizes and file formats |

You must have Python 3 and Node.js.

1. Install the Python packages: `pip install -r tools/requirements.txt`
2. Install the browser that makes the PNG files: `npm install --no-save playwright && npx playwright install chromium`
3. Build the files: `python tools/build.py`

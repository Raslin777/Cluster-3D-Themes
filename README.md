# Cluster 3D Themes (`cluster3d-catalog-v1`)

Official theme repository for **Cluster 3D** on BMW iDrive 7 (MGU).

Anyone can create their own GitHub repository in this format and add `owner/repo` directly inside the **Cluster 3D** app (on the car's **Repos** tab or in the **PC 3D Tester**)!

## Theme gallery

Select a preview for the full 1920 × 646 image. These simulator renders use the same speed, RPM and lighting time to make the designs easy to compare.

**Chicane Pro 3D** (needs Cluster 3D 0.22.0)<br>[![Chicane Pro 3D](previews/chicane-pro-3d.png)](previews/chicane-pro-3d.png)

**Grand Touring 3D** (download only, needs Cluster 3D 0.19.0)<br>[![Grand Touring 3D](previews/grand-touring-3d.png)](previews/grand-touring-3d.png)

**Pacific GT 3D** (needs Cluster 3D 0.17.0)<br>[![Pacific GT 3D](previews/pacific-gt-3d.png)](previews/pacific-gt-3d.png)

**Crystal Deck Nav** (needs Cluster 3D 0.18.0)<br>[![Crystal Deck Nav](previews/crystal-deck-nav.png)](previews/crystal-deck-nav.png)

**Crystal Deck 3D** (needs Cluster 3D 0.15.0)<br>[![Crystal Deck 3D](previews/crystal-deck-3d.png)](previews/crystal-deck-3d.png)

**Crystal 3D** (needs Cluster 3D 0.14.1)<br>[![Crystal 3D](previews/crystal-3d.png)](previews/crystal-3d.png)

**Alpine GT 3D**<br>[![Alpine GT 3D](previews/alpine-gt-3d.png)](previews/alpine-gt-3d.png)

**Classic Black 3D** (needs Cluster 3D 0.16.0)<br>[![Classic Black 3D](previews/classic-black-3d.png)](previews/classic-black-3d.png)

| **BMW Monolith Hyperion 3D**<br>[![BMW Monolith Hyperion 3D](previews/bmw-hyperion-3d.png)](previews/bmw-hyperion-3d.png) | **BMW Vision Neue-M 3D**<br>[![BMW Vision Neue-M 3D](previews/bmw-vision-3d.png)](previews/bmw-vision-3d.png) |
|:---:|:---:|
| **Corsa Red 3D**<br>[![Corsa Red 3D](previews/corsa-red-3d.png)](previews/corsa-red-3d.png) | **Cyber Crimson 3D**<br>[![Cyber Crimson 3D](previews/cyber-crimson-3d.png)](previews/cyber-crimson-3d.png) |
| **Cyber Cyan 3D**<br>[![Cyber Cyan 3D](previews/cyber-cyan-3d.png)](previews/cyber-cyan-3d.png) | **GT Emerald 3D**<br>[![GT Emerald 3D](previews/gt-emerald-3d.png)](previews/gt-emerald-3d.png) |
| **M Motorsport 3D**<br>[![M Motorsport 3D](previews/m-motorsport-3d.png)](previews/m-motorsport-3d.png) | **M5 Cyber Motorsport 3D**<br>[![M5 Cyber Motorsport 3D](previews/m5-cyber-motorsport-3d.png)](previews/m5-cyber-motorsport-3d.png) |
| **M5 Heritage 3D**<br>[![M5 Heritage 3D](previews/m5-heritage-3d.png)](previews/m5-heritage-3d.png) | **M5 Track Redline 3D**<br>[![M5 Track Redline 3D](previews/m5-track-redline-3d.png)](previews/m5-track-redline-3d.png) |

## Connect on iDrive

[Cluster 3D](https://github.com/Raslin777/mgu-private-apps/tree/main/projects/Cluster-3D) version 0.19.0 includes this repository by default. Install the app from [MGU Store Releases](https://github.com/Raslin777/mgu-private-apps/releases/tag/cluster-3d-v0.19.0). Online access uses mgu-uplink. The built-in themes also work offline, and so does Grand Touring once it is installed.

The app divides larger dashboards into two layers to respect the limit of 16 parts per mesh. All seventeen themes use the app renderer, so you can keep existing downloads. While parked, swipe left or up for the next page and right or down for the previous page. You can also turn the iDrive controller to a page button and press it.

1. While parked, open **Repos** and check for **Raslin777/Cluster-3D-Themes**. Tap **Refresh All Now** to check immediately.
2. Open **Themes → Online** and tap any image for a larger preview. **INSTALL** downloads and applies the theme.
3. To remove a download, open **Themes → In car**, apply a different theme and tap **DEL** on the downloaded card. The built-in copy reappears if it has the same ID.

[View the illustrated theme guide](https://github.com/Raslin777/mgu-private-apps/blob/main/projects/Cluster-3D/previews/theme-guide/poster.png)

## Chicane Pro 3D

Use Cluster 3D 0.22.0 or later. Older versions do not know this dashboard and show their round layout in its colors instead.

Two open hexagons, after the iDrive 8 display in current M cars. The left one shows speed in blue with a fuel gauge, the right one gear and revs in red with oil temperature. The figures beside the pointers light up.

- **BC button.** Performance, Vitals, Trip, G-Force, Map and Assisted Driving. The map uses the app's **Nav map** setting and shows BMW's route. The driving view shows the lanes and road users the car reports.
- **Sport and Track.** The red hexagon straightens into a leaning rev bar with a large gear. Two rows of shift lights fill from 4,800 rpm and flash red at 6,000. The BC button changes between tires, G-force and engine readings.

The scales change with the car's units: 200 mph and °F or 320 km/h and °C.

Every line is drawn on the panel's own pixels, so nothing is scaled or compressed. `palette.accent` and `arcHi` color the speed side, `accent2` and `arcRed` the revs. All artwork was drawn for this theme and it contains no BMW files or fonts. The outlined M mark at the bottom left is a trademark of BMW AG. Set `features.mEmblem` to `false` to leave it out.

It has run in the PC simulator and against the real renderer service with a stand-in for the display. **It has not been verified on a car.** Apply it for the first time in Park.

## Grand Touring 3D

A download only: it is not part of the app. In **Themes → Online**, tap **INSTALL** on its card. That fetches about 1.4 MB, previews included, and applies the theme. It then works offline. **DEL** removes it with its pictures.

It needs Cluster 3D 0.19.0 or later, which can draw this kind of theme. Older versions do not list it.

Three round instruments sit in brushed metal and stitched leather. The left dial shows speed with clock, outside temperature and odometer. The tachometer surrounds the digital speed, gear, drive mode and telltales. The right dial has fuel and coolant pointers around the BC display with Performance, Vitals, Trip & Fuel and G-Force. The housing dims at night while the scales stay lit. The collar around the center display fills with amber from 4,800 rpm and turns red at 6,000. Use `materials.shiftStartRpm` and `materials.redlineRpm` to move the cue. The printed red zone stays at 6,000 rpm.

It has run in the PC simulator and against the real renderer service with a stand-in for the display. **It has not been verified on a car.** Apply it for the first time in Park and watch the cluster and HUD for a minute.

The lettering is Jost, under the SIL Open Font License 1.1 (`LICENSES/OFL-1.1-Jost.txt`).

## Pacific GT 3D

Use Cluster 3D 0.17.0 or later. Older versions do not contain this scene and draw a round dashboard in its colors instead. A blue BMW M6 follows a coast road across the whole panel, in afternoon, sunset, moonlight, rain and fog. Doors, trunk and hood open in Park. It shares Alpine GT's steering, suspension, lamps and weather.

It needs Cluster renderer 0.9.0 or later. The scene has run in the PC simulator and against the real renderer service with a stand-in for the display. Its frame rate on a car has not been measured.

## Classic Black 3D

Use Cluster 3D 0.16.0 or later. Older versions do not know this dashboard and show their round layout instead.

A photorealistic analog cluster with no road or car. The speedometer and tachometer sit in satin chrome rings with inset fuel and oil temperature gauges. The center screen shows drive mode, speed, gear, outside temperature, clock, range and odometer. The BC stalk cycles through Performance, Vitals, Trip & Fuel and G-Force. Eight shift lights fill from 4,800 rpm and flash red at 6,000, 2.5 times a second. The dials change with the car's units: 180 mph and °F or 280 km/h and °C.

The metal, leather and print are baked images supplied by the app. The theme file sets the needle color, screen colors and shift points. The printed red zone always starts at 6,000 rpm, so keep `materials.redlineRpm` there unless you accept the mismatch.

## Crystal Deck Nav

Use Cluster 3D 0.18.0 or later. Older versions do not have this layout and would show a round-dial fallback.

Crystal Deck's glass and gauges over a live map. The roads round the car come from OpenStreetMap and are saved on the head unit. Turn on **Settings → Nav map → Download** in the app to get them. While BMW's own navigation guides, the way ahead is blue. The street you are on stands below the car. It has not run on a car yet.

Map data (c) OpenStreetMap contributors, ODbL.

## Crystal Deck 3D

Use Cluster 3D 0.15.0 or later. Older versions do not have this layout and would show a round-dial fallback.

The glass is path traced offline at the panel's own 1920 x 646 pixels. The light of every gauge is kept as a separate pass, so live values light the glass, its reflections in the shelf and the slabs beside it.

- **Speed:** four ice-blue slabs rise one after another, 20 mph (30 km/h) each. Above that the scale lines light up.
- **Revs:** eight ribbed blocks, one per 1,000 rpm, with a hot edge at the exact engine speed. The last two rest red. All of them pulse from `materials.redlineRpm`.
- **Shift cube:** each gear change turns a solid glass cube through the picture. It is ray traced live and refracts the road behind it.
- **Road:** lane dashes and the route ribbon move with distance traveled.
- **Signs:** the limit plate follows the front camera. The exit sign follows route guidance. Both stay off without a reading.
- **Card:** the BC stalk cycles it through track or trip average, vitals, trip and G-force. No track signal is known yet, so on the car it starts with the trip average.
- **Thermal bars:** coolant above, oil below. They glow from ice to ember while the engine works hard. The coolant figure turns red from 118 °C.

## Crystal 3D

Use Cluster 3D 0.14.1 or later. The app supplies the path-traced light layers and this file sets the colors and shift points. An older app shows its round layout in Crystal's colors instead. Eighty stones follow speed and RPM. The ring pulses amber at 5,300 rpm and red at 6,000. To make your own version, change `palette.arcLo`, `palette.arcHi`, `palette.accent`, `materials.redlineRpm` or `materials.shiftStartRpm` and keep `features.style` set to `crystal`.

## Alpine GT 3D

Use Cluster 3D 0.13.8 or later for Alpine GT 2.4.1. The app supplies the new bodywork, including for existing downloads. Indexed bodywork and terrain keep the scene at one mesh with 15 parts, 59,475 vertices and 74,214 triangles. The renderer shades projector lenses, machined alloy wheels, drifting clouds, snow and sunset reflections in existing passes. It pairs a compact titanium tachometer with a graphite sedan and a blue-and-white gauge roundel. Rolling fog drifts through the valleys and scatters light from each headlamp. Road markings, trees and mountains move with vehicle speed. The trunk carries a centered roundel and an M plate. In Park at zero speed the view orbits once every 24 seconds. Four doors, the trunk and the hood animate independently from BMW contact switches. Side windows, roof slide and tilt and mirror folds follow optional BMW readings. A lock signal can also fold the mirrors while parked. Cabin lighting follows reported hue, preset and brightness. Set `materials.ambientSlots` to twelve hex colors, using `#RRGGBB/#RRGGBB` for separate main and contour colors. Preset colors, signal scaling and numeric lock codes are estimates until verified on the vehicle. The driver sits on the left. The driving camera follows the road at both axles. Each wheel rolls with distance, the front pair steer into curves and the suspension responds to acceleration and braking. Steering bends the pass with lateral G as a fallback. Low and high beams follow vehicle lighting status and sweep across the road and trees with steering. Without lighting data the clock controls low beams. Turn signals and hazards follow BMW indicator status with locally timed flashes. Brake lights follow lamp status with deceleration as a fallback. Wiper activity brings rain, spray and wet-road reflections. Lighting follows the cluster clock with dawn at 06:00 and dusk at 18:00. The shift cue defaults to 6,000 rpm. The BC stalk cycles through Performance, Vitals, Trip & Fuel and G-Force. The engraved scale is fixed at 8,000 rpm. Use `materials.redlineRpm` and `materials.shiftStartRpm` to adjust the shift cues.

## Repository Layout

```text
catalog.json              # Generated manifest listing all themes + SHA-256 hashes
themes/
  chicane-pro-3d.json     # Chicane Pro 3D (blue speed and red rev hexagons, live map, driving view, M view in Sport)
  pacific-gt-3d.json      # Pacific GT 3D (coast road, arc tachometer and pre-rendered light)
  crystal-deck-nav.json   # Crystal Deck Nav (the glass decks over a live map)
  crystal-deck-3d.json    # Crystal Deck 3D (path-traced glass decks, lit rev blocks, shift cube)
  crystal-3d.json         # Crystal 3D (cut-crystal rings, path-traced light, four BC views)
  alpine-gt-3d.json       # Alpine GT 3D (single chronograph, alpine pass and adaptive lighting)
  classic-black-3d.json   # Classic Black 3D (photorealistic analog dials and center screen)
  cyber-crimson-3d.json   # Cyber Crimson 3D (OLED black, speed-red road, G-reactive pods, RPM shift flash)
  m-motorsport-3d.json    # M Motorsport 3D (OLED black, machined titanium pods, crimson accents)
  cyber-cyan-3d.json      # Cyber Cyan 3D (OLED black, dynamic G-force pods & camera)
  corsa-red-3d.json       # Corsa Red 3D (OLED black, deep 22-degree tilted track pods)
  gt-emerald-3d.json      # GT Emerald 3D (OLED black, champagne-titanium + racing green)
packs/
  grand-touring-3d.json   # Grand Touring 3D, a theme with its own pictures
  grand-touring-3d/       # Its dial pictures, lettering and previews
tools/
  build_catalog.py        # Validates themes and packs and regenerates catalog.json
  grand-touring/          # The Blender scene and tools that made its pictures
```

## Creating & Publishing Your Own Theme Repo

1. Fork this repository (or create any public GitHub repo with `catalog.json` + `themes/*.json`).
2. Add or edit a `.json` file under `themes/` following `cluster3d-theme-v1` (palette, 3D camera angles, bezel/bowl/needle materials, redline, and feature toggles).
3. Test it locally on your PC using `Cluster-3D/tools/pc_tester.py`!
4. Put matching PNGs in `previews/<theme-id>.png`. Run `python tools/build_catalog.py` to validate every theme and regenerate `catalog.json` with fresh SHA-256 hashes.
5. Push to GitHub (`main` or `master` — Cluster 3D fetches `/HEAD/catalog.json`).
6. In **Cluster 3D** on your car (or PC Tester), open the **Repos** tab and add `your-username/your-repo-name`.

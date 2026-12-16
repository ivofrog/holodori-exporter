# holodori exporter

Export your **hololive Dreams** account for [holodori.best](https://holodori.best), **HoshiDori**, or both. The app saves the files on your computer so you can review them before importing them.

[Download the latest release](https://github.com/ivofrog/holodori-exporter/releases/latest) · [Free Chats](#free-chats-for-holodoribest) · [What’s new in 1.4.1](#141) · [Credits](#credits)

> **Exporter v1.4.1** · hololive Dreams v1.3.1 · holodori.best v5.12.0 · HoshiDori v2.0.0-beta.2

## Usage (Release)

Download the ZIP for your system from [Releases](https://github.com/ivofrog/holodori-exporter/releases/latest) and unzip it.

| System | Download | How to open |
| --- | --- | --- |
| Windows | `holodori-exporter-windows.zip` | Run **holodori exporter.exe**. |
| macOS (Apple silicon) | `holodori-exporter-macos.zip` | The app is unsigned. The first time, right-click **holodori exporter** and choose **Open**. |
| Linux | `holodori-exporter-linux.zip` | Run **holodori exporter**. If needed, run `chmod +x "holodori exporter"` once. |

### Export your account

1. For an all-area Free Chat scan, sign in to hololive Dreams once after the daily reset. Close the game on every device before exporting. Signing in through the exporter ends any open game session.
2. Choose your sign-in method, region and save folder. For Steam, the exporter uses the last account you signed in with on this computer.
3. Under **Export for**, select **holodori.best**, **HoshiDori**, or both. If you track Free Chats on holodori.best, read [which profile to use](#free-chats-for-holodoribest) before continuing.
4. Enter your account details. Review the **Disclaimer** if it appears, then continue. Keep the game closed until the export finishes.
5. Click **Open folder** and import each file at its destination.

| File | Where to import it |
| --- | --- |
| `<user id>.hdbest` or `<user id>.free-chats.hdbest` | holodori.best → **My Game Data → Profiles** → **Upload Profile** or **Update Current Profile** |
| `<user id>.hoshidori.json` | HoshiDori → **Inventory → Import JSON**, or use **Copy import link** |
| `<user id>.hoshidori-holoboards.json` | HoshiDori → **Holoboard → ⋯ → Import JSON** |

The first time you open the app, holodori.best is on and HoshiDori is off. The app remembers those two choices. **Export Free Chats in all areas** starts off each time you launch the app.

## Free Chats for holodori.best

> [!WARNING]
> **Updating a holodori.best profile with the standard file resets Free Chats in every other area to incomplete.** This happens when you update the profile on the site. Your in-game Free Chat progress stays the same.

| Export Free Chats in all areas | Profile saved | Free Chats included |
| --- | --- | --- |
| Off (default) | `<user id>.hdbest` | Only the area where you last logged in. Your character stays there. |
| On | `<user id>.free-chats.hdbest` | Read progress the exporter can verify across supported areas, combined with previously saved progress. |

If you already track Free Chats on holodori.best, **use the `.free-chats.hdbest` file** when updating your profile. Both files contain the rest of your account data. The switch only affects holodori.best. HoshiDori and the Holoworks tracker never start a scan on their own.

### Run an all-area scan

1. Open the game and sign in once after the daily reset. Close it on **every device**.
2. In the **.hdbest** card, turn on **Export Free Chats in all areas**. Choose Steam, transfer ID or account credential and continue to the account screen.
3. Read the disclaimer. Choose **Back** to review your settings or **Continue** to start the scan.
4. Allow about a minute or more. The progress log shows the login checks, each Park area, the return trip and the location check. Wait for **All done** before opening the game again.

> [!CAUTION]
> **Do not log in on any device or force-quit the exporter during a scan.** The exporter checks this computer, but it cannot prevent another login. Losing the connection or signing in elsewhere can leave your character in another area.
>
> This is an unofficial tool. Automated activity may put your account at risk of restrictions. The scan repeats the home login and moves your character through the Park. This can update your login time and change which chats appear. It never marks a chat as read.

Each export mode has its own **Don’t show this again** setting. Hiding a disclaimer removes that step from the sidebar. The safety checks and the warning during an all-area scan stay active.

### What a scan can recover

The game only shows the chats available at each site that day. A full scan combines what it finds with the same player’s standard and all-area profiles in the save folder, plus local history for that player and region. A chat missing from today’s rotation keeps its previously recorded progress. The exporter can’t recover progress stored only on the website or chats it has never seen.

A standard export saves the previous standard file’s read marks locally before replacing it. Only the all-area export uses that history. You can scan again on the same game day.

### If a scan stops

- **Daily login or reset.** The exporter checks today’s login, spaces game requests about five seconds apart and avoids the last ten minutes before reset. Only one scan can run at a time.
- **Quest conflict.** The exporter skips an area if moving there could advance an open quest. If the return trip would conflict with a quest, the scan stops before moving. Finish the relevant quest step and try again.
- **Interrupted scan.** After a move, the exporter tries to return you to your starting area and checks the account and location again, even after an error. If it can’t verify the return, wait for the export to stop and check your location in the game before retrying.

If any supported area is skipped, missing or unverified, the exporter reports the problem and leaves the existing profile untouched. It keeps confirmed read marks locally for the next scan.

### Game updates

The exporter checks which Park data the game uses. If the relevant data is unchanged, it can reuse the bundled or cached map after a game update. When the map or quest rules change, it looks for matching public data from [HolodoriDB](https://github.com/HolodoriDB/holodori-db-eng-diff). If that data isn’t available yet, the scan stops before sign-in. You can retry later or use a standard export with the limitation above.

## Updates

When you open the app, it checks GitHub for a newer release. Click **new version available** next to the version number in the sidebar to open the release page. Download the ZIP for your system, close the app and replace the old copy. Your settings and Free Chat history are stored separately.

## HoshiDori inventory file (`--hoshidori`)

Select **HoshiDori** under **Export for**. To keep your custom cards, presets, defaults and upgrade bonus, first export your current inventory from HoshiDori. Click **Import HoshiDori Inventory** in the exporter and select that JSON file.

The exporter saves an inventory file and, if you have holoboards to export, a separate holoboard file. Import each file on its own page. HoshiDori adds the holoboards as a new profile and leaves your existing profiles in place.

You can also click **Copy import link** on the results screen. Select your profile in HoshiDori, then open the link in the same browser. HoshiDori lists every change for you to review before anything is saved. The link updates cards, holomem ranks, cubes and hexas, and the memory bonus. It leaves your custom cards, presets, defaults and upgrade bonus as they are. Holoboards still need their file. The link contains your inventory, so keep it private.

| HoshiDori field | How the exporter fills it |
| --- | --- |
| Cards | Reads ownership and bloom from the account. Calculates levels from card EXP and applies the limit break cap. |
| Holomem ranks | Reads ranks from your in-game profile. |
| Cubes and hexas | Adds the materials spent on your boards to the materials you currently hold. |
| Memory bonus | Counts collected memories (posters). The bonus reaches **20% at 170 memories** and stays there. |
| Upgrade bonus | Copies the bonus from your imported inventory when present. These files use format version 6 for HoshiDori 2.0. |
| Holoboards | Saves the board builds separately for **Holoboard → ⋯ → Import JSON**. |
| Presets and defaults | Copies them from your imported inventory. Without one, HoshiDori keeps the selected profile’s settings. |
| Custom cards | Preserves ownership, bloom and level from your imported inventory. Without one, HoshiDori can reset those values to its preset defaults. |

HoshiDori can reject an inventory containing an unknown card or holomem. When you supply a current inventory, the exporter leaves out entries HoshiDori doesn’t recognize and shows a warning. If you delete a custom card in HoshiDori, export a fresh inventory before using it here.

The card list and holoboard node costs are built into the exporter. New holomems use the same node costs. Check the results screen for warnings about unknown cards or nodes.

## Holoworks tracker (hidden)

Click the Kobo Kanaeru icon in the top left to switch to the **holoworks tracker**. Click it again to switch back.
The app always opens as the exporter.

Each holomem earns Green Cubes at the following Holoworks achievement milestones.

| Holoworks count | 1 | 5 | 10 | 30 | 50 | 100 | 200 | 300 | 400 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Green Cubes | 20 | 20 | 20 | 30 | 30 | 30 | 40 | 40 | 40 |

The tracker signs in the same way as an export and saves `<user id>.holoworks.xlsx`. The spreadsheet groups holomems by generation.

| Column | Meaning |
| --- | --- |
| Holoworks | how many times you've completed Holoworks with them |
| Remaining | how many more Holoworks until 400, the last tier |
| Current Tier | the last tier you've reached (its Holoworks count) |
| Until Next | how many more Holoworks until the next tier |
| Next Tier | the next tier (its Holoworks count) |
| Next Cubes | Green Cubes you'll get when you reach the next tier |
| Cubes Left | Green Cubes from every tier you haven't reached yet |

Tiers you've already reached count as collected, since achievements are usually claimed right away.
The Holoworks counts are plain numbers, so you can update one yourself and its row recalculates.
It opens in Excel, Google Sheets or Numbers.

## Settings and privacy

Your sign-in details go to the game servers. The exporter also contacts GitHub for release information, game version data, file definitions and public Park data. Your `.hdbest` profile is compressed JSON without encryption. Keep exported files private.

The exporter saves your region, folders, export choices and hidden disclaimers in `settings.json`. This file contains no sign-in details.

| System | Settings folder |
| --- | --- |
| Windows | `%APPDATA%\holodori-exporter` |
| macOS | `~/Library/Application Support/holodori-exporter` |
| Linux | `~/.config/holodori-exporter` or `$XDG_CONFIG_HOME/holodori-exporter` |

The `free-chats` folder stores chat and character IDs separately for each player and region. The `park-*.json` files contain public Park data. To show a disclaimer again, close the app and remove the corresponding entry from `settings.json`.

| Disclaimer | Entry to remove |
| --- | --- |
| Last area only | `hide_current_area_warning` |
| All areas | `hide_free_chat_warning` |

## Usage (Python)

Use Python 3.10 or later. Download and unzip the source, open a terminal in the project folder and run the following commands to install the dependencies and open the app.

```bash
python -m pip install -r requirements.txt
python main.py
```

For command-line exports, use one of these examples. Replace `us` with `as` or `jp` for a different region.

```bash
# Standard holodori.best profile with Free Chats from the last area only
python main.py --source steam --region us

# All-area profile with the safety checks described above
python main.py --source steam --region us --free-chats

# Standard profile plus HoshiDori files
python main.py --source steam --hoshidori

# Keep custom cards, presets and the upgrade bonus from a HoshiDori inventory
python main.py --source steam --hoshidori --hoshidori-base my-hoshidori-export.json

# HoshiDori only
python main.py --source steam --hoshidori --no-hdbest
```

The `--free-chats` option works with Steam, transfer ID and account credential sign-in. It requires a `.hdbest` export and cannot be combined with `--no-hdbest` or passive capture. With `--json`, `freeChatScope` identifies the profile as `current-area` or `all-areas`.

## Sources (`--source`)

| Source | Platform | How it works |
| --- | --- | --- |
| `steam` | Windows, Linux (Proton), macOS (CrossOver or Whisky) | Uses the Steam game’s saved sign-in on this computer. |
| `transfer` | Any platform | Prompts for your in-game transfer ID and password. Restart the game after the export to sign back in. |
| `credential` | Any platform | Uses a raw account credential you already have. This is an advanced option. |

The command-line-only `mitm` source may no longer work with current versions of the game. See [advanced usage](#advanced-command-line-only).

### `steam`

```bash
python main.py --source steam
```

Launch the Steam game on this computer and sign in at least once, then close it. The exporter looks for the newest saved sign-in in the game data folder.

| Platform | Where the exporter looks |
| --- | --- |
| Windows | `%USERPROFILE%\AppData\LocalLow\QualiArts, Inc_\hololive-Dreams` |
| Linux (Steam / Proton) | Steam’s Proton folders, including extra Steam libraries. The usual location is `~/.steam/steam/steamapps/compatdata/4282500/pfx/drive_c/users/steamuser/AppData/LocalLow/QualiArts, Inc_/hololive-Dreams`. |
| macOS | CrossOver and Whisky bottles, or a Wine installation. |

For a different location, click **Change…** next to **Game data folder** or pass `--steam-folder "<path to the hololive-Dreams folder>"`.

### `transfer`

```bash
python main.py --source transfer
```

Enter your transfer ID and password when prompted. You can also supply them with `--migration-id` and `--password`. Prompting keeps them out of your shell history.

### `credential` (advanced)

```bash
python main.py --source credential
```

Enter your raw account credential when prompted, or supply it with `--credential`. A transfer ID and password belong to the `transfer` method. Never share your credential.

## Advanced: command line only

Passive capture is available only from a terminal. It uses the current area and never starts an all-area scan.

### `mitm`

> [!NOTE]
> This source was added upstream, so I decided to keep it in this fork.
>
> Ranks would be included when you visit your profile in-game, and left out (with a warning) otherwise.

Reads your account by watching the game's own network traffic, instead of signing in, so the game is **not** signed out.

```
pip install mitmproxy
mitmdump -s holodori_profile_export/sources/mitm.py --set hdbest_out=.
```
Route the game client through mitmproxy (trust its CA), then launch/relaunch the game (load into the game past the title screen!). When the home
screen loads, the script decodes the snapshot and writes the `.hdbest`.

To also make the HoshiDori files, add `--set hoshidori=true` (and `--set hoshidori_base=<file>` to build on your current HoshiDori inventory and keep custom cards; `--set no_hdbest=true` skips the `.hdbest`):

```
mitmdump -s holodori_profile_export/sources/mitm.py --set hdbest_out=. --set hoshidori=true
```

Basic knowledge on how to intercept network requests (or use a proxy) is required.

> [!WARNING]
> **This may no longer work.** The game ignores the certificates trusted on your device, so it rejects mitmproxy's certificate.
> The `--emudhra` option found on newer versions of mitmproxy used to get around this, but Unity has released a fix that no longer trusts the leaked eMudhra certificates, and current versions of the game reject it too.
> Use the `steam` or `transfer` source instead.

*Easy for non-Android devices. Requires a rooted Android device if used on Android.

## Credits

- Thanks to [YumYummity](https://github.com/YumYummity) for creating [HolodoriDB/holodori-profile-export](https://github.com/HolodoriDB/holodori-profile-export), the original exporter this project is forked from.
- Special thanks to **JSarvise** for helping with the Free Chat exporter and sharing how [holobuilder](https://github.com/JSarvise/holobuilder) reads Free Chats and visits Park areas.

## Changelog

### 1.4.1

- Added **Copy import link** for HoshiDori. Open the link to review and apply your inventory without importing the file.
- Changed how the Free Chat scan checks that the game is closed on Windows, to fix “Cannot check whether hololive Dreams is closed on this computer.” If the check still fails, the message now includes the reason.

### 1.4.0

- Added [all-area Free Chat exports](#free-chats-for-holodoribest) for holodori.best. Turn on **Export Free Chats in all areas** or use `--free-chats` to save a separate `<user id>.free-chats.hdbest` profile.
- Added separate disclaimers for standard and all-area exports. The progress log now shows the setup checks, each area visit and the return to your starting area.
- All-area scans combine known read progress across exports. If a scan is incomplete, the exporter leaves the previous profile in place.
- Added a [sidebar update notice](#updates) that opens the latest GitHub release.
- Fixed HoshiDori 2.0 imports for inventories with an upgrade bonus by using format version 6 when the bonus is present.
- Capped the HoshiDori memory bonus at 20% (170 memories).
- Added six cards to the HoshiDori list, bringing it to 219. The new cards feature Yukihana Lamy, Hakui Koyori, Hakos Baelz, Ichijou Ririka, Omaru Polka and Oozora Subaru.

### 1.3.0
- New hidden **holoworks tracker**: click the App Icon (Kobo Kanaeru) in the top left to switch to it. It saves a spreadsheet of the Green Cubes each holomem's Holoworks achievement still has to give. See [Holoworks tracker](#holoworks-tracker-hidden).

### 1.2.2
- The app remembers your **Export for** switches (holodori.best and HoshiDori) for next time.
- HoshiDori export is off by default the first time you open the app.
- Minor visual tweaks.

### 1.2.1 (bug fix)
- **Fixed:** exporting without **Import HoshiDori Inventory** reset your HoshiDori defaults (oshi, ranks and materials). Defaults are now only written when you import your HoshiDori inventory.
- Cards newer than the exporter are marked not owned when you use **Import HoshiDori Inventory**.
- When HoshiDori adds the upgrade bonus to its exports, it's carried over from your imported HoshiDori inventory automatically.

### 1.2.0
- Made minor visual tweaks/adjustments.
- Added the two new holoboard nodes (including the new top Leader node) and the new Red Star Cubes to the HoshiDori export.
- The HoshiDori inventory file now includes your memory bonus, worked out from the memories (posters) you have collected. It uses HoshiDori's current file layout.
- **Fixed:** cards newer than the exporter no longer show as owned in HoshiDori.
- **Fixed:** importing your current HoshiDori inventory works with HoshiDori's newer export files (custom cards, preset and defaults were being left out).

### 1.1.2
- **Steam on Linux and macOS:** the game's sign-in is now found automatically on Linux (Steam / Proton, including
  extra Steam library drives) and on macOS (CrossOver, Whisky or plain Wine).
- **Pick the game data folder:** if it's somewhere else, choose it with **Change…** in the app, or pass `--steam-folder`.
- **Remembers your settings:** region, save-to folder and game data folder are kept for next time (never your sign-in).
- **`mitm` can make HoshiDori files** (`--set hoshidori=true`). Ranks are added once you open your profile screen in the game.
- The Steam step now says it exports the account you last signed in with.
- A rejected transfer ID/password now says what to check, instead of `AccountMigration/Migrate failed (grpc-status=3)`.
- **Fixed:** the window could be resized smaller than its content, cutting off the bottom; text now wraps to fit.
- **Fixed:** toggles and sign-in icons looked blurry or clipped on macOS; they're now drawn sharp and centered.
- Tweaked interface colors and adjusted text descriptions for clarity. The title bar now blends into the app on macOS and Windows 11 (dark on Windows 10).

### 1.1.1 (bug fix)
- **Fixed:** cards below their level cap were exported with the wrong level (often their max level) and a
  "couldn't be read exactly" warning. Levels are now worked out exactly from card EXP for every card.

### 1.1.0
- HoshiDori export: inventory (cards with bloom and level, holomem ranks, cubes/hexas) and a holoboards file.
- "Import current settings" keeps your HoshiDori custom cards and presets.
- Card list and holoboard node costs built in, so no extra web requests.
- Redesigned app.

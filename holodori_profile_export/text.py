from __future__ import annotations

APP_HELP = "Export your hololive Dreams account to a .hdbest profile for holodori.best"
OPT_SOURCE = "Account source"
OPT_REGION = "Account region (us, as, jp)."
OPT_OUT = "Output folder for the .hdbest."
OPT_MIGRATION_ID = "In-game transfer id (link ID)."
OPT_PASSWORD = "In-game transfer password."
OPT_CREDENTIAL = "The raw account credential."
OPT_YES = "Skip confirmations."
OPT_JSON = "Output JSON."
OPT_QUIET = "Errors only."
OPT_VERSION = "Show version."

ASK_REGION = "Region"
ASK_TRANSFER_ID = "Transfer id (link ID)"
ASK_TRANSFER_PASSWORD = "Transfer password"
ASK_CREDENTIAL = "Credential"
CONFIRM_TRANSFER = (
    "This logs the game out on your device (you can log back in). Continue?"
)

STATUS_STEAM_LOGIN = "Logging in with the cached credential ..."
STATUS_TRANSFER_VALIDATE = "Checking the transfer id and password ..."
STATUS_TRANSFER_ACCOUNT = "Account: {name} (lv {level})"
STATUS_TRANSFER_LOAD = "Downloading account data ..."
STATUS_CREDENTIAL_LOGIN = "Logging in ..."

RESULT_TITLE = "Exported"
ROW_ACCOUNT = "Account"
ROW_PUBLIC_ID = "Public ID"
ROW_REGION = "Region"
ROW_CARDS = "Cards"
ROW_SONGS = "Songs"
ROW_HOLOMEMS = "Holomems"
RESULT_DONE = "saved {dest}"
TRANSFER_NOTE = "Log back in by restarting the game on your real device."
UPLOAD_HINT = "Upload the .hdbest on holodori.best."

ERR_PREFIX = "error:"
ERR_UNEXPECTED = "unexpected error:"
ERR_ABORTED = "aborted"
ERR_NEED = "missing {flag}."
ERR_TRANSFER_REJECTED = "transfer id or password is wrong."
ERR_NO_USER_DATA = "the server sent back no account data, so nothing was saved."
ERR_OLD_ASSET_TOOLS = (
    "holodori-asset-tools {version} is too old (need {need} or newer). "
    "Run: pip install -U -r requirements.txt"
)
ERR_BAD_LINK_ID = "transfer id must be 8 characters."
ERR_BAD_PASSWORD = "transfer password must be 8-16 characters."
ERR_SCHEMA_DOWNLOAD = "couldn't download the proto schema: {error}"
ERR_SCHEMA_FIELD = (
    "the game's proto schema has no {message}.{field}; this tool is out of date."
)
ERR_STEAM_NO_FOLDER = "game data folder not found at {root}. Launch hololive Dreams on this PC and log in first."
ERR_STEAM_NO_FILE = (
    "no account credential (DC*) file in {root}. Launch the game and log in first."
)
ERR_STEAM_EMPTY = "credential file {name} is empty."
ERR_APP_OUTDATED = (
    "the game updated and this tool is out of date. Waiting a few hours is usually enough for it "
    "to update automatically."
)
ERR_UNAUTHENTICATED = "login rejected."
ERR_TRANSFER_REJECTED = (
    "The game didn't accept this transfer ID and password. Check them for typos (the password is "
    "case-sensitive), make sure the region matches your account, and if you've issued a new "
    "transfer password in the game since, use the newest one."
)
ERR_CALL_FAILED = "{method} failed (http={status} grpc-status={gs})."

MITM_INSTRUCTIONS = (
    "Run the mitmproxy addon and route the game client through it:\n"
    "    pip install mitmproxy\n"
    "    mitmdump -s holodori_profile_export/sources/mitm.py --set hdbest_out=.\n"
    "Add --set hoshidori=true to also write the HoshiDori files (and --set hoshidori_base=FILE to "
    "keep custom cards).\n"
    "Then launch/relaunch the game (proxied, mitm CA trusted). The addon writes the files when "
    "it sees the home-screen snapshot. For holomem ranks in the HoshiDori file, open your profile "
    "screen in the game."
)
MITM_CAPTURED = "[mitm] captured {cards} cards, {songs} songs -> {dest}"
MITM_DECODE_FAILED = "[mitm] decode failed on {path}: {error}"
MITM_OUT_OPTION = "directory to write the .hdbest (and HoshiDori files) into"
MITM_HSDR_OPTION = "also write the HoshiDori inventory and holoboards files"
MITM_HSDR_BASE_OPTION = "HoshiDori settings file to build on (keeps custom cards)"
MITM_NO_HDBEST_OPTION = "skip the .hdbest (only with hoshidori=true)"
MITM_HSDR_CAPTURED = "[mitm] HoshiDori inventory -> {dest} ({ranks} ranks)"
MITM_HSDR_BOARDS = "[mitm] HoshiDori holoboards -> {dest}"
MITM_HSDR_WARN = "[mitm] note: {warning}"
MITM_HSDR_NO_RANKS = (
    "[mitm] note: holomem ranks aren't in the home-screen data, so they're left out for now. "
    "Open your profile screen in the game and the HoshiDori inventory file will be rewritten with them."
)
MITM_HSDR_RANKS_ADDED = "[mitm] read {ranks} holomem ranks from your profile screen; rewrote {dest}"

GUI_TITLE = "holodori exporter"
GUI_BTN_NEXT = "Next"
GUI_BTN_BACK = "Back"
GUI_BTN_START = "Start"
GUI_BTN_CLOSE = "Close"
GUI_BTN_BROWSE = "Browse"
GUI_LABEL_WHEREFROM = "Where from"
GUI_LABEL_REGION = "Region"
GUI_LABEL_SAVETO = "Save to"
GUI_SRC_STEAM = "Steam (PC)"
GUI_SRC_TRANSFER = "Transfer code"
GUI_SRC_CREDENTIAL = "Credential"

GUI_STEP1_TITLE = "Import your game data"
GUI_STEP1_SUB = "Export your account to a .hdbest profile for holodori.best."
GUI_HINT_STEAM = (
    "Loads your game account from the Steam version of the game (Windows, or Linux via Proton). You must have "
    "logged in on the Steam version of the game for this to work."
)
GUI_HINT_TRANSFER = (
    "Log in with your account transfer id (link id) and password. This will temporarily log the "
    "game out on your device; you can log back in by restarting the game."
)
GUI_HINT_CREDENTIAL = "Advanced: log in with a raw account credential you already have."

GUI_STEAM_TITLE = "Steam import"
GUI_STEAM_SUB = "Downloads into {out}"
GUI_CRED_TITLE = "Credential"
GUI_CRED_SUB = "Advanced. Paste a raw account credential you already have."
GUI_CRED_FIELD = "Credential"
GUI_TRANSFER_TITLE = "Transfer code"
GUI_TRANSFER_SUB = "Enter the data-transfer credentials from the game."
GUI_TRANSFER_WARN = "This temporarily logs the game out on your device; log back in by restarting the game."
GUI_TRANSFER_FIELD_ID = "Transfer id (link id)"
GUI_TRANSFER_FIELD_PW = "Transfer password"

GUI_WORKING_TITLE = "Working ..."
GUI_WORKING_SUB = "Talking to the game servers ..."
GUI_DONE_TITLE = "Done"
GUI_DONE_SUB = "Saved to {dest}"
GUI_DONE_TRANSFER_NOTE = "Log back in by restarting the game on your device."
GUI_DONE_UPLOAD = "Upload the .hdbest on holodori.best."
GUI_ERROR_TITLE = "Something went wrong"

# HoshiDori (hsdr) inventory export
OPT_HOSHIDORI = "Also write a HoshiDori inventory file (<id>.hoshidori.json) for HoshiDori -> Inventory -> Import JSON."
OPT_STEAM_FOLDER = "Steam: folder the game saves its sign-in in (the hololive-Dreams folder). Found automatically on Windows and for Steam/Proton on Linux."
OPT_HOSHIDORI_BASE = "Optional: an existing HoshiDori 'Export JSON' file to keep your settings (defaults, custom cards) from."
HSDR_STATUS_RANKS = "Reading holomem ranks ..."
HSDR_WARN_RANKS_FAILED = "couldn't read holomem ranks ({error}); they are left out of the HoshiDori file."
HSDR_WARN_NO_RANKS = "Holomem ranks were not available, so the file keeps the ranks from your base file (or none)."
HSDR_WARN_NO_CARD_LIST = "Only your owned cards are listed (the full card list couldn't be loaded); import may treat missing cards by HoshiDori's defaults."
HSDR_WARN_NO_SPENT_BASE = "Board costs couldn't be loaded, so cubes/hexas were copied unchanged from your base file."
HSDR_WARN_UNKNOWN_CARDS = "{n} card(s) aren't in HoshiDori yet, so they were left out (HoshiDori rejects files with cards it doesn't know)."
HSDR_WARN_UNKNOWN_HOLOMEMS = "{n} holomem(s) aren't in HoshiDori yet, so their ranks were left out."
HSDR_WARN_UNKNOWN_NODES = "{n} holoboard node(s) are newer than this exporter, so their cubes/hexas aren't counted. Update the exporter to include them."
HSDR_WARN_NEW_NODES = (
    "{n} unlocked holoboard node(s) left out of the HoshiDori holoboards file, since HoshiDori doesn't "
    "support the newest nodes yet. The cubes and hexas they cost are still counted. Once it does, use "
    "Import HoshiDori Inventory and they'll be included."
)
HSDR_WARN_STAR_CUBES = (
    "{n} Red Star Cube(s) left out of the HoshiDori file, since HoshiDori doesn't support them yet. "
    "Once it does, use Import HoshiDori Inventory and they'll be included."
)
HSDR_WARN_NO_SPENT ="Board costs couldn't be loaded, so cubes/hexas only include what you hold in-game, not what your boards have spent."
HSDR_ERR_NO_DATA = "no account data was downloaded, so the HoshiDori file can't be made."
HSDR_RESULT = "HoshiDori file: {dest}  ({owned}/{total} cards owned, {ranks} ranks)"
HSDR_RESULT_MATS = "cubes/hexas = boards spent + held in game: {mats}"
HSDR_UNCERTAIN = "{n} card(s) have more EXP than this exporter's level table covers (a new level cap?), so their level couldn't be read exactly; set these in HoshiDori: {cards}"
HSDR_IMPORT_HINT = "In HoshiDori, go to Inventory and click 'Import JSON' and pick the .hoshidori.json file."
GUI_HSDR_CHECK = "Also make a HoshiDori inventory file"
GUI_HSDR_DONE = "HoshiDori file saved to {dest}\n{owned}/{total} cards owned, {ranks} holomem ranks.\nIn HoshiDori, go to Inventory and click 'Import JSON' and pick this file."

# redesigned window
UI_APP_NAME = "holodori exporter"
UI_APP_TAGLINE = "Your hololive Dreams account, ready for holodori.best and HoshiDori."
# Game and site versions this exporter was last checked against (shown in the sidebar footer).
UI_LAST_UPDATED = "Last updated:\nv1.3.1 hololive Dreams\nv5.12.0 holodori.best\nv2.0.0-beta.2 HoshiDori"
UI_UPDATE_AVAILABLE = "new version available"
UI_PRIVACY = "Runs entirely on this device. Your sign-in details stay here."
UI_STEP_METHOD = "Sign-in method"
UI_STEP_ACCOUNT = "Account"
UI_STEP_EXPORT = "Export"
UI_S1_TITLE = "Export your account"
UI_S1_SUB = "Pick how to sign in, where to save, and which apps to export for."
UI_LABEL_METHOD = "Sign in with"
UI_LABEL_REGION = "Region"
UI_LABEL_SAVETO = "Save to"
UI_SRC_STEAM = "Steam on this PC"
UI_SRC_STEAM_DESC = "Uses the account you last signed in with on the Steam version of hololive Dreams."
UI_SRC_TRANSFER = "Transfer ID & password"
UI_SRC_TRANSFER_DESC = "Works for accounts on any device using the in-game transfer ID."
UI_SRC_CREDENTIAL = "Account credential"
UI_SRC_CREDENTIAL_DESC = "Advanced: paste a raw account credential you already have."
UI_HSDR_TITLE = "HoshiDori inventory file"
UI_HSDR_DESC = "Also save cards, holomem ranks and cubes/hexas for HoshiDori (Inventory → Import JSON)."
UI_HSDR_BASE_BTN = "Import HoshiDori Inventory"
UI_HSDR_BASE_NONE = "Keeps your custom cards and presets."
UI_HSDR_BASE_SET = "Using your current inventory from {name}"
UI_HSDR_OFF = "Only the .hdbest will be saved."
UI_BTN_CONTINUE = "Continue"
UI_BTN_START = "Start export"
UI_BTN_OPEN_FOLDER = "Open folder"
UI_BTN_AGAIN = "Export again"
UI_BTN_START_OVER = "Start over"
UI_SHOW = "Show"
UI_STEAM_TITLE = "Steam on this PC"
UI_STEAM_SUB = "Ready when you are."
UI_STEAM_NOTE = "This exports the account you last signed in with on the Steam version of hololive Dreams. To export a different account, sign in with it in the game first, then come back."
UI_STEAM_FOLDER = "Game data folder"
UI_STEAM_FOLDER_BTN = "Change…"
UI_STEAM_FOLDER_MISSING = "Not found. If the game is installed somewhere else (e.g. Steam on Linux via Proton), pick its folder."
UI_STEAM_FOLDER_HINT = "The folder named hololive-Dreams (inside AppData/LocalLow/QualiArts, Inc_) that the game saves your sign-in in."
UI_CRED_TITLE = "Account credential"
UI_CRED_SUB = "Advanced. Paste the raw credential below — never share it with anyone."
UI_CRED_PLACEHOLDER = "Paste credential"
UI_CRED_EMPTY = "Paste your credential first."
UI_TRANSFER_TITLE = "Transfer ID & password"
UI_TRANSFER_SUB = "Find these in the game under data transfer."
UI_SUM_REGION = "Region"
UI_SUM_SAVETO = "Save to"
UI_SUM_FILES = "Files"
UI_WORKING_TITLE = "Exporting…"
UI_WORKING_SUB = "Talking to the game servers. This usually takes under a minute."
UI_STATUS_START = "Starting…"
UI_DONE_TITLE = "All done"
UI_DONE_SUB = "Your files are ready."
UI_DONE_HDB_HINT = "On holodori.best, go to My Game Data → Profiles and click Upload Profile, or Update Current Profile."
UI_DONE_HSDR_HINT = "In HoshiDori, go to Inventory and click Import JSON, then pick this file."
UI_BTN_COPY_LINK = "Copy import link"
UI_BTN_LINK_COPIED = "Link copied ✓"
UI_LINK_COPIED = "Select your profile in HoshiDori, then open the link in that browser to review the changes. Anyone with the link can see your inventory, so keep it private."
UI_LINK_FAILED = "Couldn't make the link ({error}). Use the file with Import JSON instead."
HSDR_ERR_LINK_TOO_LONG = "your inventory is too big for a link"
UI_ERROR_TITLE = "Something went wrong"
UI_ERROR_SUB = "Check the message below before trying again."

OPT_NO_HDBEST = "Don't write the .hdbest (use with --hoshidori to only make the HoshiDori file)."
ERR_NOTHING_TO_EXPORT = "nothing to export: --no-hdbest needs --hoshidori."
UI_LABEL_EXPORT_FOR = "Export for"
UI_TGT_HDB = "holodori.best"
UI_TGT_HDB_DESC = "Full profile: cards, holomem ranks and their holoboards, songs, memories (posters), Dream Rank, story progress and treasures.\nUpload under My Game Data → Profiles."
UI_TGT_HSDR = "HoshiDori"
UI_TGT_HSDR_DESC = "Two files: inventory (cards, holomem ranks, cubes and hexas, memory bonus) and holoboards. Import each with Import JSON."
UI_ERR_PICK_ONE = "Turn on at least one app to export for."
UI_HSDR_OFF_SHORT = "Turn on HoshiDori to make the inventory file."

UI_SIGNOUT_NOTE = "Close hololive Dreams first. Exporting signs in to the game's servers, which signs the game out wherever it's open. Just reopen it afterwards."
UI_DONE_SIGNOUT = "If hololive Dreams was open, it has been signed out. Reopen it to sign back in."
UI_REGION_HINT = "The server your account is on. Picking the wrong server fails to sign in."
CONFIRM_SIGNOUT = "Exporting signs the game out wherever it's open (reopen it afterwards). Continue?"
SIGNOUT_NOTE = "If the game was open, it was signed out. Reopen it to sign back in."
UI_NAV_SECTION = "EXPORT"
UI_EYEBROW = "Step {n} of {total} \u00b7 {name}"
UI_DONE_BOARDS_HINT = "In HoshiDori, go to Holoboard, open the profile menu (⋯) and click Import JSON. It's added as a new profile; nothing is overwritten."
HSDR_RESULT_BOARDS = "HoshiDori holoboards: {dest}  ({holomems} boards, {nodes} nodes; import on the Holoboard page, added as a new profile)"

# Holoworks tracker (hidden mode: click the picture in the sidebar). Same names as the UI_/GUI_
# strings above with HW_ in front; anything without a HW_ version is shared with the exporter.
HW_TITLE = "holoworks tracker"
HW_APP_NAME = "holoworks tracker"
HW_APP_TAGLINE = "See how many Green Cubes your holomems' Holoworks achievements still have to give."
HW_LAST_UPDATED = "Last updated:\nv1.3.1 hololive Dreams"
HW_NAV_SECTION = "TRACKER"
HW_STEP_SHEET = "Spreadsheet"
HW_S1_TITLE = "Track your Holoworks Green Cubes"
HW_S1_SUB = "Pick how to sign in and where to save the spreadsheet."
HW_STEAM_NOTE = "This reads the account you last signed in with on the Steam version of hololive Dreams. To track a different account, sign in with it in the game first, then come back."
HW_BTN_START = "Make spreadsheet"
HW_BTN_AGAIN = "Make another"
HW_WORKING_TITLE = "Reading your account…"
HW_STATUS_SHEET = "Writing the spreadsheet…"
HW_DONE_SUB = "Your spreadsheet is ready."
HW_DONE_SHEET_HINT = "{left:,} Green Cubes left to earn across {members} holomems. Open it in Excel, Google Sheets or Numbers."
HW_DONE_MAXED = "{n} holomem(s) have every Holoworks tier done."
HW_DONE_UNKNOWN = "{n} holomem(s) in your account are newer than this app, so they aren't in the spreadsheet. Update the app to include them."

OPT_FREE_CHATS = "Visit all Free Chat areas and return for a .hdbest export. Keep the game closed."
CHAT_WARNING = (
    "Do not log in to hololive Dreams on any device until the export finishes. "
    "The exporter can’t block another login. Logging in can interrupt the scan "
    "and leave your character in another area."
)
CURRENT_AREA_WARNING = (
    "This file includes Free Chats only from the area where you last logged in. "
    "Updating your holodori.best profile with it will reset Free Chats in all other areas to incomplete."
)
UI_CURRENT_AREA_TITLE = "Free Chats from your last area only"
UI_CURRENT_AREA_SUB = "The standard .hdbest export uses your last location in the Park."
UI_CURRENT_AREA_NOTICES = (
    ("What changes on holodori.best",
     "The reset happens when you update a profile with this file. Your progress in the game stays the same."),
    ("How to include other areas",
     "Go back to the sign-in method screen and turn on “Export Free Chats in all areas”. "
     "That scan visits the other areas and saves a separate .free-chats.hdbest file."),
)
UI_CURRENT_AREA_DONE = "Free Chats cover your last area only."
UI_CHAT_STEP = "Disclaimer"
UI_CHAT_TOGGLE = "Export Free Chats in all areas"
UI_CHAT_TITLE = "Before you export Free Chats"
UI_CHAT_SUB = "This scan signs in and temporarily moves your character around the Park."
UI_CHAT_NOTICES = (
    ("Account risk",
     "This is an unofficial tool. Automated activity may put your account at risk of restrictions. "
     "Only continue if you accept that risk."),
    ("What changes in the game",
     "The scan repeats the home login and visits each Free Chat area. This updates your login time "
     "and can change which chats appear. It never marks chats as read."),
    ("When the scan can run",
     "Open the game once today, then close it. The exporter checks for quest conflicts and avoids "
     "the last 10 minutes before reset. Requests run about five seconds apart."),
    ("Returning to your starting area",
     "The exporter tries to move you back and checks your location, even after an error. A lost connection "
     "or forced quit can prevent this. If a scan is incomplete, check your location in the game before retrying. "
     "Your previous profile stays intact."),
)
UI_CHAT_HIDE = "Don’t show this again"
UI_CHAT_WORKING = "Checking Free Chats across the Park. This can take a minute or more."
UI_CHAT_NO_LOGIN = (
    "Do not log in to hololive Dreams on any device until the export finishes. "
    "Logging in now could prevent your character from returning to the starting area."
)
UI_CHAT_DONE = "Free Chats included. Your starting area was verified."

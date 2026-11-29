"""How many Green Cubes each holomem's "complete Holowork N times" achievement still has to give,
written as an .xlsx. Tiers you've reached count as collected, since achievements are usually
claimed right away."""
from __future__ import annotations

import re
from pathlib import Path

# (count needed, Green Cubes) for every tier of the per-holomem Holoworks achievement
GREEN_TIERS = [(1, 20), (5, 20), (10, 20), (30, 30), (50, 30), (100, 30), (200, 40), (300, 40), (400, 40)]

# Same order as the in-game holomem list
CHARACTERS = [
    ("chr-00001", "Tokino Sora", "Gen 0", "6878FF"),
    ("chr-00002", "Robocosan", "Gen 0", "FF6187"),
    ("chr-00013", "AZKi", "Gen 0", "F081A3"),
    ("chr-00015", "Sakura Miko", "Gen 0", "FF909E"),
    ("chr-00018", "Hoshimachi Suisei", "Gen 0", "75C0FF"),
    ("chr-00004", "Aki Rosenthal", "Gen 1", "ABE64D"),
    ("chr-00005", "Akai Haato", "Gen 1", "E5395B"),
    ("chr-00006", "Shirakami Fubuki", "Gen 1", "93D5F2"),
    ("chr-00007", "Natsuiro Matsuri", "Gen 1", "FFCB30"),
    ("chr-00010", "Nakiri Ayame", "Gen 2", "DD305B"),
    ("chr-00011", "Yuzuki Choco", "Gen 2", "FF5487"),
    ("chr-00012", "Oozora Subaru", "Gen 2", "E5CE00"),
    ("chr-00014", "Ookami Mio", "GAMERS", "DB3131"),
    ("chr-00016", "Nekomata Okayu", "GAMERS", "D866ED"),
    ("chr-00017", "Inugami Korone", "GAMERS", "FFCD28"),
    ("chr-00019", "Usada Pekora", "Gen 3", "57A9FF"),
    ("chr-00021", "Shiranui Flare", "Gen 3", "FFAB2D"),
    ("chr-00022", "Shirogane Noel", "Gen 3", "A5B5B7"),
    ("chr-00023", "Houshou Marine", "Gen 3", "C2153B"),
    ("chr-00026", "Tsunomaki Watame", "Gen 4", "E2D065"),
    ("chr-00027", "Tokoyami Towa", "Gen 4", "B77FFF"),
    ("chr-00028", "Himemori Luna", "Gen 4", "FF93D0"),
    ("chr-00030", "Yukihana Lamy", "Gen 5", "49AAFF"),
    ("chr-00031", "Momosuzu Nene", "Gen 5", "FFC633"),
    ("chr-00032", "Shishiro Botan", "Gen 5", "757575"),
    ("chr-00034", "Omaru Polka", "Gen 5", "ED0043"),
    ("chr-00035", "La+ Darknesss", "holoX", "9464D2"),
    ("chr-00036", "Takane Lui", "holoX", "831550"),
    ("chr-00037", "Hakui Koyori", "holoX", "FF95C8"),
    ("chr-00039", "Kazama Iroha", "holoX", "5ECFC8"),
    ("chr-03001", "Ayunda Risu", "ID Gen 1", "FFAAAA"),
    ("chr-03002", "Moona Hoshinova", "ID Gen 1", "AA83FF"),
    ("chr-03003", "Airani Iofifteen", "ID Gen 1", "9CDF36"),
    ("chr-03004", "Kureiji Ollie", "ID Gen 2", "C40041"),
    ("chr-03005", "Anya Melfissa", "ID Gen 2", "F3BF41"),
    ("chr-03006", "Pavolia Reine", "ID Gen 2", "004DC2"),
    ("chr-03007", "Vestia Zeta", "ID Gen 3", "9290A1"),
    ("chr-03008", "Kaela Kovalskia", "ID Gen 3", "FC4045"),
    ("chr-03009", "Kobo Kanaeru", "ID Gen 3", "50CFE1"),
    ("chr-04001", "Mori Calliope", "Myth", "E01C61"),
    ("chr-04002", "Takanashi Kiara", "Myth", "FF792E"),
    ("chr-04003", "Ninomae Ina'nis", "Myth", "5D4E83"),
    ("chr-04007", "IRyS", "Promise", "DF185D"),
    ("chr-04010", "Ouro Kronii", "Promise", "2221AA"),
    ("chr-04012", "Hakos Baelz", "Promise", "EE2222"),
    ("chr-04013", "Shiori Novella", "Advent", "C288F7"),
    ("chr-04014", "Koseki Bijou", "Advent", "8674FF"),
    ("chr-04015", "Nerissa Ravencroft", "Advent", "3950EE"),
    ("chr-04016", "Fuwawa Abyssgard", "Advent", "80C2F8"),
    ("chr-04017", "Mococo Abyssgard", "Advent", "F79BC2"),
    ("chr-06002", "Otonose Kanade", "ReGLOSS", "FFD380"),
    ("chr-06003", "Ichijou Ririka", "ReGLOSS", "FF77A9"),
    ("chr-06004", "Juufuutei Raden", "ReGLOSS", "357B6C"),
    ("chr-06005", "Todoroki Hajime", "ReGLOSS", "A4AAFF"),
]

MISSION_FMT = "mission-achievement-{}-increment_work_finish_count"


def _varints(values) -> list[int]:
    """Repeated numbers can arrive one by one or packed together in bytes."""
    out = []
    for v in values:
        if isinstance(v, int):
            out.append(v)
        elif isinstance(v, (bytes, bytearray)):
            n = shift = 0
            for b in v:
                n |= (b & 0x7F) << shift
                shift += 7
                if not b & 0x80:
                    out.append(n)
                    n = shift = 0
    return out


def progress_from_userdata(ud) -> dict[str, tuple[int, list[int]]]:
    """UserData -> {mission_id: (progress, claimed thresholds)}."""
    from . import proto, schema
    f_id = schema.field("UserMission", "mission_id")
    f_prog = schema.field("UserMission", "progress")
    f_recv = schema.field("UserMission", "reward_received_thresholds")
    out = {}
    for raw in proto.get_list(ud, schema.field("UserData", "user_mission_list")):
        m = proto.decode(raw)
        out[proto.get_str(m, f_id)] = (proto.get_int(m, f_prog) or 0, _varints(proto.get_list(m, f_recv)))
    return out


def progress_from_text(path: str | Path) -> dict[str, tuple[int, list[int]]]:
    """missions.txt (mission_id <tab> progress <tab> claimed,thresholds) -> same shape."""
    out = {}
    for line in Path(path).read_text(encoding="utf-8").splitlines()[1:]:
        parts = line.split("\t")
        if len(parts) >= 2:
            claimed = [int(x) for x in parts[2].split(",") if x] if len(parts) > 2 else []
            out[parts[0]] = (int(parts[1]), claimed)
    return out


MISSION_RE = re.compile(r"^mission-achievement-(chr-\d+)-increment_work_finish_count$")


def holowork_rows(missions: dict[str, tuple[int, list[int]]]) -> tuple[list[dict], list[str]]:
    """-> (one row per holomem in CHARACTERS, ids of holomems in the account this tracker doesn't know)."""
    rows = []
    for cid, name, group, color in CHARACTERS:
        count, _ = missions.get(MISSION_FMT.format(cid), (0, []))
        rows.append({"id": cid, "name": name, "group": group, "color": color, "count": count})
    known = {c[0] for c in CHARACTERS}
    unknown = sorted({m.group(1) for k in missions if (m := MISSION_RE.match(k))} - known)
    return rows, unknown


def greens_left(count: int) -> int:
    return sum(g for need, g in GREEN_TIERS if need > count)


def write_xlsx(rows: list[dict], path: str | Path, subtitle: str = "") -> Path:
    from openpyxl import Workbook
    from openpyxl.formatting.rule import DataBarRule, FormulaRule
    from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
    from openpyxl.utils import get_column_letter
    from openpyxl.worksheet.page import PageMargins

    FONT = "Calibri"
    # all white: no fills, just text and a few light lines
    INK, MUTED, FAINT = "1F2933", "6B7785", "9AA4B2"
    HEAD_TX, RULE, HAIR = "1F2933", "D5DAE1", "EEF0F3"
    GREEN = "1E7A46"
    # the two cube columns are lightly tinted green (a bit stronger on the header and total)
    GREEN_HEAD, GREEN_ROW = "E3F6E8", "F0FAF2"
    CUBES = ("next_cubes", "avail")
    BLUE = "2F6BD8"

    def font(size=11, color=INK, bold=False):
        return Font(name=FONT, size=size, color=color, bold=bold)

    def fill(color):
        return PatternFill("solid", fgColor=color)

    counts = "{" + ",".join(str(n) for n, _ in GREEN_TIERS) + "}"
    greens = "{" + ",".join(str(g) for _, g in GREEN_TIERS) + "}"
    top = GREEN_TIERS[-1][0]

    wb = Workbook()
    ws = wb.active
    ws.title = "Holoworks"
    ws.sheet_view.showGridLines = False
    ws.sheet_view.zoomScale = 100

    # (key, width, header, align). The first and last columns are empty page margins. "strip" is
    # a narrow column in each holomem's color, between Generation and Holomem so it's inside the
    # sortable table and moves with its row.
    W = 13.57  # = 100 pixels: room for the header text plus the sort button
    layout = [
        ("margin_l", 3, None, None),
        ("gen", W, "Generation", "left"),
        ("strip", 1, "", "center"),
        ("name", 19.29, "Holomem", "left"),  # 140 pixels
        ("count", W, "Holoworks", "center"),
        ("left", W, "Remaining", "center"),
        ("cur", W, "Current Tier", "center"),
        ("until", W, "Until Next", "center"),
        ("next", W, "Next Tier", "center"),
        ("next_cubes", W, "Next Cubes", "center"),
        ("avail", W, "Cubes Left", "center"),
        ("margin_r", 3, None, None),
    ]
    L = {key: get_column_letter(n + 1) for n, (key, *_rest) in enumerate(layout)}  # key -> letter
    info = {key: (w, head, align) for key, w, head, align in layout}
    for key, w, _, _ in layout:
        ws.column_dimensions[L[key]].width = w
    table = [key for key, _, head, _ in layout if head is not None]
    numeric = {"count", "cur", "until", "next", "next_cubes", "left", "avail"}

    def align_of(key):
        _, _, align = info[key]
        return Alignment(horizontal=align, vertical="center", indent=1 if key == "name" else 0)

    # a compact title block: small spacer, title, subtitle, small spacer
    ws.row_dimensions[1].height = 6
    ws[f"{L['gen']}2"] = " Holoworks Green Cubes"  # leading spaces line it up with the table text
    ws[f"{L['gen']}2"].font = font(14, bold=True)
    ws[f"{L['gen']}2"].alignment = Alignment(vertical="bottom")
    ws.row_dimensions[2].height = 20
    ws[f"{L['gen']}3"] = "  " + (subtitle or "Green Cubes left from each holomem's Holoworks achievement")
    ws[f"{L['gen']}3"].font = font(9, MUTED)
    ws[f"{L['gen']}3"].alignment = Alignment(vertical="top")
    ws.row_dimensions[3].height = 14
    ws.row_dimensions[4].height = 6

    H = 5
    ws.row_dimensions[H].height = 24
    for key in table:
        cell = ws[f"{L[key]}{H}"]
        cell.value = ("  " + info[key][1]) if key in ("gen", "name") else (info[key][1] or None)
        green = key in ("next_cubes", "avail")
        cell.font = font(10, GREEN if green else HEAD_TX, bold=True)
        if key in CUBES:
            cell.fill = fill(GREEN_HEAD)
        cell.alignment = align_of(key)
        cell.border = Border(bottom=Side(style="medium", color=RULE))

    first = H + 1
    group_order: dict[str, int] = {}
    for row in rows:
        group_order.setdefault(row["group"], len(group_order) + 1)
    hair = Border(bottom=Side(style="thin", color=HAIR))
    c = L  # short names for the formulas below
    for n, row in enumerate(rows):
        r = first + n
        ws.row_dimensions[r].height = 22
        cnt = f"{c['count']}{r}"
        nxt = f"{c['next']}{r}"
        reached = f"SUMPRODUCT(--({counts}<={cnt}))"  # how many tiers are done
        # Generation is stored as a number (its place in the in-game order, plus the holomem's
        # place within it) and shown as its name, so sorting by it keeps the in-game order instead
        # of sorting the names alphabetically.
        gen_cell = ws[f"{c['gen']}{r}"]
        gen_cell.value = group_order[row["group"]] + n / 1000
        gen_cell.number_format = '"  ' + row["group"].replace('"', "") + '"'
        ws[f"{c['name']}{r}"] = row["name"]
        ws[f"{c['name']}{r}"].number_format = '"  "@'  # shown with a little space after the color strip
        ws[cnt] = row["count"]
        # Current Tier: the count of the last tier reached ("–" before the first one)
        ws[f"{c['cur']}{r}"] = f'=IF({reached}=0,"–",INDEX({counts},1,{reached}))'
        # Until Next: Holoworks left to reach the next tier
        ws[f"{c['until']}{r}"] = f'=IF(ISNUMBER({nxt}),{nxt}-{cnt},"–")'
        # Next Tier: the count of the next tier ("Done" after the last one)
        ws[nxt] = f'=IF({cnt}>={top},"Done",INDEX({counts},1,{reached}+1))'
        # Next Cubes: Green Cubes the next tier gives
        ws[f"{c['next_cubes']}{r}"] = f'=IF({cnt}>={top},"–",INDEX({greens},1,{reached}+1))'
        # Remaining: Holoworks left until the last tier
        ws[f"{c['left']}{r}"] = f"=MAX(0,{top}-{cnt})"
        # Cubes Left: Green Cubes from every tier not reached yet
        ws[f"{c['avail']}{r}"] = f"=SUMPRODUCT(({counts}>{cnt})*{greens})"
        for key in table:
            cell = ws[f"{L[key]}{r}"]
            cell.border = hair
            cell.alignment = align_of(key)
            cell.font = font()
            if key in numeric:
                cell.number_format = "#,##0"
        ws[f"{c['gen']}{r}"].alignment = align_of("gen")
        ws[f"{c['strip']}{r}"].fill = fill(row["color"])
        ws[f"{c['gen']}{r}"].font = font(10, MUTED)
        ws[cnt].font = font(color=BLUE)  # from the account; edit it and the row updates
        ws[f"{c['next_cubes']}{r}"].font = font(color=GREEN)
        ws[f"{c['avail']}{r}"].font = font(color=GREEN, bold=True)
        for key in CUBES:
            ws[f"{c[key]}{r}"].fill = fill(GREEN_ROW)
    end = first + len(rows) - 1

    t = end + 1
    ws.row_dimensions[t].height = 22
    ws[f"{c['name']}{t}"] = "  Total"
    ws[f"{c['avail']}{t}"] = f"=SUM({c['avail']}{first}:{c['avail']}{end})"
    for key in table:
        cell = ws[f"{L[key]}{t}"]
        cell.border = Border(top=Side(style="medium", color=RULE))
        if key == "avail":  # only Cubes Left has a total, so only it stays green here
            cell.fill = fill(GREEN_HEAD)
        cell.font = font(color=GREEN if key == "avail" else INK, bold=True)
        cell.alignment = align_of(key)
        cell.number_format = "#,##0"

    notes = [
        "Blue Holoworks counts came from your account. Change one and its row updates.",
        "Green Cubes per tier: 1, 5, 10 → 20  ·  30, 50, 100 → 30  ·  200, 300, 400 → 40 (270 per holomem).",
    ]
    for k, note in enumerate(notes):
        ws[f"{c['gen']}{t + 1 + k}"] = "  " + note
        ws[f"{c['gen']}{t + 1 + k}"].font = font(9, FAINT)
        ws[f"{c['gen']}{t + 1 + k}"].alignment = Alignment(vertical="center")
        ws.row_dimensions[t + 1 + k].height = 15  # small notes right under the total

    ws.conditional_formatting.add(
        f"{c['count']}{first}:{c['count']}{end}",
        DataBarRule(start_type="num", start_value=0, end_type="num", end_value=top, color="CDEBD8"),
    )
    for key in ("left", "avail"):  # maxed out: Remaining and Cubes Left go gray
        ws.conditional_formatting.add(
            f"{c[key]}{first}:{c[key]}{end}",
            FormulaRule(formula=[f"${c['left']}{first}=0"], font=Font(name=FONT, color=FAINT)),
        )
    ws.conditional_formatting.add(  # "Done" in green
        f"{c['next']}{first}:{c['next']}{end}",
        FormulaRule(formula=[f'{c["next"]}{first}="Done"'], font=Font(name=FONT, color=GREEN)),
    )

    ws.freeze_panes = f"A{first}"
    ws.auto_filter.ref = f"{c['gen']}{H}:{c['avail']}{end}"  # sort/filter buttons on every header
    ws.page_setup.orientation = "landscape"
    ws.page_setup.fitToWidth, ws.page_setup.fitToHeight = 1, 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.page_margins = PageMargins(left=0.4, right=0.4, top=0.5, bottom=0.5)
    ws.print_title_rows = f"{H}:{H}"

    path = Path(path)
    wb.save(path)
    return path


def export(ud, out_dir: str | Path) -> dict:
    """Account data -> <public id>.holoworks.xlsx in out_dir. Returns what the done screen shows."""
    from . import proto, schema
    raw = proto.get(ud, schema.field("UserData", "user"))
    user = proto.decode(raw) if isinstance(raw, (bytes, bytearray)) else {}
    uid = (proto.get_str(user, schema.field("User", "public_user_id")) or "").strip() or "account"
    rows, unknown = holowork_rows(progress_from_userdata(ud))
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    dest = write_xlsx(rows, out / f"{uid}.holoworks.xlsx")
    return {
        "dest": str(dest),
        "left": sum(greens_left(r["count"]) for r in rows),
        "members": len(rows),
        "maxed": sum(1 for r in rows if greens_left(r["count"]) == 0),
        "unknown": unknown,
    }

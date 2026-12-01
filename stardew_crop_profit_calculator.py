
"""Accessible Stardew Valley 1.6 crop profit calculator."""
import csv
import json
import math
import traceback
from pathlib import Path

try:
    import wx
except ImportError:
    wx = None

DATA_FILE = Path(__file__).with_name("crops.json")
SEASONS = ["Spring", "Summer", "Fall", "Winter"]
LOCATIONS = ["Main farm", "Greenhouse", "Ginger Island"]
QUALITIES = ["Normal", "Silver", "Gold", "Iridium"]
FERTILIZERS = ["None", "Basic Fertilizer", "Quality Fertilizer", "Deluxe Fertilizer", "Speed-Gro", "Deluxe Speed-Gro", "Hyper Speed-Gro"]
PROCESSING = ["Raw crop", "Wine or Juice", "Pickles or Jelly"]

SEASON_LAST_DAY = 28
GROWTH_HORIZON_DAYS = 112
FRUIT_NAMES = {
    "Ancient Fruit", "Blueberry", "Cactus Fruit", "Coffee Bean", "Cranberries", "Grape",
    "Hot Pepper", "Pineapple", "Starfruit", "Sweet Gem Berry", "Tomato", "Powdermelon",
}

FERTILIZER_COSTS = {
    "None": 0,
    "Basic Fertilizer": 100,
    "Quality Fertilizer": 150,
    "Deluxe Fertilizer": 300,
    "Speed-Gro": 100,
    "Deluxe Speed-Gro": 150,
    "Hyper Speed-Gro": 200,
}


class CropDataError(Exception):
    pass


def log_error(exc, title="Error"):
    try:
        with Path(__file__).with_name("error.log").open("a", encoding="utf-8") as f:
            f.write(f"\n--- {title} ---\n")
            traceback.print_exception(type(exc), exc, exc.__traceback__, file=f)
    except Exception:
        pass


def _number(entry, field, name, integer=False, minimum=0):
    if field not in entry:
        raise CropDataError(f'Crop "{name}" is missing the "{field}" field.')

    value = entry[field]

    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise CropDataError(f'Crop "{name}" field "{field}" must be a finite number.')

    if integer and int(value) != value:
        raise CropDataError(f'Crop "{name}" field "{field}" must be a whole number.')

    if value < minimum:
        raise CropDataError(f'Crop "{name}" field "{field}" must be at least {minimum}.')

    return int(value) if integer else value


def load_crops(path=DATA_FILE):
    path = Path(path)

    try:
        with path.open("r", encoding="utf-8-sig") as f:
            data = json.load(f)

    except FileNotFoundError as e:
        raise CropDataError(f"Could not find the crop database: {path}") from e

    except UnicodeDecodeError as e:
        raise CropDataError(f"The crop database is not valid UTF-8: {path}") from e

    except json.JSONDecodeError as e:
        raise CropDataError(
            f"The crop database is not valid JSON "
            f"(line {e.lineno}, column {e.colno}): {e.msg}"
        ) from e

    except OSError as e:
        raise CropDataError(f"Could not read the crop database: {e}") from e

    if not isinstance(data, dict) or not isinstance(data.get("crops"), list) or not data["crops"]:
        raise CropDataError('crops.json must contain a non-empty "crops" list.')

    crops, seen = [], set()

    for raw in data["crops"]:
        if not isinstance(raw, dict):
            raise CropDataError("Every crop entry must be an object.")

        name = raw.get("name")

        if not isinstance(name, str) or not name.strip() or name.strip().casefold() in seen:
            raise CropDataError(f"Crop name is missing or duplicated: {name!r}")

        name = name.strip()
        seen.add(name.casefold())

        seasons = raw.get("seasons")

        if not isinstance(seasons, list) or not seasons or any(s not in SEASONS for s in seasons):
            raise CropDataError(f'Crop "{name}" needs valid seasons.')

        regrow = raw.get("regrowth_days")

        if regrow is not None:
            regrow = _number(raw, "regrowth_days", name, True, 1)

        location_seasons = raw.get("location_seasons", {})

        if not isinstance(location_seasons, dict):
            raise CropDataError(
                f'Crop "{name}" field "location_seasons" must be an object.'
            )

        clean_location_seasons = {}

        for location, allowed in location_seasons.items():
            if location not in LOCATIONS:
                raise CropDataError(
                    f'Crop "{name}" has an unknown location in "location_seasons": {location!r}.'
                )

            if not isinstance(allowed, list) or any(s not in SEASONS for s in allowed):
                raise CropDataError(
                    f'Crop "{name}" has invalid seasons for location "{location}".'
                )

            clean_location_seasons[location] = list(dict.fromkeys(allowed))

        crop = dict(raw)

        crop.update(
            name=name,
            seasons=list(dict.fromkeys(seasons)),
            location_seasons=clean_location_seasons,
            growth_days=_number(raw, "growth_days", name, True, 1),
            regrowth_days=regrow,
            seed_price=_number(raw, "seed_price", name, minimum=0),
            sell_price=_number(raw, "sell_price", name, minimum=1),
            items_per_harvest=_number(raw, "items_per_harvest", name, True, 1),
            category=raw.get("category", "fruit" if name in FRUIT_NAMES else "vegetable"),
            source=raw.get("source", "Not documented."),
            notes=raw.get("notes", ""),
        )

        crops.append(crop)

    return crops


def allowed_seasons_for_location(crop, location="Main farm"):
    """Return the seasons in which a crop can grow at the selected location."""

    location_seasons = crop.get("location_seasons", {})

    if location in location_seasons:
        return location_seasons[location]

    return crop["seasons"] if location == "Main farm" else SEASONS


def crops_for_season(crops, season, location="Main farm"):
    result = [
        crop for crop in crops
        if season in allowed_seasons_for_location(crop, location)
    ]

    return sorted(result, key=lambda c: c["name"].casefold())


def growth_multiplier(fertilizer="None", agriculturist=False):
    speed = {
        "None": 0,
        "Speed-Gro": .10,
        "Deluxe Speed-Gro": .25,
        "Hyper Speed-Gro": .33,
    }.get(fertilizer, 0)

    return speed + (.10 if agriculturist else 0)


def effective_growth_days(days, fertilizer="None", agriculturist=False):
    """The game removes ceil(days * speed bonus) days from the growth time."""

    removed = math.ceil(round(days * growth_multiplier(fertilizer, agriculturist), 6))

    return max(1, days - removed)


def last_harvest_day(day, location="Main farm"):
    return SEASON_LAST_DAY if location == "Main farm" else day + GROWTH_HORIZON_DAYS


def remaining_days(day, location="Main farm"):
    return max(
        1,
        SEASON_LAST_DAY - day if location == "Main farm" else GROWTH_HORIZON_DAYS
    )


def harvest_days(
    day,
    crop,
    season,
    location="Main farm",
    fertilizer="None",
    agriculturist=False,
    replant=False,
):
    if season not in allowed_seasons_for_location(crop, location):
        return []

    first = effective_growth_days(crop["growth_days"], fertilizer, agriculturist)
    regrowth = crop.get("regrowth_days")
    end = last_harvest_day(day, location)

    result = []
    current = day + first

    while current <= end:
        result.append(current)

        if regrowth:
            current += regrowth
        elif replant:
            current += first
        else:
            break

    return result


def quality_multiplier(quality):
    return {
        "Normal": 1.0,
        "Silver": 1.25,
        "Gold": 1.5,
        "Iridium": 2.0,
    }[quality]


def quality_probabilities(farming_level=0, fertilizer="None"):
    """Mirrors the game's sequential quality rolls."""

    level = max(0, min(14, farming_level))

    fl = {
        "None": 0,
        "Basic Fertilizer": 1,
        "Quality Fertilizer": 2,
        "Deluxe Fertilizer": 3,
    }.get(fertilizer, 0)

    g = min(
        1.0,
        .2 * (level / 10)
        + .2 * fl * ((level + 2) / 12)
        + .01
    )

    iridium = g / 2 if fl >= 3 else 0.0
    gold = (1 - iridium) * g
    silver = (1 - iridium) * (1 - g) * min(1.0, 2 * g)
    normal = max(0.0, 1 - iridium - gold - silver)

    return {
        "Normal": normal,
        "Silver": silver,
        "Gold": gold,
        "Iridium": iridium,
    }


def processed_price(crop, processing):
    base = crop["sell_price"]

    if processing == "Raw crop":
        return base, 0

    if processing == "Wine or Juice":
        if crop.get("category") == "fruit":
            return base * 3, 7
        return base * 2.25, 4

    return base * 2 + 50, 2.5


def calculate_crop(
    crop,
    season,
    day=1,
    tiles=1,
    location="Main farm",
    quality="Normal",
    fertilizer="None",
    farming_level=0,
    tiller=False,
    agriculturist=False,
    processing="Raw crop",
    replant=False,
    artisan=False,
):
    replanting = bool(replant and not crop.get("regrowth_days"))

    dates = harvest_days(
        day,
        crop,
        season,
        location,
        fertilizer,
        agriculturist,
        replanting,
    )

    if quality == "Expected value":
        probs = quality_probabilities(farming_level, fertilizer)
    else:
        probs = {
            q: (1 if q == quality else 0)
            for q in QUALITIES
        }

    factor = sum(
        probs[q] * quality_multiplier(q)
        for q in QUALITIES
    )

    raw_price, processing_days = processed_price(crop, processing)

    if processing == "Raw crop":
        unit_price = raw_price * factor * (1.10 if tiller else 1)
    else:
        unit_price = raw_price * (1.40 if artisan else 1)

    harvests = len(dates)
    quantity = harvests * crop["items_per_harvest"] * tiles
    gross = quantity * unit_price

    plantings = harvests if replanting else 1

    seed_total = crop["seed_price"] * tiles * plantings
    fertilizer_total = FERTILIZER_COSTS.get(fertilizer, 0) * tiles * plantings

    net = gross - seed_total - fertilizer_total

    return {
        "name": crop["name"],
        "harvest_dates": dates,
        "harvests": harvests,
        "viable": harvests > 0,
        "quantity": quantity,
        "seed_total": seed_total,
        "fertilizer_total": fertilizer_total,
        "gross": gross,
        "net": net,
        "net_per_tile": net / tiles,
        "net_per_day": net / remaining_days(day, location),
        "unit_price": unit_price,
        "processing_days": processing_days,
        "quality_probabilities": probs,
        "crop": crop,
    }


def split_viable(results):
    """Separate crops that can be harvested from crops that cannot finish in time."""

    viable = [r for r in results if r["viable"]]
    skipped = [r for r in results if not r["viable"]]

    return viable, skipped


def sort_comparison(results, metric="net"):
    return sorted(
        results,
        key=lambda r: (r.get(metric, r["net"]), r["name"].casefold()),
        reverse=metric != "seed_total",
    )


def gold(value):
    return f"{value:,.0f}g"


METRICS = {
    "Total net profit": "net",
    "Net profit per tile": "net_per_tile",
    "Profit per day": "net_per_day",
    "Lowest seed investment": "seed_total",
    "Total harvest quantity": "quantity",
}


if wx is not None:

    class MainFrame(wx.Frame):

        def __init__(self, crops=None, load_error=None):
            super().__init__(
                None,
                title="Stardew Valley Crop Profit Calculator",
                size=(980, 900),
            )

            self.crops = list(crops or [])
            self.load_error = load_error
            self.available_crops = []
            self.comparison = []

            panel = wx.Panel(self)
            outer = wx.BoxSizer(wx.VERTICAL)

            outer.Add(
                wx.StaticText(
                    panel,
                    label=(
                        "Choose settings, then calculate. "
                        "Results are text-only and keyboard accessible."
                    ),
                ),
                0,
                wx.ALL | wx.EXPAND,
                10,
            )

            grid = wx.FlexGridSizer(0, 2, 5, 8)
            grid.AddGrowableCol(1, 1)

            def choice(options):
                control = wx.Choice(panel, choices=options)
                control.SetSelection(0)
                return control

            self.season = choice(SEASONS)
            self.location = choice(LOCATIONS)

            self.day = wx.SpinCtrl(
                panel,
                min=1,
                max=28,
                initial=1,
            )

            self.tiles = wx.SpinCtrl(
                panel,
                min=1,
                max=9999,
                initial=1,
            )

            self.quality = choice(QUALITIES + ["Expected value"])
            self.fertilizer = choice(FERTILIZERS)

            self.level = wx.SpinCtrl(
                panel,
                min=0,
                max=14,
                initial=0,
            )

            self.profession = choice([
                "None",
                "Tiller",
                "Agriculturist",
                "Tiller and Agriculturist",
            ])

            self.processing = choice(PROCESSING)
            self.metric = choice(list(METRICS))

            self.replant = wx.CheckBox(
                panel,
                label="Replant single-&harvest crops",
            )

            replant_help = (
                "When checked, the calculator assumes you plant another copy "
                "of a single-harvest crop on each harvest day. This continues "
                "until the Main Farm season ends or the off-season planning "
                "window ends. This does not affect crops that naturally regrow."
            )

            self.replant.SetName("Replant single-harvest crops")
            self.replant.SetHelpText(replant_help)
            self.replant.SetToolTip(replant_help)

            def field(label, control, help_text, suffix=None):
                name = label.replace("&", "").rstrip(":")

                lbl = wx.StaticText(panel, label=label)
                lbl.SetName(name)

                control.SetName(name)
                control.SetHelpText(help_text)
                control.SetToolTip(help_text)

                grid.Add(
                    lbl,
                    0,
                    wx.ALIGN_CENTER_VERTICAL,
                )

                if suffix:
                    value_row = wx.BoxSizer(wx.HORIZONTAL)

                    value_row.Add(
                        control,
                        0,
                        wx.ALIGN_CENTER_VERTICAL | wx.RIGHT,
                        6,
                    )

                    suffix_label = wx.StaticText(
                        panel,
                        label=suffix,
                    )

                    suffix_label.SetName(f"{name} unit")

                    suffix_label.SetHelpText(
                        f"Unit or meaning for {name.lower()}: {suffix}."
                    )

                    suffix_label.SetToolTip(
                        suffix_label.GetHelpText()
                    )

                    value_row.Add(
                        suffix_label,
                        0,
                        wx.ALIGN_CENTER_VERTICAL,
                    )

                    grid.Add(
                        value_row,
                        1,
                        wx.EXPAND,
                    )

                else:
                    grid.Add(
                        control,
                        1,
                        wx.EXPAND,
                    )

            field(
                "&Season:",
                self.season,
                "Choose Spring, Summer, Fall, or Winter. On the Main Farm, "
                "only crops that grow in this season are listed. Greenhouse "
                "and Ginger Island crops can grow in any season unless the "
                "crop database says otherwise.",
            )

            field(
                "&Location:",
                self.location,
                "Choose Main Farm, Greenhouse, or Ginger Island. This changes "
                "which crops are listed and which planning deadline is used.",
            )

            field(
                "&Day of the season:",
                self.day,
                "Enter the day you plant, from 1 to 28. The calculator uses "
                "this as the starting day for harvest estimates.",
                suffix="planting day (1 to 28)",
            )

            field(
                "Number of &tiles:",
                self.tiles,
                "Enter how many crop tiles you plan to plant. Costs, harvest "
                "quantity, and profit are calculated for this number of tiles.",
                suffix="tiles",
            )

            field(
                "&Quality:",
                self.quality,
                "Choose Normal, Silver, Gold, or Iridium to calculate one "
                "fixed crop quality. Choose Expected value to estimate revenue "
                "using the quality probabilities.",
            )

            field(
                "&Fertilizer:",
                self.fertilizer,
                "Choose the fertilizer applied before planting. Fertilizer "
                "cost is included in the profit calculation, and speed "
                "fertilizer changes growth time.",
            )

            field(
                "Farming le&vel:",
                self.level,
                "Enter your Farming skill level from 0 to 14. This affects "
                "the estimated chance of getting higher-quality crops when "
                "Expected value is selected.",
                suffix="Farming level (0 to 14)",
            )

            field(
                "&Profession:",
                self.profession,
                "Choose your farming profession. Tiller changes crop sale "
                "value; Agriculturist speeds up crop growth.",
            )

            field(
                "Process&ing:",
                self.processing,
                "Choose whether to sell crops raw or estimate their value "
                "after making wine or juice, pickles, or jelly.",
            )

            field(
                "Sort &by:",
                self.metric,
                "Choose the value used to rank crops when you press Compare crops.",
            )

            grid.Add(wx.StaticText(panel, label=""), 0)
            grid.Add(self.replant, 1, wx.EXPAND)

            outer.Add(
                grid,
                0,
                wx.ALL | wx.EXPAND,
                10,
            )

            row = wx.BoxSizer(wx.HORIZONTAL)

            crop_label = wx.StaticText(
                panel,
                label="C&rop:",
            )

            self.crop = wx.Choice(panel)

            self.crop.SetName("Crop")

            crop_help = (
                "Choose a crop that can grow in the selected season and "
                "location. Changing Season or Location refreshes this list automatically."
            )

            self.crop.SetHelpText(crop_help)
            self.crop.SetToolTip(crop_help)

            crop_label.SetName("Crop")

            row.Add(
                crop_label,
                0,
                wx.ALIGN_CENTER_VERTICAL | wx.RIGHT,
                8,
            )

            row.Add(
                self.crop,
                1,
                wx.RIGHT,
                8,
            )

            self.calc_button = wx.Button(
                panel,
                label="&Calculate",
            )

            self.calc_button.SetHelpText(
                "Calculate harvest dates, harvest quantity, costs, revenue, "
                "and estimated net profit for the selected crop."
            )

            self.calc_button.SetToolTip(
                self.calc_button.GetHelpText()
            )

            self.compare_button = wx.Button(
                panel,
                label="Co&mpare crops",
            )

            self.compare_button.SetHelpText(
                "Calculate every crop available for the selected season and "
                "location, then rank the crops using the Sort by setting."
            )

            self.compare_button.SetToolTip(
                self.compare_button.GetHelpText()
            )

            row.Add(
                self.calc_button,
                0,
                wx.RIGHT,
                8,
            )

            row.Add(
                self.compare_button,
                0,
            )

            outer.Add(
                row,
                0,
                wx.LEFT | wx.RIGHT | wx.EXPAND,
                10,
            )

            self.results = wx.TextCtrl(
                panel,
                style=wx.TE_MULTILINE | wx.TE_READONLY | wx.HSCROLL,
            )

            self.results.SetName("Calculation results")

            results_help = (
                "Read the calculation or crop comparison here. "
                "This field is read-only. Use Copy results to copy its text."
            )

            self.results.SetHelpText(results_help)
            self.results.SetToolTip(results_help)

            outer.Add(
                self.results,
                1,
                wx.ALL | wx.EXPAND,
                10,
            )

            buttons = wx.BoxSizer(wx.HORIZONTAL)

            self.copy_button = wx.Button(
                panel,
                label="Cop&y results",
            )

            self.copy_button.SetHelpText(
                "Copy all text currently shown in the results area to the clipboard."
            )

            self.copy_button.SetToolTip(
                self.copy_button.GetHelpText()
            )

            self.csv_button = wx.Button(
                panel,
                label="&Export comparison CSV",
            )

            self.csv_button.SetHelpText(
                "Save the current crop comparison as a CSV file that can "
                "be opened in a spreadsheet program."
            )

            self.csv_button.SetToolTip(
                self.csv_button.GetHelpText()
            )

            self.close_button = wx.Button(
                panel,
                label="Cl&ose",
            )

            self.close_button.SetHelpText(
                "Close the crop profit calculator."
            )

            self.close_button.SetToolTip(
                self.close_button.GetHelpText()
            )

            buttons.Add(
                self.copy_button,
                0,
                wx.RIGHT,
                8,
            )

            buttons.Add(
                self.csv_button,
                0,
            )

            buttons.AddStretchSpacer()

            buttons.Add(
                self.close_button,
                0,
            )

            outer.Add(
                buttons,
                0,
                wx.ALL | wx.EXPAND,
                10,
            )

            panel.SetSizer(outer)

            self.season.Bind(wx.EVT_CHOICE, self.refresh)
            self.location.Bind(wx.EVT_CHOICE, self.refresh)
            self.metric.Bind(wx.EVT_CHOICE, self.compare)
            self.crop.Bind(wx.EVT_CHOICE, self.calculate)

            for control in (
                self.quality,
                self.fertilizer,
                self.profession,
                self.processing,
            ):
                control.Bind(
                    wx.EVT_CHOICE,
                    self.settings_changed,
                )

            for control in (
                self.day,
                self.tiles,
                self.level,
            ):
                control.Bind(
                    wx.EVT_SPINCTRL,
                    self.settings_changed,
                )

                control.Bind(
                    wx.EVT_TEXT,
                    self.settings_changed,
                )

            self.replant.Bind(
                wx.EVT_CHECKBOX,
                self.settings_changed,
            )

            self.calc_button.Bind(
                wx.EVT_BUTTON,
                self.calculate,
            )

            self.compare_button.Bind(
                wx.EVT_BUTTON,
                self.compare,
            )

            self.copy_button.Bind(
                wx.EVT_BUTTON,
                self.copy_results,
            )

            self.csv_button.Bind(
                wx.EVT_BUTTON,
                self.export_csv,
            )

            self.close_button.Bind(
                wx.EVT_BUTTON,
                lambda e: self.Close(),
            )

            self.CreateStatusBar()

            self.refresh(None)
            self.Centre()

        def refresh(self, event):
            old = self.crop.GetStringSelection()

            self.available_crops = crops_for_season(
                self.crops,
                self.season.GetStringSelection(),
                self.location.GetStringSelection(),
            )

            names = [
                c["name"]
                for c in self.available_crops
            ]

            self.crop.Set(names)

            self.crop.SetSelection(
                names.index(old)
                if old in names
                else (0 if names else wx.NOT_FOUND)
            )

            self.calculate(None)

        def settings(self):
            p = self.profession.GetStringSelection()

            return dict(
                season=self.season.GetStringSelection(),
                day=self.day.GetValue(),
                tiles=self.tiles.GetValue(),
                location=self.location.GetStringSelection(),
                quality=self.quality.GetStringSelection(),
                fertilizer=self.fertilizer.GetStringSelection(),
                farming_level=self.level.GetValue(),
                tiller="Tiller" in p,
                agriculturist="Agriculturist" in p,
                processing=self.processing.GetStringSelection(),
                replant=self.replant.GetValue(),
            )

        def settings_changed(self, event):
            self.SetStatusText(
                "Settings changed. Press Calculate or Compare crops to update the results."
            )

            event.Skip()

        def is_button_event(self, event, button):
            return (
                event is not None
                and event.GetEventObject() is button
            )

        def calculate(self, event):
            if self.load_error:
                self.results.SetValue(
                    f"Crop database error\n\n{self.load_error}\n\nFix crops.json and restart."
                )
                return

            i = self.crop.GetSelection()

            if i < 0:
                self.results.SetValue("Choose a crop to calculate.")
                return

            r = calculate_crop(
                self.available_crops[i],
                **self.settings(),
            )

            self.results.SetValue(
                self.format_result(r)
            )

            self.SetStatusText(
                f"{r['name']}: {gold(r['net'])} net"
            )

            if self.is_button_event(event, self.calc_button):
                self.results.SetFocus()

        @staticmethod
        def format_result(r):
            lines = [
                f"Crop: {r['name']}",
                f"Harvest dates: {', '.join(map(str, r['harvest_dates'])) or 'None before the deadline'}",
                f"Harvests: {r['harvests']}",
                f"Total crop quantity: {r['quantity']}",
            ]

            if not r["viable"]:
                lines += [
                    "",
                    "Warning: this crop cannot be harvested in time with these settings.",
                ]

            lines += [
                "",
                f"Seed cost: {gold(r['seed_total'])}",
                f"Fertilizer cost: {gold(r['fertilizer_total'])}",
                f"Gross revenue: {gold(r['gross'])}",
                f"Net profit: {gold(r['net'])}",
                f"Net profit per tile: {gold(r['net_per_tile'])}",
                f"Profit per remaining day: {gold(r['net_per_day'])}",
                f"Unit sale value: {gold(r['unit_price'])}",
                f"Processing time: {r['processing_days']} days",
                "",
                "Random bonus drops and giant crops are excluded.",
            ]

            return "\n".join(lines)

        def build_comparison(self):
            """Calculate and sort every crop for the current settings."""

            s = self.settings()
            label = self.metric.GetStringSelection()

            results = [
                calculate_crop(c, **s)
                for c in crops_for_season(
                    self.crops,
                    s["season"],
                    s["location"],
                )
            ]

            viable, skipped = split_viable(results)

            return (
                sort_comparison(viable, METRICS[label]),
                skipped,
                label,
            )

        def compare(self, event):
            if self.load_error:
                return self.calculate(None)

            self.comparison, skipped, label = self.build_comparison()

            lines = [
                f"Crop comparison sorted by {label}",
                "",
            ]

            if self.comparison:
                lines += [
                    f"{n}. {r['name']}: {gold(r['net'])} net; "
                    f"{r['quantity']} items; {r['harvests']} harvests"
                    for n, r in enumerate(self.comparison, 1)
                ]

            else:
                lines.append(
                    "No crop can be harvested in time with these settings."
                )

            if skipped:
                lines += [
                    "",
                    "Cannot be harvested in time: "
                    + ", ".join(r["name"] for r in skipped),
                ]

            self.results.SetValue(
                "\n".join(lines)
            )

            self.SetStatusText(
                f"Compared {len(self.comparison)} crops."
            )

            if self.is_button_event(event, self.compare_button):
                self.results.SetFocus()

        def copy_results(self, event):
            if wx.TheClipboard.Open():
                wx.TheClipboard.SetData(
                    wx.TextDataObject(self.results.GetValue())
                )

                wx.TheClipboard.Close()

                self.SetStatusText(
                    "Results copied to the clipboard."
                )

            else:
                self.SetStatusText(
                    "Could not open the clipboard."
                )

        def export_csv(self, event):
            if self.load_error:
                return self.calculate(None)

            comparison, _skipped, _label = self.build_comparison()

            if not comparison:
                self.SetStatusText(
                    "Nothing to export: no crop can be harvested in time with these settings."
                )
                return

            with wx.FileDialog(
                self,
                "Export crop comparison",
                wildcard="CSV files (*.csv)|*.csv",
                style=wx.FD_SAVE | wx.FD_OVERWRITE_PROMPT,
                defaultFile="stardew_crop_comparison.csv",
            ) as d:

                if d.ShowModal() != wx.ID_OK:
                    return

                path = d.GetPath()

            try:
                with open(
                    path,
                    "w",
                    newline="",
                    encoding="utf-8-sig",
                ) as f:

                    w = csv.writer(f)

                    w.writerow([
                        "Crop",
                        "Harvest dates",
                        "Harvests",
                        "Quantity",
                        "Seed cost",
                        "Fertilizer cost",
                        "Gross",
                        "Net",
                        "Net per tile",
                        "Net per day",
                    ])

                    for r in comparison:
                        w.writerow([
                            r["name"],
                            ";".join(map(str, r["harvest_dates"])),
                            r["harvests"],
                            r["quantity"],
                            r["seed_total"],
                            r["fertilizer_total"],
                            r["gross"],
                            r["net"],
                            r["net_per_tile"],
                            r["net_per_day"],
                        ])

                self.SetStatusText(
                    f"Saved {len(comparison)} crops to {path}"
                )

            except Exception as e:
                log_error(e, "CSV export error")

                wx.MessageBox(
                    f"Could not save CSV: {e}",
                    "Export error",
                )


    class CalculatorApp(wx.App):

        def OnInit(self):
            try:
                crops, error = load_crops(), None

            except Exception as e:
                log_error(e, "Crop database error")
                crops, error = [], str(e)

            MainFrame(crops, error).Show()

            return True


if __name__ == "__main__":

    if wx is None:
        print("Install wxPython with: py -m pip install wxPython")

    else:
        CalculatorApp(False).MainLoop()

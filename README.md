# Stardew Valley Crop Profit Calculator

An offline wxPython calculator for comparing Stardew Valley PC 1.6 crops. Crop data lives in `crops.json`; the Python program contains the calculation rules and interface, not a second crop list.

## Features

- Seasonal filtering with alphabetical crop lists.
- Main farm, Greenhouse, and Ginger Island locations.
- Harvest dates, regrowth, multi-season crops, seed costs, gross revenue, net profit, tile profit, and profit per remaining day.
- Optional replanting for single-harvest crops.
- Fixed Normal, Silver, Gold, and Iridium quality scenarios, plus expected quality value.
- Farming level, fertilizer, Tiller, and Agriculturist settings.
- Raw crop, Wine/Juice, and Pickles/Jelly estimates.
- Keyboard-accessible controls, readable text results, clipboard copy, and CSV export.
- Invalid or missing data is shown to the user and appended to `error.log`.

## Requirements and launch

Windows, Python 3.9+, and wxPython 4.2+ are required for the desktop interface.

Install wxPython:

```powershell
py -m pip install wxPython
```

Launch the calculator:

```powershell
py stardew_crop_profit_calculator.py
```

The calculation core can be imported and tested without wxPython.

## Build a Windows distribution with Nuitka

The project uses Nuitka to compile Python into a standalone Windows distribution.

### 1. Install the build dependencies

Open PowerShell in the project directory and run:

```powershell
py -m pip install nuitka wxPython ordered-set zstandard
```

Nuitka also requires a supported C compiler. On Windows, Microsoft Visual C++ Build Tools can be used. Install the C++ build tools and make sure the compiler is available.

### 2. Compile the application

Run this command from the project directory:

```powershell
nuitka --standalone --enable-plugin=wx --windows-console-mode=disable --output-dir=build stardew_crop_profit_calculator.py
```

This command:

- `--standalone` creates a distribution folder containing the executable and its required dependencies.
- `--enable-plugin=wx` enables Nuitka's wxPython support.
- `--windows-console-mode=disable` prevents an additional console window from appearing when launching the graphical application.
- `--output-dir=build` places the generated files inside the build directory.

### 3. Prepare the distribution

After compilation, Nuitka creates a folder similar to:

```text
build/
    stardew_crop_profit_calculator.dist/
        stardew_crop_profit_calculator.exe
        ...
```

Copy `crops.json` into the generated distribution folder so that it sits beside the executable.

Distribute the entire `.dist` folder, not just the executable. The application needs its accompanying files to run correctly.

The first Nuitka compilation can take some time because it needs to compile the application and its dependencies. Subsequent builds may be faster.

## Database

`crops.json` contains `name`, `seasons`, `growth_days`, `regrowth_days`, `seed_price`, `sell_price`, `items_per_harvest`, `category`, `source`, and `notes`. Optional `location_seasons` overrides outdoor seasons for the Greenhouse and Ginger Island. Seed prices are explicit estimates where seeds cannot be bought for gold; the source and notes explain that distinction.

The database includes ordinary crops and special crops such as Ancient Fruit, Carrot, Summer Squash, Broccoli, Powdermelon, Qi Fruit, Taro Root, and Tea Leaves. Edit it as UTF-8 JSON and restart the application. The loader rejects missing fields, duplicate names, invalid seasons, invalid numbers, and malformed JSON.

## Calculation notes and limitations

The calculator treats the entered day as the planting day and only counts harvests before day 28 on the main farm. Fertilizer and Agriculturist reduce effective growth time; crop-quality expected value uses Farming level and the documented quality formulas. Tiller affects raw crop sales. Processing is reported separately and uses the standard Wine/Juice and Preserves Jar formulas; machine counts and queue capacity are not simulated.

The estimates exclude giant-crop bonuses, random extra harvests, seed-maker outcomes, watering failures, trellis pathing, cask aging, and layout constraints. Qi Fruit, Tea Leaves, and non-gold seed sources are included with prominent caveats and should not be treated as ordinary shop crops. Processing is not automatically compared with raw sales unless the user selects it.

## Accessibility

Controls have visible labels, accessible names, help text, and keyboard navigation through native wxPython controls. Results and errors are written as text rather than communicated by color. NVDA testing still needs to be performed manually; automated tests do not replace a screen-reader walkthrough.

## References

Data and mechanics were checked against the [Stardew Valley Wiki Crops page](https://stardewvalleywiki.com/Crops), relevant individual crop pages, [Farming Skill](https://stardewvalleywiki.com/Farming/Skill), and [Jellies and Pickles](https://stardewvalleywiki.com/Jellies_and_Pickles). The project is not affiliated with Stardew Valley or ConcernedApe.

## Tests

Run:

```powershell
python -m unittest -v
```

The tests cover database loading, invalid JSON, seasonal filtering, 1.6 crops, harvest boundaries, regrowth, replanting, quality, processing, and profit calculations.
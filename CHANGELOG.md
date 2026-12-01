# Changelog

## Added

- Added a standalone Windows build process using Nuitka, with support for bundling `crops.json`.
- Replaced the basic estimator with a modular, testable calculation core.
- Added settings for farm location, crop quality, fertilizer, Farming level, Tiller, Agriculturist, processing, and replanting.
- Added harvest dates, harvest quantities, net profit per tile, and profit per remaining day.
- Added comparison sorting by net profit, profit per tile, daily profit, seed investment, and harvest quantity.
- Added Stardew Valley 1.6 crops: Carrot, Summer Squash, Broccoli, and Powdermelon.
- Added additional crops, including Ancient Fruit, Qi Fruit, Taro Root, and Tea Leaves.
- Added automated tests covering database loading, seasonal filtering, harvest boundaries, calculations, processing, and invalid JSON.

## Fixed

- Prevented crops unavailable in the selected season or location from being included in calculations.
- Replaced the previous `29 - day` harvest estimate with explicit planting and harvest-date calculations.
- Corrected regrowth calculations and optional replanting logic for single-harvest crops.
- Improved error handling and preserved error logging for invalid crop databases and CSV export failures.

## Improved

- Improved keyboard accessibility, control labels, and screen-reader support.
- Changed calculation results to readable text instead of relying on visual indicators.
- Updated CSV exports to include harvest dates, quantities, costs, and profit metrics.
- Improved crop database validation and error reporting.
- Expanded README documentation with installation instructions, Nuitka compilation guidance, data references, calculation details, and known limitations.

## Known Limitations

- Giant-crop bonuses, random bonus drops, watering failures, trellis pathing, machine capacity, cask aging, and seed-maker outcomes are not simulated.
- Tea Leaves and Qi Fruit require special handling in the game and are included as documented estimates.
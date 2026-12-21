# 🚀 Senemedar's Colonization Manager v1.3.0-beta
## 🌌 Galactic Cartography & Navigation Update

**Commanders, the galaxy just got a little easier to navigate!**

Version 1.3.0-beta marks another major milestone in the development of Senemedar's Colonization Manager.

What started as a simple tool for tracking colonization construction projects is steadily evolving into a comprehensive logistics and navigation assistant for Elite Dangerous.

This release introduces galactic cartography, distance calculations, commodity searching, and several quality-of-life improvements designed to make colony construction more efficient.

---

## 🌌 Galactic Cartography

### New System Database

Introducing `systems.json`, a persistent database of visited star systems.

The application can now:

- Store galactic coordinates of visited systems.
- Record system addresses and visit timestamps.
- Calculate distances between known systems.
- Automatically update system information during gameplay.
- Preserve collected exploration data between sessions.

### Historical Journal Scanner

A new standalone `system_scanner.py` utility allows commanders to recover system coordinates from their existing Elite Dangerous Journal files.

Features include:

- Scanning historical Journal files.
- Extracting Location and FSDJump events.
- Identifying unique star systems.
- Preserving previously collected information.
- Displaying scanning progress and statistics.

During development, the scanner successfully recovered **2,654 unique star systems from 614 Journal files**.

That's quite a few light-years!

---

## 🔎 Global Commodity Search

Finding construction materials just became easier.

The new Commodity Search interface allows commanders to search all previously recorded markets for available commodities.

### Features

- Search commodities across saved markets.
- View available stock and purchase prices.
- Display commodity categories.
- Check market locations and update timestamps.
- Search instantly while typing.

### Sorting Options

Search results can be sorted by:

- 💰 Cheapest
- 📦 Highest Stock
- 📍 Nearest
- 🏪 Market Name

### Distance Calculator

Commodity Search now integrates with the Galactic Cartography database.

Commanders can:

- Select an origin system.
- Calculate distances to known markets.
- Compare suppliers by distance.
- Identify nearby sources of construction materials.

Distances are calculated in light-years using stored system coordinates.

**Note:** Distances represent straight-line distances between systems, not actual plotted hyperspace routes.

---

## 🏗️ Colonies Integration

Commodity Search is now directly accessible from the Colonies tab.

Simply double-click a commodity in the construction requirements table to open the search interface.

The selected commodity and colony system are automatically passed to the search window.

No manual searching required!

---

## 📋 Clipboard Navigation

A small feature with a big quality-of-life impact!

Double-click a system name in Commodity Search to copy it directly to the system clipboard.

Paste it into Elite Dangerous to quickly locate your next destination.

---

## 🖥️ Interface Improvements

### Table Sorting

Both Colonies and Markets now support:

- Alphabetical sorting.
- Proper numerical sorting.
- Ascending and descending order.
- Preservation of sorting preferences during data refreshes.

### Persistent Column Layouts

Column widths and positions are now saved between application sessions.

Each tab maintains its own layout configuration.

### Improved Visual Consistency

- Unified button styling.
- Consistent hover effects.
- Refined tab appearance.
- Improved spacing and alignment.
- Read-only data tables.
- Better formatting of large numerical values.

### Pop Out Compatibility

Detachable Colonies and Markets views remain fully supported.

---

## 💾 Data Management

The automatic backup system now includes the Galactic Cartography database.

Protected files include:

- `colonies.json`
- `markets.json`
- `settings.json`
- `systems.json`

Ship and cargo information continues to be maintained separately through game data.

---

## ⚠️ Beta Notes

This is an actively developed beta release.

Please keep the following in mind:

- Market information reflects previously recorded observations.
- Prices and stock levels may have changed since the last visit.
- Distance calculations require known system coordinates.
- Historical system scanning is currently available as a standalone Python utility.
- Cargo optimization and advanced logistics planning are still under development.

## 🫡 Final Words

Every construction project starts with a single delivery.

Every exploration journey starts with a single jump.

And every great piece of software starts with a simple idea.

Thank you for following the development of Senemedar's Colonization Manager.

**Fly safe, build boldly, and never stop exploring!**

**O7, Commanders!**

*CMDR SENEMEDAR*

# Senemedar's Colonization Manager
## v1.0.0-test | Initial Testing Release 🚀

### Track your colonies. Plan your deliveries. Build the future of humanity.

Senemedar's Colonization Manager (SCM) is a desktop companion application for Elite Dangerous, designed to help Commanders track construction projects, manage commodity requirements, and monitor their colonization efforts.

This is the first testing release of SCM, marking the transition from a personal project to an application ready for community feedback.

Built by CMDR SENEMEDAR, with the needs of active colonization Commanders in mind.

## ✨ Features:
🏗️ Colony Management
Track multiple construction sites simultaneously.
Monitor overall construction progress.
View required, delivered, and remaining commodities.
Automatically update construction data from Elite Dangerous Journal events.
Calculate the number of cargo runs required based on your ship's cargo capacity.
Highlight commodities currently carried aboard your ship.
🚀 Ship & Cargo Tracking
Automatically identify your current ship.
Display ship name, registration, type, fuel capacity, and cargo capacity.
Monitor cargo quantities and cargo hold utilization.
Identify commodities relevant to active construction projects.
Highlight cargo that is not required by the selected construction site.

📡 Live Journal Monitoring
Automatically monitor Elite Dangerous Journal files.
Track construction updates and ship loadout changes.
Monitor cargo and market data updates.
Display watcher activity and heartbeat information in the system status indicator.

🔄 First Launch & Data Recovery
Configure your Elite Dangerous Journal directory through Settings.
Automatically scan existing Journal files during initial setup.
Display real-time scanning progress.
Recover construction data, ship information, and available cargo information from existing game records.
Continue monitoring after initialization.

💾 Automatic Backups
Automatically back up application data when closing SCM.
Create safety backups before initial database reconstruction.
Retain up to 10 recent backups.
Support graceful shutdown through both the EXIT button and the window close button.

🎨 User Interface
Dark interface with orange accents inspired by Elite Dangerous.
Construction progress indicators.
Commodity tables and delivery estimates.
System status tooltip.
Standalone Windows executable.

📥 Installation
Download the release archive from the Assets section below.
Extract the archive to a folder of your choice.
Run Senemedars_Colonization_Manager.exe.
Open Settings and verify your Elite Dangerous Journal directory.
Allow SCM to scan your existing Journal files if required.
You're ready to start tracking your construction projects!

Python installation is not required.

### ⚠️ Important Notes

This is an early testing release.

Please keep the following limitations in mind:

Construction information depends on data recorded in your local Elite Dangerous Journal files.
Contributions made by other Commanders may not become visible until the game records an updated construction state.
Initial recovery currently scans the 20 most recent Journal files.
Historical construction sites may reappear during database reconstruction.
Market data collection is implemented, but a dedicated Markets interface is not yet available.
Cargo and ship information may remain unavailable until suitable game data is detected.

SCM does not modify Elite Dangerous game files.

## 🛠️ Planned Features

Development will continue with:

🛒 Markets Tab: Browse known markets, commodity availability, prices, and last update timestamps.
🔎 Commodity Search: Find required construction materials across previously visited markets.
🚢 Fleet Carrier Tab: Investigate and track Fleet Carrier cargo and storage.
📊 Additional colony management and logistics improvements.

Features and priorities may change based on testing and community feedback.

🐛 Bug Reports & Feedback

Community feedback is extremely valuable at this stage!

If you encounter an issue, please open a GitHub Issue and include:

A description of the problem.
Steps to reproduce it.
The expected and actual behavior.
Screenshots or relevant error messages, if available.

Please remove personal or sensitive information from logs before sharing them.

Suggestions and feature requests are welcome!


_Developed by CMDR SENEMEDAR._

**o7 Commanders. Fly safe, haul smart, and keep building!**

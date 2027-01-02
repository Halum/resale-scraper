# Decisions

## robotvac product

- Scope: used lidar robot vacuums from Roborock, Dreame and Xiaomi (incl. Mijia), 15-75 €, Kleinanzeigen and Vinted. Models live in `products/robotvac/config.json`. The Roborock Q10 series (Q10, S5, S5+, X5, X5+) is in: at 10,000 Pa it beats the D9 Pro on suction, and the S5 adds a VibraRise sonic mop.
- Models older than the Dreame D9 generation are excluded (Roborock S5, S5 Max, S50, S55, S6, S6 Pure, Xiaomi 1S), as are the Dreame D9 family, gyro/camera budget models (Xiaomi E-series, T12, Roborock E4/E5, Lefant), the Roborock Q7 M5, the Xiaomi Mop P and Mop Pro (2,100 Pa, 3,200 mAh, weaker than the D9 Pro Sajjad owns), and the Dreame D10 and D10 Plus (same 4,000 Pa as the D9 Pro; their only gain is a self-emptying station).
- The deals skill passes only models that clearly beat the D9 Pro: more suction (above 4,000 Pa), better mopping (sonic or rotating mop, mop-washing station) or camera obstacle avoidance. A self-emptying station alone is not enough; Sajjad empties the bin by hand.
- The deals skill passes only fully working units: any named defect fails, even one small part (a leaking water tank, a broken mop), never "buy a new part and it works".
- Working units only: defekt/Bastler/Ersatzteil/wanted ads skip, and an accessory word anywhere in the title skips the listing unless it follows mit/inkl/und/+/plus.
- Search by brand, not by model: Kleinanzeigen queries `<brand> saugroboter`, Vinted bare brand queries (Vinted wants every query word in the title). `classify_vinted` falls back to the card's `marke:` text when the title has no brand. No Vinted brand ids yet.
- Scraping is paused since 2026-12-22 (Sajjad): robotvac is out of both run loops, as are router and charger. When resumed, put robotvac first in both loops, so the fastest-selling target is fetched first.
- Alerts are on since the first server run recorded the existing listings on 2026-11-06 (agent-made, 2026-11-06), so only listings that appear after that run are sent. Turning alerts on before that run would have sent the whole backlog, which Telegram's 4096-character limit splits into several messages.
- Vinted alerts for robotvac are off (`vinted.notify: false`, agent-made on Sajjad's request, 2026-11-06): the first Vinted run's matches were mostly French, Italian and Dutch spare-part listings that the German accessory words miss. Vinted is still scraped into the viewer. Turn alerts back on once the filter knows those part words.
- The viewer returns empty rows for a product whose `hunt.db` does not exist yet and never creates the file (the viewer runs as root; a root-owned db would block the scraper user).
- Branching: this repo has only `main` (push deploys). Features branch from `main` and merge back with `--no-ff`.

## ssd product

- Scope: used SSDs of any type (external, NVMe, SATA), 500 GB up to 60 €, 1 TB up to 120 € and 2 TB up to 200 € (2 TB added by Sajjad, 2026-12-30) item price, Kleinanzeigen and Vinted. Judge them as general-purpose drives, not for one fixed use (Sajjad, 2026-12-27).
- 2 TB ads under 100 € are skipped: they are no-name fakes, empty enclosures or memory cards (floor asked for by Sajjad, the 100 € figure is agent-made, 2026-12-30).
- Kleinanzeigen hits need "Direkt kaufen". Each size has its own table in the viewer.
- Runs every 3 hours through `deploy/run_ssd.sh`: 10 listing pages per query on a source's first run, 2 after.
- Alerts are off (agent-made, 2026-12-24): results are read in the viewer. No posted dates are fetched, so a first run with many hits stays inside its time cap (agent-made, 2026-12-24).
- Vinted is scraped for SSDs only since 2026-12-24 (Sajjad): the `run_all_vinted.sh` cron lines are commented out.

## ipad7 product

- Scope: used iPad 7 (2019) with 128 GB, 25 to 70 € item price, Kleinanzeigen and Vinted, for pen handwriting (Sajjad, 2026-12-24).
- An ad that states another storage is skipped; one that states none is kept and shows "?GB", because sellers often leave the size out of the title (agent-made, 2026-12-24).
- Ads without "Direkt kaufen" are kept and labelled. Runs with the SSD and watch hunts, alerts off (agent-made, 2026-12-24).

## intelmac product

- Scope: the cheapest Mac with 32 or 64 GB RAM to run as a desktop: Intel Mac mini 2018, Intel MacBook Pro 2018 to 2020, Mac Studio. Intel is fine as long as it is cheap, and a laptop with a broken screen is fine because it runs on an external monitor (Sajjad, 2026-12-28).
- Runs every 4 hours through `deploy/run_intelmac.sh` on both sites (Sajjad, 2026-12-28).
- Item price caps: 400 € for 32 GB, 650 € for 64 GB, 1000 € for a Mac Studio, whose cheapest listing on 2026-12-28 was about 1,190 € (agent-made, 2026-12-28).
- An ad that names no RAM size is skipped, because most of those are 8 or 16 GB machines (agent-made, 2026-12-28).
- Alerts are off: results are read in the viewer, 32 and 64 GB in separate tables (agent-made, 2026-12-28).

## hdd product

- Scope: used portable hard drives of 2 TB and more, Kleinanzeigen and Vinted, every 4 hours (Sajjad, 2027-01-01). It shares `deploy/run_intelmac.sh` with the Intel Mac hunt, which already has that schedule (agent-made, 2027-01-01).
- Portable means 2.5 inch and USB-powered: titles naming 3.5 inch, a power supply or a desktop model are skipped (agent-made, 2027-01-01). A desktop drive whose title does not say so still gets through.
- Price band 10 to 30 € per TB, item price, up to 250 €. A new 4 TB drive cost about 160 € in late December 2026, 40 € per TB (agent-made, 2027-01-01).
- Vinted hits need a known drive brand: no-name "4 TB" drives for 20 to 43 € are almost certainly fakes (agent-made, 2027-01-01).
- Kleinanzeigen ads without "Direkt kaufen" are kept and labelled. Alerts are off: results are read in the viewer (agent-made, 2027-01-01).

## pixelwatch product

- Scope: used Google Pixel Watch 3, Kleinanzeigen and Vinted (Sajjad, 2027-01-02). It runs every 3 hours with the OnePlus Watch 3 hunt in `deploy/run_ssd.sh` (agent-made, 2027-01-02).
- 45 mm only, 40 to 100 € item price (agent-made, 2027-01-02). An ad that states no size is kept and shows "?mm".
- Titles naming a demo unit are skipped, because shop demo watches may not pair with a phone (agent-made, 2027-01-02).
- Ads without "Direkt kaufen" are kept and labelled (agent-made, 2027-01-02).

# ZKTeco LX14 — Biometric Device Integration with Python

> Recovering, configuring, and extracting meaningful data from a ZKTeco LX14 biometric time attendance terminal using Python and `pyzk`.

---

## Background

This project was born out of a real-world challenge at a law firm where I provide IT and digital support. The employee responsible for the biometric time attendance system left the company without leaving any documentation, credentials, or instructions. The device existed but had no real utility.

Having a background in low-level programming from **École 42** (42 Luanda), I was asked to take ownership of the situation. This repository documents the full journey — from understanding the device to building a script that generates meaningful attendance reports.

---

## The Device

| Property | Value |
|---|---|
| **Model** | ZKTeco LX14 |
| **Serial Number** | EMZ12348***70 |
| **Firmware** | ZLM30-FX1-3.0.26 |
| **Algorithm** | ZKFinger VX13.0 |
| **Connectivity** | USB only (no Ethernet on this model) |
| **Type** | Standalone biometric time attendance terminal |

---

## Challenges Faced

### 1. No admin credentials
The previous administrator left without sharing the device password. The device displayed **"Admin Affirm"** on every menu access attempt.

**Solution:** Contacted ZKTeco technical support with the serial number (`EMZ12348***70`) to request an unlock procedure safely — avoiding a factory reset that would have erased all attendance records.

### 2. No network connectivity
The LX14 does not have an Ethernet port. This ruled out direct IP-based access via `pyzk` or any remote software like ZKBioTime.

**Solution:** USB connection to the host machine.

### 3. PEP 668 — Externally Managed Python Environment (Debian)
On modern Debian-based systems, running `pip3 install pyzk` fails with:

```
error: externally-managed-environment
```

This is by design — Debian enforces **PEP 668** to protect system Python from conflicts with user-installed packages.

**Solution:** Use a Python virtual environment:

```bash
sudo apt install python3-venv -y
python3 -m venv venv
source venv/bin/activate
pip install pyzk
```

> ⚠️ Avoid `--break-system-packages` in production environments.

---

## Setup

### Requirements

- Debian/Ubuntu Linux (or any Linux distro)
- Python 3.x
- ZKTeco LX14 connected via USB
- `pyzk` library

### Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/zkteco-lx14-integration.git
cd zkteco-lx14-integration

# Create and activate virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install pyzk
```

### Verify USB connection

```bash
lsusb
dmesg | tail -20
```

Look for a device on `/dev/ttyUSB0` or similar. Then set permissions:

```bash
sudo usermod -a -G dialout $USER
sudo chmod 666 /dev/ttyUSB0
```

---
## Usage

### Step 1 — Extract data from device

Connect the ZKTeco device via USB, then run:

```bash
python3 reports/generate_csv.py --month 2026-05
```

This connects to the device, reads all attendance records, and exports them to a structured CSV file:
output/attendance_2026-05.csv

CSV format:

``` bash

user_id,name,date,time,weekday,timestamp
001,João Silva,2026-04-30,08:32:00,Thursday,2026-04-30 08:32:00
001,João Silva,2026-04-30,17:30:00,Thursday,2026-04-30 17:30:00
002,Maria Santos,2026-04-30,08:45:00,Thursday,2026-04-30 08:45:00

```

> The CSV stores every individual punch. `generate_report.py` pairs them into entry/exit records automatically.

---

### Step 2 — Generate HTML report

Generate a report for a specific employee:

```bash
python3 reports/generate_report.py --csv output/attendance_2026-05.csv --employee 001 --month 2026-05
```

Generate reports for all employees at once:

```bash
python3 reports/generate_report.py --csv output/attendance_2026-05.csv --all --month 2026-05
```

Reports are saved to the `output/` folder:
output/report_João_Silva_2026-05.html

Open the HTML file in any browser — no server or extra dependencies needed.

---

### Configuration

Before running, edit the configuration block at the top of each script:

**`generate_csv.py`**
```python
DEVICE_IP   = ''      # leave empty for USB
DEVICE_PORT = 4370
OUTPUT_DIR  = 'output'
```

**`generate_report.py`**
```python
EXPECTED_ENTRY = '08:30'   # expected check-in time
EXPECTED_EXIT  = '17:30'   # expected check-out time
EXPECTED_HOURS = 9.0       # expected working hours per day
OUTPUT_DIR     = 'output'
```

---

## Output Example

Each HTML report includes:

- Summary cards — days present, average entry/exit, absences, late arrivals
- Weekly hours bar chart with target line
- Weekly arrival and exit time line chart
- Monthly highlights — earliest/latest entry and exit
- Full punch log table with filters (On time / Early / Late)

---

## Roadmap

- [ ] USB connection and live testing
- [ ] Automated daily report generation
- [ ] HTML dashboard for attendance visualization
- [ ] Email report delivery
- [ ] Support for network-enabled ZKTeco models (K40, F18)

---

## Contact ZKTeco Support

If you are locked out of your device:
- **Email:** support@zkteco.com
- **Provide:** Device model + Serial Number
- They can issue an unlock code without requiring a factory reset

---

## License

MIT License — feel free to use, modify and distribute.

---
Check more details on medium - https://medium.com/@ohanalweji   

*Built with curiosity, C instincts, and a real problem to solve. — École 42 alumni*

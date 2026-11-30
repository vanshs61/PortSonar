<div align="center">

```text
████   ███  ████  █████  ████  ███  █   █  ███  ████  
█   █ █   █ █   █   █   █     █   █ ██  █ █   █ █   █ 
████  █   █ ████    █    ███  █   █ █ █ █ █████ ████  
█     █   █ █  █    █       █ █   █ █  ██ █   █ █  █  
█      ███  █   █   █   ████   ███  █   █ █   █ █   █ 
```

### ⚡ Fast, Modern & Modular Asynchronous TCP Port Scanner
*Built with Python `asyncio` & `rich` for network reconnaissance & security analysis.*

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Tests](https://img.shields.io/badge/Tests-39%20Passed-brightgreen.svg)]()
[![Code Style](https://img.shields.io/badge/Code%20Style-Black-000000.svg)](https://github.com/psf/black)

[Key Features](#-key-features) • [Installation](#-installation) • [Quick Start](#-quick-start) • [Architecture](#-architecture) • [Benchmarks](#-benchmarks) • [Disclaimer](#-ethical-use-disclaimer)

---

</div>

> [!CAUTION]
> ### 🛡️ Ethical Use Disclaimer
> **Portsonar is intended strictly for educational purposes and authorized penetration testing.**
> Scanning systems without prior explicit written mutual consent is illegal under computer misuse legislation worldwide. Only scan targets you own or have explicit authorization to assess.

---

## 🚀 Key Features

```text
┌──────────────────────────────────────┬────────────────────────────────────────────────────────────────────────────┐
│ Capability                           │ Details                                                                    │
├──────────────────────────────────────┼────────────────────────────────────────────────────────────────────────────┤
│                                      │                                                                            │
│ ⚡ High-Performance Concurrency      │ Powered by native Python asyncio & Semaphore for high-speed concurrent I/O.│
│                                      │                                                                            │
│ 🎯 Broad Target Parsing              │ Single IPs, hostnames (with DNS error reporting), comma lists & CIDR.     │
│                                      │                                                                            │
│ 🔢 Flexible Port Specifications      │ Single ports (80), ranges (1-1024), comma lists, or top 50 common ports.   │
│                                      │                                                                            │
│ 🔍 Accurate State Triaging           │ Distinguishes between OPEN (SYN-ACK), CLOSED (RST), and FILTERED (drop).   │
│                                      │                                                                            │
│ 🏷️ Service Lookup & Banners          │ Protocol mapping plus hybrid banner grabbing (passive read + HTTP probe).  │
│                                      │                                                                            │
│ 📊 Rich Terminal Interface           │ Live animated progress bars, color-coded badges, and scan duration summary.│
│                                      │                                                                            │
│ 💾 Export Reports                    │ Clean output serialization to structured .json or .csv files.              │
│                                      │                                                                            │
│ ⏱️ Built-in Benchmarking             │ Profile sequential (c=1) vs. concurrent (c=N) speedup with --benchmark.   │
│                                      │                                                                            │
│ 🛑 Graceful Interrupts               │ Handles Ctrl+C cleanly without tracebacks, saving partial scan results.    │
│                                      │                                                                            │
└──────────────────────────────────────┴────────────────────────────────────────────────────────────────────────────┘
```

---

## 📦 Installation

Requires **Python 3.10+**.

### 1. Clone & Set Up Virtual Environment

```bash
# Clone the repository
git clone https://github.com/your-username/Portsonar.git
cd Portsonar

# Create virtual environment
python -m venv .venv
```

### 2. Activate the Environment

**Windows (PowerShell):**
```powershell
.\.venv\Scripts\Activate.ps1
```
> [!TIP]
> **PowerShell ExecutionPolicy Error?**
> If Windows blocks scripts by default, run this once:
> ```powershell
> Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned
> ```
> *(Or invoke directly via `.\.venv\Scripts\python.exe` without activating).*

**macOS / Linux:**
```bash
source .venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

*(Optional)* Install in editable mode to unlock the direct `portsonar` terminal command:
```bash
pip install -e .
```

---

## 💻 Quick Start & Usage Examples

Once installed (or activated), run `portsonar` (or `python -m port_scanner`):

### Basic Port Scans
```bash
# Scan the top 50 most common ports on localhost
portsonar 127.0.0.1 --top-ports

# Scan specific ports with custom concurrency and timeout
portsonar 127.0.0.1 -p 22,80,443,8080 -t 200 --timeout 0.5

# Scan a range of ports (1 to 1024)
portsonar 127.0.0.1 -p 1-1024
```

### Banner Grabbing & Full Reporting
```bash
# Attempt banner grabbing on open ports (-b) and display closed/filtered ports too (-a)
portsonar scanme.nmap.org -p 22,80,443 -b -a
```

### Network & Subnet Scanning
```bash
# Scan multiple target hosts
portsonar 127.0.0.1,192.168.1.1 -p 80,443

# Scan an entire CIDR subnet block
portsonar 192.168.1.0/29 -p 22,80,443
```

### Exporting Reports
```bash
# Export results to JSON
portsonar 127.0.0.1 --top-ports -o results.json

# Export results to CSV
portsonar 192.168.1.0/29 -p 80,443 -o subnet_scan.csv
```

### Performance Benchmarking
```bash
# Profile sequential (c=1) vs concurrent (c=100) performance on 200 ports
portsonar 127.0.0.1 -p 1-200 --benchmark -t 100 --timeout 0.3
```

---

## 📋 Command-Line Options

```text
usage: portsonar [-h] [-p PORTS] [--top-ports] [-t THREADS] [--timeout TIMEOUT]
                 [-b] [-a] [-o OUTPUT] [--benchmark] [-v] [--version] target
```

```text
┌───────────────┬───────┬─────────┬──────────┬──────────────────────────────────────────────────────────────────────┐
│ Flag          │ Short │ Type    │ Default  │ Description                                                          │
├───────────────┼───────┼─────────┼──────────┼──────────────────────────────────────────────────────────────────────┤
│               │       │         │          │                                                                      │
│ target        │  —    │ str     │ required │ Target IP, hostname, comma-delimited list, or IPv4 CIDR range        │
│               │       │         │          │                                                                      │
│ --ports       │  -p   │ str     │ Top 50   │ Port selection: single (80), range (1-1024), or list (22,80,443)    │
│               │       │         │          │                                                                      │
│ --top-ports   │  —    │ flag    │ False    │ Scan the built-in list of top 50 common TCP ports                    │
│               │       │         │          │                                                                      │
│ --threads     │  -t   │ int     │ 100      │ Maximum concurrent async socket connection attempts                  │
│               │       │         │          │                                                                      │
│ --timeout     │  —    │ float   │ 1.0      │ Connection timeout per port in seconds                               │
│               │       │         │          │                                                                      │
│ --banner      │  -b   │ flag    │ False    │ Attempt hybrid banner grabbing on open ports (passive + HTTP probe)  │
│               │       │         │          │                                                                      │
│ --all         │  -a   │ flag    │ False    │ Display closed and filtered ports in addition to open ports          │
│               │       │         │          │                                                                      │
│ --output      │  -o   │ str     │ None     │ Export results to a .json or .csv file                               │
│               │       │         │          │                                                                      │
│ --benchmark   │  —    │ flag    │ False    │ Run sequential vs. concurrent timing benchmark with speedup metrics  │
│               │       │         │          │                                                                      │
│ --verbose     │  -v   │ flag    │ False    │ Enable verbose debug logging via RichHandler                         │
│               │       │         │          │                                                                      │
│ --version     │  —    │ flag    │ —        │ Show program version and exit                                        │
│               │       │         │          │                                                                      │
└───────────────┴───────┴─────────┴──────────┴──────────────────────────────────────────────────────────────────────┘
```

---

## 🖥️ Live Terminal Preview

```text
████   ███  ████  █████  ████  ███  █   █  ███  ████  
█   █ █   █ █   █   █   █     █   █ ██  █ █   █ █   █ 
████  █   █ ████    █    ███  █   █ █ █ █ █████ ████  
█     █   █ █  █    █       █ █   █ █  ██ █   █ █  █  
█      ███  █   █   █   ████   ███  █   █ █   █ █   █ 
┌─────────────────────────────────────────────────────────────────────────────┐
│ Portsonar — Async TCP Port Scanner                                          │
│ Targets: 1 | Ports/Host: 3 | Concurrency: 100 | Timeout: 1.0s               │
│ Authorized use only: scan only networks you own or have permission to test. │
└─────────────────────────────────────────────────────────────────────────────┘

                                Scan Results
┌───────────┬───────────┬────────┬───────┬─────────┬─────────┬──────────────────────┐
│ Host      │ IP        │   Port │ State │ Service │ Latency │ Banner               │
├───────────┼───────────┼────────┼───────┼─────────┼─────────┼──────────────────────┤
│ 127.0.0.1 │ 127.0.0.1 │ 80/tcp │ OPEN  │ http    │   1.2ms │ HTTP/1.0 200 OK...   │
└───────────┴───────────┴────────┴───────┴─────────┴─────────┴──────────────────────┘

Summary: Scanned 3/3 ports in 0.02s — 1 open, 2 closed, 0 filtered
```

---

## ⚡ Benchmarks

Portsonar's asynchronous architecture handles massive I/O concurrency without the overhead of operating system thread context-switching:

```text
                Benchmark: Sequential vs. Concurrent                
┌────────────┬─────────────┬───────────────┬────────────┬──────────┐
│ Mode       │ Concurrency │ Ports Scanned │ Open Found │ Duration │
├────────────┼─────────────┼───────────────┼────────────┼──────────┤
│ Sequential │           1 │           200 │          1 │  18.420s │
│ Concurrent │         100 │           200 │          1 │   0.412s │
└────────────┴─────────────┴───────────────┴────────────┴──────────┘
Speedup: ~44.7x faster with concurrency=100
```

---

## 🏗️ Architecture & Project Structure

```text
PortScanner/
├── port_scanner/
│   ├── __init__.py      # Package metadata & version
│   ├── __main__.py      # Module entry point (python -m port_scanner)
│   ├── banner.py        # Hybrid passive + HTTP probe banner grabber
│   ├── benchmark.py     # Sequential vs. concurrent comparison engine
│   ├── cli.py           # CLI parser, logging & graceful interrupt handling
│   ├── display.py       # Rich terminal tables, spinners & progress bars
│   ├── exporter.py      # JSON and CSV report writers
│   ├── models.py        # Strongly-typed Dataclasses and PortState enum
│   ├── ports.py         # Port parsing, top 50 list & service lookup
│   ├── scanner.py       # Asyncio TCP connect engine with Semaphore pool
│   └── targets.py       # CIDR expansion & DNS resolution
├── tests/               # Pytest suite (39 automated tests)
│   ├── test_banner.py
│   ├── test_cli.py
│   ├── test_exporter.py
│   ├── test_ports.py
│   ├── test_scanner.py
│   └── test_targets.py
├── pyproject.toml       # Modern packaging standard & script entry points
├── requirements.txt     # Python dependencies
└── README.md            # Documentation
```

---

## 🧪 Testing

Portsonar includes comprehensive automated unit tests covering async socket operations, edge-case port parsing, CIDR subnet expansion, DNS mocking, banner timeouts, and report exporting:

```bash
# Run the test suite
pytest -v
```

```text
============================= 39 passed in 2.46s ==============================
```

---

## 📜 License

Distributed under the **MIT License**. See `LICENSE` for details.

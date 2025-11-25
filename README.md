# Industrial OPC UA to SQL Logger

![Python Version](https://img.shields.io/badge/python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Protocol](https://img.shields.io/badge/protocol-OPC_UA-007CB0?style=for-the-badge&logo=opc&logoColor=white)
![Database](https://img.shields.io/badge/database-SQL_Server-CC2927?style=for-the-badge&logo=microsoft-sql-server&logoColor=white)
![License](https://img.shields.io/badge/license-MIT-green?style=for-the-badge)

A robust, asynchronous Python service designed to poll industrial data from multiple OPC UA servers and log telemetry into a Microsoft SQL Server database. Built for reliability, it includes automatic connection recovery, safe transaction handling, and rotating logs.

##  Features

* **Asynchronous I/O:** Utilizes `asyncio` and `opcua-asyncio` for non-blocking data polling.
* **Multi-Server Support:** Capable of monitoring multiple PLC/OPC UA servers simultaneously on different ports.
* **Resilient Database Handling:** Implements safe SQL transactions with automatic rollback on failure and connection cleanup.
* **Type Safety:** Automatically validates and converts incoming PLC data (floats/strings) to strict SQL types (Integers).
* **Rolling Logging:** Integrated logging system that rotates files daily (midnight) and retains history for 7 days to manage disk space efficiently.
* **Secure Configuration:** Sensitive credentials are isolated in a JSON configuration file, excluded from version control.

##  Tech Stack

* **Language:** Python 3.10+
* **OPC UA Client:** `asyncua` (opcua-asyncio)
* **Database Connector:** `pyodbc` (ODBC Driver 17 for SQL Server)
* **Utilities:** `colorama` (Console formatting)

##  Prerequisites

Before running the application, ensure the host machine meets the following requirements:

1.  **Python 3.10** or higher installed.
2.  **ODBC Driver 17 for SQL Server** installed on the Windows/Linux host.
3.  Network access to both the target PLCs and the SQL Server instance.

##  Installation

1.  **Clone the repository:**
    ```bash
    git clone [https://github.com/yourusername/industrial-silo-logger.git](https://github.com/yourusername/industrial-silo-logger.git)
    cd industrial-silo-logger
    ```

2.  **Install dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

##  Configuration

To protect sensitive data (passwords, IPs), this project does not include a default configuration file. You must generate one locally.

1.  **Generate the template:**
    Run the initialization script to create a fresh `config.json`.
    ```bash
    python init_config.py
    ```

2.  **Edit `config.json`:**
    Open the newly created file and update the fields with your actual infrastructure details:
    * **Database:** Server instance, credentials, and table name.
    * **OPC Servers:** IP addresses, ports, and the specific Node IDs to monitor.

    *Example snippet:*
    ```json
    "opc_servers": [
        {
            "name": "Line 1 Server",
            "ip": "192.168.1.10",
            "port": 4840,
            "nodes": [
                {"db_code": "S01", "node_id": "ns=4;i=2"}
            ]
        }
    ]
    ```

##  Usage

To start the service:

```bash
python logger.py 
```

The application will:

1. Initialize the logging system (console + file).

2. Load the configuration.

3. Begin the polling cycle based on the defined interval (default: 3 minutes).

Stopping the Service: Press CTRL+C in the console. The application handles the interrupt signal to close database and OPC UA connections gracefully before exiting.

##  Project Structure
```
.
├── LOG/                   # Automatically created directory for rolling logs
│   └── silo_monitor.log   # Active log file
├── config.json            # Configuration file 
├── init_config.py         # Script to generate config.json template
├── logger.py              # Main application logic
├── requirements.txt       # Python dependencies
├── .gitignore             # Git exclusion rules
└── README.md              # Project documentation
```
## License
This project is licensed under the MIT License - see the LICENSE file for details.

##  Author

![Developed By](https://img.shields.io/badge/Developed_by-Singh_Probjot-0052CC?style=for-the-badge&logo=visual-studio-code&logoColor=white)

*© 2025 All Rights Reserved.*
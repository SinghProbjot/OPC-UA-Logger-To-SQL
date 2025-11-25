import json
import os

CONFIG_FILE = 'config.json'

# Template with placeholder data !! compile yours
template = {
    "database": {
        "enabled": True,
        "driver": "ODBC Driver 17 for SQL Server",
        "server": "127.0.0.1\\SQLEXPRESS",
        "name": "DB_NAME",
        "user": "DB_USER",
        "password": "DB_PASSWORD",
        "table": "silo_monitoring"
    },
    "settings": {
        "scan_interval_minutes": 3
    },
    "opc_servers": [
        {
            "name": "Example Server 1",
            "ip": "192.168.1.100",
            "port": 4840,
            "nodes": [
                {"db_code": "S01", "node_id": "ns=2;s=Demo.Tag1"},
                {"db_code": "S02", "node_id": "ns=2;s=Demo.Tag2"}
            ]
        }
    ]
}

def create_config():
    if os.path.exists(CONFIG_FILE):
        print(f"WARNING: File '{CONFIG_FILE}' already exists.")
        ans = input("Do you want to overwrite it and reset data? (y/n): ")
        if ans.lower() != 'y':
            print("Operation cancelled.")
            return

    with open(CONFIG_FILE, 'w') as f:
        json.dump(template, f, indent=4)
    
    print(f"---")
    print(f"File '{CONFIG_FILE}' successfully created!")
    print(f"Now open it and insert your REAL connection data.")
    print(f"---")

if __name__ == "__main__":
    create_config()
import asyncio
import json
import pyodbc
import logging
import sys
import os
from logging.handlers import TimedRotatingFileHandler
from datetime import datetime
from asyncua import Client
from colorama import init, Fore, Style

def print_banner():
    # ASCII Art generata per "OPC SQL LOGGER"
    banner = r"""
      ___  ____   ____    ____   ___  _           
     / _ \|  _ \ / ___|  / ___| / _ \| |          
    | | | | |_) | |      \___ \| | | | |          
    | |_| |  __/| |___    ___) | |_| | |___       
     \___/|_|    \____|  |____/ \__\_\_____|      
     _     ___   ____ ____ _____ ____             
    | |   / _ \ / ___/ ___| ____|  _ \            
    | |  | | | | |  | |  _|  _| | |_) |           
    | |__| |_| | |__| |_| | |___|  _ <            
    |_____\___/ \____\____|_____|_| \_\           
    """
    print(Fore.CYAN + Style.BRIGHT + banner + Style.RESET_ALL)
    print(Fore.WHITE + "    Industrial Data Bridge | v1.0")
    print(Fore.WHITE + "    Developed by " + Fore.YELLOW + "Singh Probjot" + Style.RESET_ALL)
    print(Fore.WHITE + "    ------------------------------------------\n")


# --- CONFIGURATION CONSTANTS ---
CONFIG_FILE = 'config.json'
LOG_DIR = 'LOG'
LOG_FILE_NAME = 'silo_monitor.log'

# --- LOGGING SETUP ---
def setup_logging():
    # Create LOG directory if it doesn't exist
    if not os.path.exists(LOG_DIR):
        os.makedirs(LOG_DIR)
        print(f"Directory '{LOG_DIR}' created.")

    log_path = os.path.join(LOG_DIR, LOG_FILE_NAME)

    # Configure Rotating File Handler (Rotates every midnight, keeps 7 days)
    file_handler = TimedRotatingFileHandler(
        filename=log_path,
        when='midnight',
        interval=1,
        backupCount=7, # Keeps only the last 7 files/days
        encoding='utf-8'
    )
    
    # Log format
    formatter = logging.Formatter('%(asctime)s | %(levelname)s | %(message)s')
    file_handler.setFormatter(formatter)
    
    # Console Handler 
    console_handler = logging.StreamHandler(sys.stdout)
    
    # Root logger configuration
    logger = logging.getLogger()
    logger.setLevel(logging.INFO)
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)

    return log_path

# Initialize colors and logging
init(autoreset=True)
LOG_PATH = setup_logging()

def load_config():
    try:
        with open(CONFIG_FILE, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        logging.critical(f"File {CONFIG_FILE} NOT FOUND! Run 'init_config.py' first.")
        return None
    except Exception as e:
        logging.critical(f"Error reading config: {e}")
        return None

async def read_server(server_config):
    url = f"opc.tcp://{server_config['ip']}:{server_config['port']}"
    results = []
    
    print(f"{Fore.CYAN}Connecting to {server_config['name']}...{Style.RESET_ALL}")
    
    try:
        async with Client(url=url) as client:
            client.session_timeout = 10000 
            
            for node_cfg in server_config['nodes']:
                try:
                    node = client.get_node(node_cfg['node_id'])
                    val = await node.read_value()
                    
                    results.append({
                        'silo_code': node_cfg['db_code'],
                        'value': val,
                        'server': server_config['name'],
                        'status': 'OK'
                    })
                    print(f"  -> {node_cfg['db_code']}: {Fore.GREEN}{val}{Style.RESET_ALL}")
                    
                except Exception as e_node:
                    logging.warning(f"Node error {node_cfg['db_code']} on {server_config['name']}: {e_node}")
                    
    except Exception as e:
         logging.error(f"Connection error on server {server_config['name']} ({url}): {e}")
    
    return results

def save_to_db(db_config, data_list):
    if not data_list: return

    # Connection string 
    conn_str = (
        f"DRIVER={{{db_config['driver']}}};"
        f"SERVER={db_config['server']};"
        f"DATABASE={db_config['name']};"
        f"UID={db_config['user']};"
        f"PWD={db_config['password']};"
        "Encrypt=no;TrustServerCertificate=yes;"
    )

    try:
        with pyodbc.connect(conn_str) as cnxn:
            with cnxn.cursor() as cursor:
                # Query for the table structure
                query = "INSERT INTO silo_monitoring (Cd_xMGSilo, Qta, ultimo_aggiornamento) VALUES (?, ?, ?)"
                timestamp = datetime.now()
                count = 0
                
                for item in data_list:
                    if item['status'] == 'OK':
                        try:
                            # Converting float to int as 'Qta' column is integer
                            val_int = int(float(item['value'])) 
                            cursor.execute(query, (item['silo_code'], val_int, timestamp))
                            count += 1
                        except Exception:
                            pass # Ignore single conversion errors to avoid blocking the batch

                logging.info(f"Saved {count} records to DB. Waiting for next scan.")
                print(f"{Fore.YELLOW}>>> Save complete ({count} records).{Style.RESET_ALL}")

    except Exception as ex:
        logging.error(f"CRITICAL SQL ERROR: {ex}")

async def main():

    # --- Pulisce lo schermo (opzionale, funziona su Windows) ---
    os.system('cls' if os.name == 'nt' else 'clear')
    
    # --- Mostra il banner ---
    print_banner()

    logging.info("--- START LOGGER ---")
    print(f"Logs saved in: {LOG_PATH}")
    print(f"{Fore.WHITE}{Style.BRIGHT}Press CTRL+C to stop the program.{Style.RESET_ALL}")
    
    try:
        while True:
            config = load_config()
            if not config:
                await asyncio.sleep(60)
                continue

            start_time = datetime.now()
            
            # Phase 1: Reading
            all_readings = []
            for server in config['opc_servers']:
                readings = await read_server(server)
                all_readings.extend(readings)

            # Phase 2: Writing
            if config['database']['enabled']:
                save_to_db(config['database'], all_readings)
            
            # Phase 3: Waiting
            minutes = config['settings']['scan_interval_minutes']
            elapsed = (datetime.now() - start_time).total_seconds()
            wait_seconds = max(0, (minutes * 60) - elapsed)
            
            print(f"Waiting {int(wait_seconds)} seconds...")
            await asyncio.sleep(wait_seconds)

    except KeyboardInterrupt:
        logging.info("Manual stop requested (CTRL+C).")
    except Exception as e:
        logging.critical(f"FATAL CRASH: {e}")
    finally:
        logging.info("--- STOP LOGGER ---")

if __name__ == "__main__":
    asyncio.run(main())
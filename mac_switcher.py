#!/usr/bin/env python3
"""
MAC SWITCHER - Professional MAC Address Changer
Author: Urbanyl
GitHub: https://github.com/urbanyl/MAC-SWITCHER
Version: 2.0
"""

import re
import subprocess
import sys
import time
import os
import argparse
import logging
from random import choice, randint, shuffle
from typing import Optional, Tuple
import threading
import signal

# Configuration du logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
logger = logging.getLogger(__name__)

class Colors:
    """Classe pour les couleurs du terminal avec style amélioré"""
    HEADER = '\033[95m'
    IMPORTANT = '\33[35m'
    NOTICE = '\033[33m'
    OKBLUE = '\033[94m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    RED = '\033[91m'
    END = '\033[0m'
    UNDERLINE = '\033[4m'
    LOGGING = '\33[34m'
    BOLD = '\033[1m'
    FAINT = '\033[2m'
    ITALIC = '\033[3m'
    BLINK = '\033[5m'

class MacSwitcher:
    """Classe principale pour la gestion des adresses MAC"""
    
    ASCII_ART = f"""
{Colors.OKBLUE} ███▄ ▄███▓ ▄▄▄       ▄████▄       ██████  █     █░ ██▓▄▄▄█████▓ ▄████▄   ██░ ██ ▓█████  ██▀███  
{Colors.OKBLUE}▓██▒▀█▀ ██▒▒████▄    ▒██▀ ▀█     ▒██    ▒ ▓█░ █ ░█░▓██▒▓  ██▒ ▓▒▒██▀ ▀█  ▓██░ ██▒▓█   ▀ ▓██ ▒ ██▒
{Colors.OKBLUE}▓██    ▓██░▒██  ▀█▄  ▒▓█    ▄    ░ ▓██▄   ▒█░ █ ░█ ▒██▒▒ ▓██░ ▒░▒▓█    ▄ ▒██▀▀██░▒███   ▓██ ░▄█ ▒
{Colors.OKBLUE}▒██    ▒██ ░██▄▄▄▄██ ▒▓▓▄ ▄██▒     ▒   ██▒░█░ █ ░█ ░██░░ ▓██▓ ░ ▒▓▓▄ ▄██▒░▓█ ░██ ▒▓█  ▄ ▒██▀▀█▄  
{Colors.OKBLUE}▒██▒   ░██▒ ▓█   ▓██▒▒ ▓███▀ ░   ▒██████▒▒░░██▒██▓ ░██░  ▒██▒ ░ ▒ ▓███▀ ░░▓█▒░██▓░▒████▒░██▓ ▒██▒
{Colors.OKBLUE}░ ▒░   ░  ░ ▒▒   ▓▒█░░ ░▒ ▒  ░   ▒ ▒▓▒ ▒ ░░ ▓░▒ ▒  ░▓    ▒ ░░   ░ ░▒ ▒  ░ ▒ ░░▒░▒░░ ▒░ ░░ ▒▓ ░▒▓░
{Colors.OKBLUE}░  ░      ░  ▒   ▒▒ ░  ░  ▒      ░ ░▒  ░ ░  ▒ ░ ░   ▒ ░    ░      ░  ▒    ▒ ░▒░ ░ ░ ░  ░  ░▒ ░ ▒░
{Colors.OKBLUE}░      ░     ░   ▒   ░           ░  ░  ░    ░   ░   ▒ ░  ░      ░         ░  ░░ ░   ░     ░░   ░ 
{Colors.OKBLUE}       ░         ░  ░░ ░               ░      ░     ░           ░ ░       ░  ░  ░   ░  ░   ░     
{Colors.OKBLUE}                     ░                                          ░
"""
    
    def __init__(self):
        self.interface = None
        self.current_mac = None
        self.new_mac = None
        self.running = True
        self.animation_thread = None
        
        # Définition des fournisseurs MAC
        self.MAC_VENDORS = {
            'cisco': ["00", "40", "96"],
            'dell': ["00", "14", "22"],
            'intel': ["00", "15", "5D"],
            'hp': ["00", "1E", "C7"],
            'apple': ["00", "19", "E3"],
            'samsung': ["00", "23", "D4"],
            'asus': ["00", "24", "8C"],
            'acer': ["00", "26", "18"],
            'lenovo': ["00", "27", "0E"],
            'sony': ["00", "30", "48"],
            'nintendo': ["00", "09", "BF"]
        }
        self.available_vendors = list(self.MAC_VENDORS.keys())
        
        # Gestion des signaux
        signal.signal(signal.SIGINT, self.signal_handler)
        signal.signal(signal.SIGTERM, self.signal_handler)
    
    def signal_handler(self, sig, frame):
        """Gestion propre de l'arrêt"""
        self.running = False
        print(f"\n{Colors.WARNING}[!] Arrêt demandé. Nettoyage en cours...{Colors.END}")
        sys.exit(0)
    
    def clear_screen(self):
        """Efface l'écran de manière portable"""
        os.system('cls' if os.name == 'nt' else 'clear')
    
    def animated_banner(self):
        """Quickly reveal the single-color ASCII banner."""
        for line in self.ASCII_ART.splitlines(True):
            if not self.running:
                break
            sys.stdout.write(line)
            sys.stdout.flush()
            time.sleep(0.018)
        print()

    def validate_interface(self, interface: str) -> bool:
        """Valide que l'interface existe"""
        try:
            result = subprocess.run(['ip', 'link', 'show', interface], 
                                  capture_output=True, text=True)
            return result.returncode == 0
        except:
            try:
                result = subprocess.run(['ifconfig', interface], 
                                      capture_output=True, text=True)
                return result.returncode == 0
            except:
                return False
    
    def get_current_mac(self, interface: str) -> Optional[str]:
        """Récupère l'adresse MAC actuelle de manière robuste"""
        if os.name == 'nt':
            a = self._windows_adapter(interface)
            return a.get('MacAddress') if a else None
        try:
            # Méthode 1: ip link
            result = subprocess.run(['ip', 'link', 'show', interface], 
                                  capture_output=True, text=True, check=True)
            mac_match = re.search(r'link/ether\s+([0-9a-fA-F:]{17})', result.stdout)
            if mac_match:
                return mac_match.group(1)
        except:
            pass
        
        try:
            # Méthode 2: ifconfig
            result = subprocess.run(['ifconfig', interface], 
                                  capture_output=True, text=True, check=True)
            mac_match = re.search(r'ether\s+([0-9a-fA-F:]{17})', result.stdout)
            if mac_match:
                return mac_match.group(1)
        except:
            pass
        
        return None
    
    def validate_mac(self, mac: str) -> bool:
        """Valide le format d'une adresse MAC"""
        pattern = r'^([0-9A-Fa-f]{2}[:-]){5}([0-9A-Fa-f]{2})$'
        return bool(re.match(pattern, mac))
    
    def generate_random_mac(self, vendor: str = None) -> str:
        """Génère une adresse MAC aléatoire avec option de vendor"""
        if vendor and vendor in self.MAC_VENDORS:
            mac_parts = self.MAC_VENDORS[vendor].copy()
        else:
            vendor_name = choice(self.available_vendors)
            mac_parts = self.MAC_VENDORS[vendor_name].copy()
        
        for _ in range(3):
            mac_parts.append(f"{randint(0, 255):02x}")
        
        return ":".join(mac_parts)
    
    def change_mac(self, interface: str, new_mac: str, method: str = 'auto') -> bool:
        """Change l'adresse MAC avec plusieurs méthodes"""
        if not self.validate_mac(new_mac):
            logger.error(f"Format MAC invalide: {new_mac}")
            return False
        
        methods = ([self._change_mac_windows] if os.name == 'nt' else [
            self._change_mac_iproute2,
            self._change_mac_ifconfig,
            self._change_mac_macchanger
        ])
        
        if method == 'auto':
            for method_func in methods:
                if method_func(interface, new_mac):
                    return True
            return False
        else:
            # Méthode spécifique
            method_map = {
                'ip': self._change_mac_iproute2,
                'ifconfig': self._change_mac_ifconfig,
                'macchanger': self._change_mac_macchanger
            }
            return method_map.get(method, methods[0])(interface, new_mac)
    
    def _change_mac_iproute2(self, interface: str, new_mac: str) -> bool:
        """Change MAC avec iproute2"""
        try:
            subprocess.run(['ip', 'link', 'set', interface, 'down'], 
                         check=True, capture_output=True)
            subprocess.run(['ip', 'link', 'set', interface, 'address', new_mac], 
                         check=True, capture_output=True)
            subprocess.run(['ip', 'link', 'set', interface, 'up'], 
                         check=True, capture_output=True)
            return True
        except (subprocess.CalledProcessError, FileNotFoundError):
            return False
    
    def _change_mac_ifconfig(self, interface: str, new_mac: str) -> bool:
        """Change MAC avec ifconfig"""
        try:
            subprocess.run(['ifconfig', interface, 'down'], 
                         check=True, capture_output=True)
            subprocess.run(['ifconfig', interface, 'hw', 'ether', new_mac], 
                         check=True, capture_output=True)
            subprocess.run(['ifconfig', interface, 'up'], 
                         check=True, capture_output=True)
            return True
        except (subprocess.CalledProcessError, FileNotFoundError):
            return False
    
    def _change_mac_macchanger(self, interface: str, new_mac: str) -> bool:
        """Change MAC avec macchanger si disponible"""
        try:
            subprocess.run(['macchanger', '-m', new_mac, interface], 
                         check=True, capture_output=True)
            return True
        except (subprocess.CalledProcessError, FileNotFoundError):
            return False
    
    def restore_mac(self, interface: str) -> bool:
        """Restaure l'adresse MAC d'origine"""
        try:
            subprocess.run(['macchanger', '-p', interface], 
                         check=True, capture_output=True)
            return True
        except:
            logger.error("Impossible de restaurer la MAC d'origine")
            return False
    
    def interface_info(self, interface: str) -> dict:
        """Récupère des informations détaillées sur l'interface"""
        info = {
            'name': interface,
            'mac': self.get_current_mac(interface),
            'status': 'unknown',
            'mtu': 'unknown',
            'speed': 'unknown'
        }
        
        try:
            # Statut et MTU via ip
            result = subprocess.run(['ip', 'link', 'show', interface], 
                                  capture_output=True, text=True, check=True)
            if 'UP' in result.stdout:
                info['status'] = 'UP'
            else:
                info['status'] = 'DOWN'
            
            mtu_match = re.search(r'mtu\s+(\d+)', result.stdout)
            if mtu_match:
                info['mtu'] = mtu_match.group(1)
        except:
            pass
        
        return info
    

    def _windows_adapter(self, interface: str):
        if os.name != 'nt': return None
        import json
        try:
            cmd = "Get-NetAdapter | Select-Object Name,InterfaceDescription,ifIndex,MacAddress,Status | ConvertTo-Json -Compress"
            out = subprocess.run(['powershell','-NoProfile','-Command',cmd], capture_output=True, text=True)
            data = json.loads(out.stdout) if out.stdout.strip() else []
            for a in (data if isinstance(data,list) else [data]):
                if str(interface).lower() in (str(a.get('Name','')).lower(), str(a.get('ifIndex','')).lower(), str(a.get('InterfaceDescription','')).lower()): return a
        except (OSError, ValueError, TypeError): pass
        return None

    def list_windows_adapters(self):
        if os.name != 'nt': return []
        import json
        try:
            cmd = "Get-NetAdapter | Select-Object Name,ifIndex,MacAddress,Status,Virtual,InterfaceDescription | ConvertTo-Json -Compress"
            out = subprocess.run(['powershell','-NoProfile','-Command',cmd], capture_output=True, text=True)
            data = json.loads(out.stdout) if out.stdout.strip() else []
            return data if isinstance(data,list) else [data]
        except (OSError, ValueError, TypeError): return []

    def _change_mac_windows(self, interface: str, new_mac: str) -> bool:
        adapter = self._windows_adapter(interface)
        if not adapter: return False
        compact = new_mac.replace(':','').replace('-','').upper()
        name = str(adapter.get('Name','')).replace("'", "''")
        cmd = "Set-NetAdapter -Name '%s' -MacAddress '%s' -Confirm:$false" % (name, compact)
        try:
            result = subprocess.run(['powershell','-NoProfile','-ExecutionPolicy','Bypass','-Command',cmd], capture_output=True, text=True)
            if result.returncode == 0: return True
            # Fallback voor drivers that expose NetworkAddress as an advanced property.
            fallback = "Set-NetAdapterAdvancedProperty -Name '%s' -RegistryKeyword NetworkAddress -RegistryValue '%s' -NoRestart -ErrorAction Stop; Restart-NetAdapter -Name '%s' -Confirm:$false" % (name, compact, name)
            result = subprocess.run(['powershell','-NoProfile','-ExecutionPolicy','Bypass','-Command',fallback], capture_output=True, text=True)
            return result.returncode == 0
        except OSError: return False

    def animate_progress(self, message: str, duration: float = 1.2):
        frames = ['|', '/', '-', '\\']
        end = time.time() + duration
        i = 0
        while time.time() < end and self.running:
            sys.stdout.write(f"\r{Colors.OKBLUE}{frames[i % len(frames)]}{Colors.END} {message}")
            sys.stdout.flush()
            time.sleep(0.08)
            i += 1
        sys.stdout.write('\r' + ' ' * (len(message) + 4) + '\r')
        sys.stdout.flush()


def _is_admin():
    if os.name != 'nt': return False
    try:
        import ctypes
        return bool(ctypes.windll.shell32.IsUserAnAdmin())
    except Exception: return False

def main():
    if os.name != 'nt':
        print('This program is designed for Windows 10/11.')
        return 1
    if not _is_admin():
        import ctypes
        params = '"' + os.path.abspath(__file__) + '"'
        result = ctypes.windll.shell32.ShellExecuteW(None, 'runas', sys.executable, params, None, 1)
        return 0 if result > 32 else 1
    sw=MacSwitcher(); sw.clear_screen(); sw.animated_banner(); print(f'{Colors.OKBLUE}GitHub: https://github.com/urbanyl/MAC-SWITCHER{Colors.END}\n')
    adapters=sw.list_windows_adapters()
    if not adapters:
        print('No network interfaces detected.'); input('Press Enter to close... '); return 1
    for i,a in enumerate(adapters,1): print(f"{i}. {a.get('Name')}  {a.get('MacAddress')}  ({a.get('Status')})")
    try:
        choice = input('Choose an interface number, A for all, or 0 to quit: ').strip().lower()
        if choice in ('0', 'q', 'quit'): return 0
        if choice in ('a', 'all', 'everyone', '*'):
            selected = adapters
        else:
            selected = [adapters[int(choice) - 1]]
        if input(f'Apply to {len(selected)} interface(s)? [y/N] ').strip().lower() not in ('y','yes'):
            return 0
        for adapter in selected:
            name = adapter.get('Name')
            new = sw.generate_random_mac()
            sw.animate_progress(f'Applying new MAC to {name}...')
            ok = sw.change_mac(name, new)
            print(f"{name}: {new} — {'Success' if ok else 'Windows rejected this MAC address'}")
    except (ValueError,IndexError,EOFError,KeyboardInterrupt): print('Operation cancelled.')
    try: input('Press Enter to close... ')
    except EOFError: pass
    return 0

if __name__ == '__main__': raise SystemExit(main())

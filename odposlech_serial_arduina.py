import serial
import serial.tools.list_ports
import json
import os
import time

STATE_FILE = "hw_stav.json"
TMP_FILE = "hw_stav.tmp.json"

# Nekonečná počítadla
kiosk_state = {
    "coins_celkem": 0,
    "btn_left": 0,
    "btn_right": 0,
    "btn_confirm": 0
}

def bezpecny_zapis():
    try:
        with open(TMP_FILE, "w") as f:
            json.dump(kiosk_state, f)
        os.replace(TMP_FILE, STATE_FILE)
    except Exception as e:
        print(f"Chyba zápisu: {e}")

def najdi_arduino():
    for p in serial.tools.list_ports.comports():
        if "Arduino" in p.description or "ACM" in p.device or "USB" in p.device:
            return p.device
    return None

def main():
    bezpecny_zapis() # Vytvoří výchozí soubor
    port = najdi_arduino()
    
    if not port:
        port = "/dev/ttyACM0"
    
    try:
        ser = serial.Serial(port, 9600, timeout=1)
        print(f"✅ Arduino připojeno na {port}.")
        
        while True:
            if ser.in_waiting > 0:
                povel = ser.readline().decode('utf-8').strip()
                
                if povel == "COIN":
                    kiosk_state["coins_celkem"] += 1
                    bezpecny_zapis()
                elif povel == "BTN:LEFT":
                    kiosk_state["btn_left"] += 1
                    bezpecny_zapis()
                elif povel == "BTN:RIGHT":
                    kiosk_state["btn_right"] += 1
                    bezpecny_zapis()
                elif povel == "BTN:CONFIRM":
                    kiosk_state["btn_confirm"] += 1
                    bezpecny_zapis()
                    
            time.sleep(0.01)
            
    except Exception as e:
        print(f"❌ Chyba komunikace: {e}")

if __name__ == "__main__":
    main()
import serial
import serial.tools.list_ports
import time
import json
import platform
import os

###############################
# Vysvětlení
###############################
# Tento skript komunikuje se zařízení NV10 (bankovkový validátor od Innovative Technology)
# prostřednictvím sériového protokolu SIO – "Serial Input/Output".
#
# Zařízení se používá v režimu ESCROW (úschova), který umožňuje, aby
# bankovka byla nejprve detekována a podržena, dokud software nerozhodne,
# zda ji má přijmout (vložit do zásobníku) nebo vrátit zpět uživateli.
#
# ---------------------------------------------------------------
# 🔧 PRINCIP KOMUNIKACE
# ---------------------------------------------------------------
# NV10 je připojen přes sériový port (např. /dev/ttyUSB0 nebo COM3)
# a pracuje s rychlostí 300 Bd (v SIO režimu, 8N2, žádná parita).
#
# Komunikace probíhá výměnou jednoduchých jednoparametrových bajtových příkazů.
# Python odesílá jednotlivé příkazy jako byte hodnoty, např.:
#   ser.write(bytes([184]))   # aktivace akceptoru
#
# NV10 pak odpovídá také jedním bytem (např. 1–16 = přijatá bankovka,
# 172 = přijetí, 173 = odmítnutí, 182 = status, appip3 install pyserialod.).
#
# ---------------------------------------------------------------
# 🧩 ZÁKLADNÍ PRINCIP ESCROW REŽIMU
# ---------------------------------------------------------------
# Escrow (úschova) je stav, kdy zařízení zachytí bankovku,
# ale fyzicky ji zatím NEvloží do zásobníku.
#
# Průběh typické transakce:
# 1️⃣ Uživatel vloží bankovku.
# 2️⃣ NV10 odešle kód kanálu (např. 1, 2, 3...) podle rozpoznané hodnoty.
# 3️⃣ Bankovka je fyzicky držena v mechanice – čeká na rozhodnutí.
# 4️⃣ Software musí odpovědět:
#      • 172 → ACCEPT – přijmout bankovku (vložit do stackeru)
#      • 173 → REJECT – odmítnout bankovku (vrátit zpět uživateli)
# 5️⃣ NV10 poté pošle potvrzení výsledku (např. 172 – přijatá, nebo 70 – přerušeno).
#
# Tímto způsobem je zaručeno, že žádná bankovka nebude započítána vícekrát,
# dokud neproběhne fyzické vložení a potvrzení.
#
# ---------------------------------------------------------------
# ⚙️ HLAVNÍ PŘÍKAZY ODESÍLANÉ DO ZAŘÍZENÍ
# ---------------------------------------------------------------
# 170 → Enable serial escrow mode (zapne escrow režim)
# 171 → Disable escrow mode
# 172 → Přijmout bankovku v úschově (ACCEPT)
# 173 → Odmítnout bankovku v úschově (REJECT)
# 182 → Vyžádání stavu (status dotaz)
# 184 → Aktivuje akceptor (Enable all channels)
# 185 → Deaktivuje akceptor (Disable all channels)
# 190 → Deaktivuje časový limit escrow
# 191 → Aktivuje časový limit escrow
# 192 → Požádá o verzi firmwaru
# 193 → Požádá o verzi datasetu (měnové rozpoznávání)
#
# ---------------------------------------------------------------
# 📩 KÓDY PŘIJÍMANÉ OD ZAŘÍZENÍ
# ---------------------------------------------------------------
# NV10 odpovídá vždy jediným bajtem, který označuje stav nebo událost:
#
#  1–16 → Rozpoznaná bankovka (kanál podle hodnoty)
#   5   → Vrácení bankovky
#  20   → Neznámá bankovka (neodpovídá žádnému kanálu)
#  30   → Mechanismus se pohybuje pomalu
#  40   → Pokus o přetažení bankovky (stringing)
#  50   → Odmítnutí podezřelé bankovky (fraudní kanál)
#  60   → Zásobník plný nebo zaseknutý
#  70   → Přerušena úschova (uživatel vytáhl bankovku)
#  80   → Bankovka byla pravděpodobně odebrána při uvolnění zaseknutí
# 120   → Validator zaneprázdněn
# 121   → Validator volný
# 170   → Escrow režim aktivován
# 171   → Escrow režim deaktivován
# 172   → Bankovka přijata
# 173   → Bankovka odmítnuta
# 182   → Status / potvrzení
# 184   → Akceptor povolen
# 185   → Akceptor zakázán
# 190   → Escrow timeout vypnut
# 191   → Escrow timeout zapnut
# 192   → Odpověď na žádost o firmware
# 193   → Odpověď na žádost o dataset
# 255   → Chyba příkazu (Command error)
#
# ---------------------------------------------------------------
# 💵 MAPOVÁNÍ BANKOVEK
# ---------------------------------------------------------------
# Každý kanál (1–16) může představovat jinou hodnotu podle měnového datasetu
# nahraného v zařízení (např. CZK, PYG, EUR...).
#
# V Python kódu je mapování uvedeno ručně, např.:
# banknotes = {1: 100, 2: 200, 3: 500, 4: 1000, 5: 2000, 6: 5000}
#
# Toto mapování lze změnit podle aktuálně nahraného datasetu NV10.
#
# ---------------------------------------------------------------
# ⚠️ DŮLEŽITÉ POZNÁMKY
# ---------------------------------------------------------------
# • SIO režim (300 Bd, 8N2) je jiný než SSP, ccTalk nebo MDB.
#   Kódy z těchto protokolů nelze zaměňovat!
# • NV10 má vlastní logiku – při zapnutí musí být vždy aktivován (184)
#   a zapnut escrow režim (170), jinak nereaguje na bankovky.
#
# ---------------------------------------------------------------
# 🧠 STRUČNÉ SHRNUTÍ
# ---------------------------------------------------------------
# 1. Skript inicializuje NV10 a zapne escrow režim.
# 2. Po vložení bankovky zařízení pošle kód kanálu (např. 1 = 100 Kč).
# 3. Skript rozhodne, zda bankovku přijme (172) nebo odmítne (173).
# 4. Kredit se bezpečně uloží do JSON souboru, který čte webové rozhraní.


###############################
# NASTAVENÍ
###############################
USE_EXACT_VID_PID = True
EXPECTED_VID = 0x0403  # FTDI
EXPECTED_PID = 0x6001  # FT232R

# Cesty k souborům
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CREDIT_FILE = os.path.join(BASE_DIR, "credit.json")
CREDIT_FILE_TMP = os.path.join(BASE_DIR, "credit.tmp.json")

###############################
# PROMĚNNÉ
###############################
ser = None
escrow_value = 0

###############################
# 💾 BEZPEČNÁ SPRÁVA KREDITU (ATOMIC WRITE)
###############################
def load_credit():
    """Načte aktuální kredit z JSON souboru."""
    try:
        with open(CREDIT_FILE, "r") as f:
            data = json.load(f)
            return data.get("credit", 0)
    except (FileNotFoundError, json.JSONDecodeError):
        return 0

def save_credit(new_credit_value):
    """
    Uloží kredit bezpečně pomocí dočasného souboru, 
    aby nedošlo ke kolizi, pokud zrovna čte/zapisuje PHP.
    """
    try:
        # Zápis do dočasného souboru
        with open(CREDIT_FILE_TMP, "w") as f:
            json.dump({"credit": new_credit_value}, f)
        # Atomické přesunutí (přepíše originál bez rizika poškození)
        os.replace(CREDIT_FILE_TMP, CREDIT_FILE)
    except Exception as e:
        print(f"❌ Chyba při ukládání kreditu: {e}")

def bill(value):
    """Přečte aktuální stav z webu, přičte bankovku a uloží."""
    current_credit = load_credit()
    new_credit = current_credit + value
    save_credit(new_credit)
    print(f"💰 PŘIPSÁNO: {value} Kč. Aktuální kredit na webu: {new_credit} Kč")

###############################
# 🔍 HLEDÁNÍ PORTU
###############################
def find_nv10_port(keyword="FTDI"):
    """Najde správný COM/ttyUSB port napříč Windows a Linuxem."""
    ports = list(serial.tools.list_ports.comports())
    for p in ports:
        desc = p.description if p.description else ""
        manu = p.manufacturer if p.manufacturer else ""
        name_ = p.name if p.name else ""
        
        if USE_EXACT_VID_PID:
            if (p.vid == EXPECTED_VID) and (p.pid == EXPECTED_PID):
                print(f"🔍 Nalezen NV10 port (VID/PID): {p.device}")
                return p.device
        else:
            if (keyword in desc) or (keyword in manu) or (keyword in name_):
                print(f"🔍 Nalezen NV10 port (Klíčové slovo): {p.device}")
                return p.device
    return None

###############################
# 🔌 INICIALIZACE NV10
###############################
def setup_nv10():
    global ser
    try:
        ser.write(bytes([184]))  # Acceptor enabled
        print("📤 Odesláno: Acceptor enabled (184)")
        ser.write(bytes([170]))  # Enable escrow mode
        print("📤 Odesláno: Enable serial escrow mode (170)")
        ser.write(bytes([191]))  # Verify acceptor
        print("📤 Odesláno: Verify acceptor (191)")
        print("✅ NV10 inicializován a připraven přijímat bankovky.")
        time.sleep(1)
    except Exception as e:
        print(f"❌ Chyba při inicializaci NV10: {e}")

###############################
# 🔄 HLAVNÍ SMYČKA ČTENÍ
###############################
def loop_nv10():
    global escrow_value
    print("⏳ Naslouchám validátoru... Pro ukončení stiskni CTRL+C")
    
    # Mapa bankovek (Kč)
    banknotes = {
        1: 100,
        2: 200,
        3: 500,
        4: 1000,
        5: 2000,
        6: 5000
    }

    while True:
        try:
            if ser and ser.in_waiting > 0:
                byte_in = ser.read(1)[0]
                
                # Pokud to není jen běžný ping/status, vypišeme to
                if byte_in not in [182, 121]: 
                    print(f"\n📥 Přijato: {byte_in}")

                # 1. ROZPOZNÁNA BANKOVKA V ÚSCHOVĚ (ESCROW)
                if byte_in in banknotes:
                    escrow_value = banknotes[byte_in]
                    print(f"💵 Detekována bankovka {escrow_value} Kč. Odesílám ACCEPT (172)...")
                    ser.write(bytes([172]))  # Přijmout
                
                # 2. POTVRZENÍ O FYZICKÉM PŘIJETÍ BANKOVKY
                elif byte_in == 172:
                    if escrow_value > 0:
                        print(f"✅ Bankovka {escrow_value} Kč úspěšně vtažena do zásobníku.")
                        bill(escrow_value)
                        escrow_value = 0
                
                # 3. CHYBOVÉ A STAVOVÉ KÓDY DLE SIO
                elif byte_in == 5:
                    print("📢 Vrácení bankovky (kód 5).")
                elif byte_in == 20:
                    print("📢 Neznámá bankovka (kód 20).")
                elif byte_in == 30:
                    print("📢 Mechanismus se pohybuje pomalu (kód 30).")
                elif byte_in == 40:
                    print("⚠️ Pokus o podvod - přetažení bankovky! (kód 40).")
                elif byte_in == 50:
                    print("⚠️ Podezřelá bankovka odmítnuta (kód 50).")
                elif byte_in == 60:
                    print("❌ Zásobník je plný nebo zaseknutý! (kód 60).")
                elif byte_in == 70:
                    print("❌ Přerušena úschova, bankovka se vrací (kód 70).")
                    escrow_value = 0
                elif byte_in == 80:
                    print("📢 Bankovka odebrána po uvolnění zaseknutí (kód 80).")
                elif byte_in == 173:
                    print("❌ Bankovka odmítnuta softwarem (kód 173).")
                    escrow_value = 0
                elif byte_in == 255:
                    print("⚠️ Chyba příkazu (kód 255).")

            time.sleep(0.05)
            
        except Exception as e:
            print(f"❌ Chyba při komunikaci: {e}")
            time.sleep(2) # Zpomalíme smyčku, pokud došlo k chybě (např. odpojený kabel)

###############################
# 🚀 START PROGRAMU
###############################
def main():
    global ser

    # Detekce OS pro logování
    os_name = platform.system()
    print(f"🖥️ Detekován operační systém: {os_name}")

    # Ujistíme se, že existuje počáteční soubor
    if not os.path.exists(CREDIT_FILE):
        save_credit(0)
        print("📄 Vytvořen nový soubor credit.json s hodnotou 0.")

    # Najití a otevření portu
    port = find_nv10_port()
    if not port:
        print("❌ Nenalezen žádný sériový port pro NV10. Zkontroluj zapojení USB.")
        return

    try:
        ser = serial.Serial(port, baudrate=300, bytesize=serial.EIGHTBITS,
                            parity=serial.PARITY_NONE, stopbits=serial.STOPBITS_TWO, timeout=1)
        print(f"✅ Port {port} úspěšně otevřen.")
    except Exception as e:
        print(f"❌ Chyba při otevírání sériového portu {port}: {e}")
        return

    # Spuštění komunikace
    setup_nv10()
    
    # Protože už nepoužíváme Flask, zavoláme loop přímo v hlavním vlákně
    try:
        loop_nv10()
    except KeyboardInterrupt:
        print("\n🛑 Program ukončen uživatelem.")
        if ser:
            ser.close()

if __name__ == "__main__":
    main()
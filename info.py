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
# 172 = přijetí, 173 = odmítnutí, 182 = status, apod.).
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
# • Pokud zařízení posílá opakovaně stejné kódy, znamená to buď
#   neukončenou úschovu, nebo chybnou sekvenci příkazů.
# • Při testování vždy vypínej debug mód Flasku (jinak se port COM může zamknout).
#
# ---------------------------------------------------------------
# 🧠 STRUČNÉ SHRNUTÍ
# ---------------------------------------------------------------
# 1. Skript inicializuje NV10 a zapne escrow režim.
# 2. Po vložení bankovky zařízení pošle kód kanálu (např. 1 = 100 Kč).
# 3. Skript rozhodne, zda bankovku přijme (172) nebo odmítne (173).
# 4. Po přijetí je částka převedena na čas (TIME_PER_KC).
# 5. Kredit se uloží do JSON souboru, který čte webové rozhraní.
#
# Díky tomuto postupu je možné bezpečně používat bankovkový validátor
# pro herní automaty, dary, nebo interaktivní projekty bez rizika chybného účtování.


# https://www.coinoperatorshop.com/de/ obchood kde koupi nV10
# https://www.coinoperatorshop.com/de/geldverarbeitung/Banknoten-pruefen-zaehlen-ausgeben/Banknotenleser/Leser/Banknotenpruefer-NV10-USB.html
# https://www.coinoperatorshop.com/de/geldverarbeitung/Banknoten-pruefen-zaehlen-ausgeben/Banknotenleser/Interface---Kabel-1650/IF17-Interface-Converter-IF-17.html

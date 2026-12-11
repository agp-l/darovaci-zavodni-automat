<?php
// Nastavíme hlavičku odpovědi na JSON (jedná se o API endpoint pro JavaScript)
header('Content-Type: application/json');

$file = 'credit.json';

// Otevřeme soubor pro zápis ('w' = smaže předchozí obsah a připraví na nový)
$fp = fopen($file, 'w');

if ($fp) {
    // Pokusíme se získat exkluzivní zámek (LOCK_EX), aby do souboru ve stejný moment nezasahoval Python
    if (flock($fp, LOCK_EX)) {
        
        // Zápis čistého JSONu s nulovým kreditem
        $data = ['credit' => 0];
        fwrite($fp, json_encode($data));
        
        // Uvolnění zámku, aby mohl Python (mincovník) opět zapisovat nové bankovky
        flock($fp, LOCK_UN);
        
        // Odpověď pro JavaScript, že se vše povedlo
        echo json_encode(['status' => 'success', 'message' => 'Kredit byl úspěšně vynulován.']);
    } else {
        // Pokud je soubor zrovna zamčený Pythonem, vypíšeme chybu
        http_response_code(500);
        echo json_encode(['status' => 'error', 'message' => 'Soubor je právě používán (uzamčen) jiným procesem.']);
    }
    
    // Bezpečné zavření souboru
    fclose($fp);
} else {
    // Pokud soubor z nějakého důvodu (např. chybějící práva) nelze otevřít
    http_response_code(500);
    echo json_encode(['status' => 'error', 'message' => 'Nelze otevřít soubor credit.json.']);
}
?>
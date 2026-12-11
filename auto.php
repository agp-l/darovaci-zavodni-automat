<!DOCTYPE html>
<html lang="cs">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>RC Autodrom - Aréna Startomat</title>
    <style>
        :root {
            --bg-dark: #121212;
            --bg-panel: #1e1e1e;
            --text-main: #ffffff;
            --accent-cyan: #00FFFF;
            --accent-red: #00FFFF;
            
            /* Čisté barvy s rámečkem pro Flat Tlačítka */
            --btn-danger: #dc3545;  /* Červená - Předchozí */
            --btn-warning: #ffc107; /* Žlutá - Investovat */
            --btn-success: #28a745; /* Zelená - Další */
        }

        body {
            margin: 0;
            padding: 0;
            background-color: var(--bg-dark);
            color: var(--text-main);
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            display: flex;
            height: 100vh;
            overflow: hidden;
            user-select: none;
        }

        /* --- LEVÝ BOČNÍ PANEL (Informace pro děti) --- */
        .sidebar {
            width: 280px;
            background-color: var(--bg-panel);
            border-right: 2px solid #333;
            display: flex;
            flex-direction: column;
            padding: 20px;
            z-index: 10;
        }

        .model-img {
            max-width: 100%;
            height: auto;
            border-radius: 8px;
            margin-bottom: 20px;
            box-shadow: 0 4px 10px rgba(0,0,0,0.5);
        }

        .brand h2 { margin: 0; font-size: 20px; text-transform: uppercase; color: #00FFFF; }
        .brand p { margin: 5px 0 20px 0; color: #aaa; font-style: italic; font-size: 13px; }

        .spec-list {
            list-style: none;
            padding: 0;
            margin: 0;
            font-size: 14px;
            color: #ccc;
        }
        .spec-list li { margin-bottom: 10px; padding-left: 20px; position: relative; }
        .spec-list li::before { content: '✓'; position: absolute; left: 0; color: var(--accent-cyan); font-weight: bold; }
        .spec-list li strong { color: var(--text-main); }

        .credit-box {
            text-align: center;
            background: rgba(0, 255, 255, 0.03);
            border: 2px solid var(--accent-cyan);
            border-radius: 8px;
            padding: 15px;
            margin-top: auto;
        }
        .credit-box h2 { margin-top: 5px; font-size: 12px; color: #00FFFF; text-transform: uppercase; }
        .credit-value { font-size: 46px; margin-top: 12px; font-weight: bold; color: var(--accent-cyan); line-height: 1; }

        /* --- HLAVNÍ PLOCHA --- */
        .main-area {
            flex-grow: 1;
            display: flex;
            flex-direction: column;
            padding: 20px;
        }

        /* Nápis nad budíky */
        .model-header {
            text-align: center;
            font-size: 28px;
            font-weight: 900;
            text-transform: uppercase;
            letter-spacing: 2px;
            color: #ddd;
            margin-bottom: 20px;
            border-bottom: 2px solid #333;
            padding-bottom: 10px;
        }

        .cars-grid {
            display: grid;
            grid-template-columns: 1fr 1fr;
            grid-template-rows: 1fr 1fr;
            gap: 15px;
            flex-grow: 1;
        }

        .car-card {
            background: #1a1a1a;
            border: 2px solid #333;
            border-radius: 12px;
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            position: relative;
            transition: all 0.2s;
        }

        .car-card.active { border-color: var(--accent-cyan); background: #222; transform: scale(1.02); }

        .car-name { position: absolute; top: 12px; left: 15px; font-size: 18px; font-weight: bold; color: #666; text-transform: uppercase; }
        .car-card.active .car-name { color: var(--text-main); }

        .car-status { position: absolute; top: 12px; right: 15px; font-size: 13px; font-weight: bold; text-transform: uppercase; }
        .status-off { color: #555; }
        .status-on { color: var(--accent-cyan); }

        /* Integrovaný SVG Budík + Ceník + Health Bar */
        .speedometer { width: 280px; height: 280px; margin-top: 5px; }
        .speedometer svg { width: 100%; height: 100%; overflow: visible; }
        
        .dial-track { fill: none; stroke: #333; stroke-width: 15; stroke-linecap: round; }
        .health-bar { fill: none; stroke: var(--accent-cyan); stroke-width: 15; stroke-linecap: round; transition: stroke-dashoffset 1s linear; }
        
        /* Červená ručička přesně uprostřed - mechanismus otáčení přes JS */
        .needle { fill: var(--accent-red); filter: drop-shadow(0 2px 3px rgba(0,0,0,0.5)); }
        .needle-pivot { fill: #111; stroke: var(--accent-red); stroke-width: 2; }

        .digital-display { fill: var(--text-main); font-family: 'Courier New', monospace; font-size: 22px; font-weight: bold; text-anchor: middle; }

        /* --- ČISTÁ FLAT TLAČÍTKA S BORDEREM --- */
        .hw-buttons-panel {
    display: flex;
    justify-content: center;
    align-items: center;
    gap: 30px;
    padding-top: 15px;
    height: 120px; /* Zvětšeno, aby se tam kulatá tlačítka pohodlně vešla */
}

.hw-btn {
    display: flex;
    justify-content: center;
    align-items: center;
    width: 80px;  /* Šířka musí být stejná jako výška */
    height: 80px; /* Výška musí být stejná jako šířka */
    background: transparent;
    border: 3px solid #ffffff; /* Rámeček, aby byl kruh vidět */
    color: #ffffff; /* Barva textu */
    font-size: 10px;
    font-weight: bold;
    text-align: center; /* Pojistka pro vycentrování, pokud by se text zalomil na více řádků */
    text-transform: uppercase;
    letter-spacing: 1px;
    border-radius: 50%; /* 50 % zaručí vždy dokonalý kruh */
    transition: all 0.1s;
    cursor: pointer;
}


        #btn-left { border: 3px solid var(--btn-danger); color: var(--btn-danger); }
        #btn-confirm { border: 3px solid var(--btn-warning); color: var(--btn-warning); }
        #btn-right { border: 3px solid var(--btn-success); color: var(--btn-success); }

        /* Invertování barev po stisknutí (plná barva) */
        #btn-left.pressed { background: var(--btn-danger); color: #fff; }
        #btn-confirm.pressed { background: var(--btn-warning); color: #000; }
        #btn-right.pressed { background: var(--btn-success); color: #fff; }

        /* Speciální nápis pro reset klávesy K */
        .reset-hint { position: fixed; bottom: 5px; right: 10px; font-size: 10px; color: #444; }

    </style>
</head>
<body>

    <aside class="sidebar">
        <img src="auto.jpg" alt="Arrma Big Rock" class="model-img">

        <div class="brand">
            <h2>Arrma Big Rock</h2>
            <p>1/10 Pick-up monster pro děti</p>
        </div>

        <ul class="spec-list">
            <li><strong>Brutální síla:</strong> Výkonný střídavý motor BLX</li>
            <li><strong>Šílená rychlost:</strong> Až <strong>80 km/h</strong> na asfaltu</li>
            <li><strong>Náhon 4WD:</strong> Překoná jakýkoli terén v aréně</li>
            <li><strong>Odolnost:</strong> Olejové tlumiče a DSC stabilizace</li>
            <li><strong>Detail:</strong> Detailní a pevná karoserie Pick-up</li>
        </ul>

        <div class="credit-box">
         
            <div class="credit-value"><span id="globalCredit">0</span> Kč</div>
               <h2>Vložené peníze</h2>
           <!-- <div style="font-size: 11px; color: #888; margin-top: 5px;">Vyberte auto a stiskněte žluté tlačítko POUŽÍT</div>-->
        </div>

          
    </aside>

    <main class="main-area">

        <div class="cars-grid" id="carsContainer">
            </div>
   <div class="hw-buttons-panel">
            <div class="hw-btn" id="btn-left">Předchozí auto</div>
            <div class="hw-btn" id="btn-confirm">použít peníze</div>
            <div class="hw-btn" id="btn-right">Další auto</div>
        </div>
   
    </main>

    <div class="reset-hint">Klávesa K = Konec/Vynulovat čas vybraného auta</div>

 <script src="script_NV10_mincovnik_webovka.js"></script>
</body>
</html>
// ==========================================
        // HLAVNÍ NASTAVENÍ AUTOMATU
        // ==========================================
        const HODINOVA_SAZBA = 200; // Hodinová sazba pro naplnění Health Baru
        const TOTAL_CARS = 4;       
        // ==========================================

        const MAX_GAUGE_TIME = 3600; // 1 Hodina = Plný budík a ručička nadoraz
        const SECONDS_PER_KC = Math.floor(MAX_GAUGE_TIME / HODINOVA_SAZBA);
        
        let globalCredit = 0; 
        let activeCarIndex = 1;

        let lastKioskState = { coins_celkem: 0, btn_left: 0, btn_right: 0, btn_confirm: 0 };

        let cars = {
            1: { time: 0, isRunning: false },
            2: { time: 0, isRunning: false },
            3: { time: 0, isRunning: false },
            4: { time: 0, isRunning: false }
        };

        // Klávesa C = coin, K = konec/reset
        const KEYS = { LEFT: ['arrowleft', 'a'], RIGHT: ['arrowright', 'd'], CONFIRM: ['enter', 'e'], COIN: ['c'], RESET: ['k'] };

        // Středové body SVG budíku
        const cx = 150;
        const cy = 150;

        // --- GENERACE BUDÍKŮ A MECHANISMU RUČIČEK ---
        function createGaugeSVG(carId) {
            const radius = 100;
            const dashArray = 2 * Math.PI * radius * 0.75;

            let dialLabels = '';
            const intervals = [0.25, 0.5, 0.75, 1.0];

            intervals.forEach(pct => {
                let amount = Math.round(HODINOVA_SAZBA * pct); 
                let minutes = Math.round(60 * pct);            
                let angleDeg = -135 + (pct * 270);
                let angleRad = (angleDeg - 90) * Math.PI / 180;

                let lx1 = cx + 88 * Math.cos(angleRad);
                let ly1 = cy + 88 * Math.sin(angleRad);
                let lx2 = cx + 112 * Math.cos(angleRad);
                let ly2 = cy + 112 * Math.sin(angleRad);

                let tx = cx + 130 * Math.cos(angleRad);
                let ty = cy + 130 * Math.sin(angleRad);

                dialLabels += `<line x1="${lx1}" y1="${ly1}" x2="${lx2}" y2="${ly2}" stroke="#444" stroke-width="2" stroke-linecap="round" />`;
                dialLabels += `<text x="${tx}" y="${ty-8}" fill="#888" font-size="11" font-weight="bold" text-anchor="middle">${minutes} min</text>`;
                dialLabels += `<text x="${tx}" y="${ty+10}" fill="#00FFFF" font-size="13" font-weight="bold" text-anchor="middle">${amount} Kč</text>`;
            });

            return `
                <div class="car-card" id="car${carId}">
                    <div class="car-name">Auto ${carId}</div>
                    <div class="car-status status-off" id="status${carId}">VYPNUTO</div>
                    
                    <div class="speedometer">
                        <svg viewBox="0 0 300 300">
                            <circle cx="${cx}" cy="${cy}" r="${radius}" class="dial-track" 
                                stroke-dasharray="${dashArray} 1000" transform="rotate(135 ${cx} ${cy})" />
                            
                            <circle id="health${carId}" cx="${cx}" cy="${cy}" r="${radius}" class="health-bar" 
                                stroke-dasharray="${dashArray} 1000" stroke-dashoffset="${dashArray}" transform="rotate(135 ${cx} ${cy})" />

                            ${dialLabels}

                            <text x="${cx}" y="235" class="digital-display" id="time${carId}">00:00:00</text>

                            <g id="needleGroup${carId}">
                                <polygon points="${cx-4},${cy} ${cx+4},${cy} ${cx},${cy-75}" class="needle" />
                                <circle cx="${cx}" cy="${cy}" r="8" class="needle-pivot" />
                            </g>
                        </svg>
                    </div>
                </div>
            `;
        }

        function initCars() {
            const container = document.getElementById('carsContainer');
            for (let i = 1; i <= TOTAL_CARS; i++) {
                container.innerHTML += createGaugeSVG(i);
            }
        }

        // --- LOGIKA MECHANISMU A VYKRESLOVÁNÍ UI ---
        function formatTime(totalSeconds) {
            const h = Math.floor(totalSeconds / 3600);
            const m = Math.floor((totalSeconds % 3600) / 60);
            const s = totalSeconds % 60;
            return h.toString().padStart(2, '0') + ':' + m.toString().padStart(2, '0') + ':' + s.toString().padStart(2, '0');
        }

        function updateUI() {
            document.getElementById('globalCredit').textContent = globalCredit;
            
            const radius = 100;
            const fullDashOffset = 2 * Math.PI * radius * 0.75;

            for (let i = 1; i <= TOTAL_CARS; i++) {
                const card = document.getElementById('car' + i);
                const status = document.getElementById('status' + i);
                const timeText = document.getElementById('time' + i);
                const needleGroup = document.getElementById('needleGroup' + i);
                const healthBar = document.getElementById('health' + i);
                
                if (i === activeCarIndex) card.classList.add('active');
                else card.classList.remove('active');

                timeText.textContent = formatTime(cars[i].time);

                let percentage = cars[i].time / MAX_GAUGE_TIME;
                if (percentage > 1) percentage = 1; 

                const currentOffset = fullDashOffset - (percentage * fullDashOffset);
                healthBar.style.strokeDashoffset = currentOffset;

                const angle = -135 + (percentage * 270);
                needleGroup.setAttribute('transform', 'rotate(' + angle + ' ' + cx + ' ' + cy + ')');

                if (cars[i].time <= 0) {
                    status.textContent = "VYPNUTO";
                    status.className = "car-status status-off";
                    healthBar.style.stroke = "#444"; 
                } else {
                    status.textContent = "JÍZDA";
                    status.className = "car-status status-on";
                    healthBar.style.stroke = "var(--accent-cyan)";
                }
            }
        }

        // --- ODPOČET A HARDWARE RELÉ ---
        setInterval(() => {
            let needsUpdate = false;
            for (let i = 1; i <= TOTAL_CARS; i++) {
                if (cars[i].isRunning && cars[i].time > 0) {
                    cars[i].time--;
                    needsUpdate = true;
                    if (cars[i].time === 0) {
                        cars[i].isRunning = false;
                        vypnoutRele(i);
                    }
                }
            }
            if (needsUpdate) updateUI();
        }, 1000);

        function zapnoutRele(carId) { console.log('[HARDWARE] ZAPNUTO relé pro auto ' + carId); }
        function vypnoutRele(carId) { console.log('[HARDWARE] VYPNUTO relé pro auto ' + carId); }

        // --- ANIMACE TLAČÍTEK A VSTUPY Z HW ---
        function animateButton(id) {
            const btn = document.getElementById(id);
            if (!btn) return;
            btn.classList.add('pressed');
            setTimeout(() => btn.classList.remove('pressed'), 100);
        }

        window.addEventListener('keydown', (e) => {
            const key = e.key.toLowerCase();
            if ([' ', 'arrowup', 'arrowdown', 'arrowleft', 'arrowright'].includes(key)) e.preventDefault();

            if (KEYS.LEFT.includes(key)) {
                animateButton('btn-left');
                activeCarIndex = activeCarIndex > 1 ? activeCarIndex - 1 : TOTAL_CARS;
                updateUI();
            }

            if (KEYS.RIGHT.includes(key)) {
                animateButton('btn-right');
                activeCarIndex = activeCarIndex < TOTAL_CARS ? activeCarIndex + 1 : 1;
                updateUI();
            }

            if (KEYS.COIN.includes(key)) {
                globalCredit += 1;
                updateUI();
            }

            if (KEYS.CONFIRM.includes(key)) {
                animateButton('btn-confirm');
                if (globalCredit > 0) {
                    cars[activeCarIndex].time += globalCredit * SECONDS_PER_KC;
                    globalCredit = 0;
                    
                    if (!cars[activeCarIndex].isRunning) {
                        cars[activeCarIndex].isRunning = true;
                        zapnoutRele(activeCarIndex);
                    }
                    updateUI();
                }
            }

            if (KEYS.RESET.includes(key)) {
                if (cars[activeCarIndex].time > 0) {
                    console.log(`[LOG] Vynulování času pro Auto ${activeCarIndex}`);
                    cars[activeCarIndex].time = 0;
                    cars[activeCarIndex].isRunning = false;
                    vypnoutRele(activeCarIndex); 
                    updateUI();
                }
            }
        });

        // ==========================================
        // SYSTÉM A: BANKOVKY
        // ==========================================
        async function checkNV10() {
            try {
                const timestamp = new Date().getTime();
                const response = await fetch(`credit.json?t=${timestamp}`, { cache: "no-store" });
                const data = await response.json();
                
                if (data.credit > 0) {
                    globalCredit += data.credit; 
                    updateUI(); 
                    
                    await fetch('clear_credit.php'); 
                }
            } catch (err) {}
        }
        setInterval(checkNV10, 1000); 

        // ==========================================
        // SYSTÉM B: MINCE A TLAČÍTKA
        // ==========================================
        async function checkHardware() {
            try {
                const timestamp = new Date().getTime();
                const response = await fetch(`hw_stav.json?t=${timestamp}`, { cache: "no-store" });
                const data = await response.json();
                let uiNeedsUpdate = false;

                if (data.coins_celkem > lastKioskState.coins_celkem) {
                    const noveMince = data.coins_celkem - lastKioskState.coins_celkem;
                    globalCredit += noveMince;
                    uiNeedsUpdate = true;
                }

                if (data.btn_left > lastKioskState.btn_left) {
                    animateButton('btn-left');
                    activeCarIndex = activeCarIndex > 1 ? activeCarIndex - 1 : TOTAL_CARS;
                    uiNeedsUpdate = true;
                }

                if (data.btn_right > lastKioskState.btn_right) {
                    animateButton('btn-right');
                    activeCarIndex = activeCarIndex < TOTAL_CARS ? activeCarIndex + 1 : 1;
                    uiNeedsUpdate = true;
                }

                if (data.btn_confirm > lastKioskState.btn_confirm) {
                    animateButton('btn-confirm');
                    if (globalCredit > 0) {
                        cars[activeCarIndex].time += globalCredit * SECONDS_PER_KC;
                        globalCredit = 0;
                        
                        if (!cars[activeCarIndex].isRunning) {
                            cars[activeCarIndex].isRunning = true;
                            zapnoutRele(activeCarIndex);
                        }
                    }
                    uiNeedsUpdate = true;
                }

                lastKioskState = data; 

                if (uiNeedsUpdate) {
                    updateUI(); 
                }

            } catch (err) {}
        }
        setInterval(checkHardware, 100); 

        // --- INICIALIZACE ---
        initCars();
        updateUI();
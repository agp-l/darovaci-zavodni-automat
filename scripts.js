// script.js

// ✅ Automatické načtení jména JSON souboru z HTML značky body
const projectFile = document.body.dataset.projectFile;
let userCredit = 0;

        /**
         * 🕹️ Gamepad + Klávesnice (Arduino Keyboard) ovládání tlačítek
         * Klávesy: Z = předchozí (červené), I = investovat (žluté), D = další (zelené)
         * 
         * 
         * 🔴 Tlačítko 1 → Z  🟡 Tlačítko 2 → I   🟢 Tlačítko 3 → D
         */
function handleInputs() {
    const gamepads = navigator.getGamepads();
    if (gamepads[0]) {
        const gp = gamepads[0];
        if (gp.buttons[0].pressed) document.querySelector("a.btn-warning")?.click(); // investovat
        if (gp.buttons[1].pressed) document.querySelector("a.btn-danger")?.click();  // předchozí
        if (gp.buttons[3].pressed) document.querySelector("a.btn-success")?.click(); // další
    }
    setTimeout(handleInputs, 100);
}

document.addEventListener("keydown", (e) => {
    const key = e.key.toLowerCase();
    if (key === "i") {
        document.querySelector("a.btn-warning, a.btn-primary")?.click();
    } else if (key === "z") {
        document.querySelector("a.btn-danger")?.click();
    } else if (key === "d") {
        document.querySelector("a.btn-success")?.click();
    }
});

window.addEventListener("load", handleInputs);


// ==========================================
// 💰 LOGIKA KREDITU A PROJEKTU
// ==========================================
async function updateCredit() {
    try {
        let res = await fetch("credit.json?t=" + Date.now());
        if (!res.ok) throw new Error("Soubor credit.json nenalezen");
        let data = await res.json();
        userCredit = data.credit || 0;
        document.getElementById("credit").textContent = userCredit;
    } catch (err) {
        console.error("Nepodařilo se načíst kredit:", err);
    }
}

async function updateProject() {
    try {
        let res = await fetch(projectFile + "?t=" + Date.now());
        if (!res.ok) throw new Error("Soubor projektu nenalezen");
        let data = await res.json();
        let collected = data.collected || 0;
        let target = data.target || 20000;
        
        document.getElementById("collected").textContent = collected;
        
        // Ošetření chyby z minula – změníme cílovou částku jen, pokud element existuje
        const targetEl = document.getElementById("target");
        if (targetEl) {
            targetEl.textContent = target;
        }

        // Progress bar
        let bar = document.querySelector(".progress-bar");
        if (bar) {
            let percent = Math.min((collected / target) * 100, 100);
            bar.style.width = percent + "%";
            bar.setAttribute("aria-valuenow", percent);
        }
    } catch (err) {
        console.error("Nepodařilo se načíst projekt:", err);
    }
}

// Investice
document.getElementById("investBtn").addEventListener("click", async () => {
    if (userCredit > 0) {
        try {
            let res = await fetch("save_project.php", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ project: projectFile })
            });
            await res.json();
            
            await updateCredit();
            await updateProject();
        } catch (err) {
            console.error("Chyba při investici:", err);
        }
    } else {
        // Žluté bliknutí, pokud není kredit
        const creditBox = document.querySelector(".border.border-secondary");
        if (creditBox) {
            let i = 0;
            const blink = setInterval(() => {
                creditBox.style.backgroundColor = (i % 2 === 0) ? "#fff3cd" : "";
                i++;
                if (i > 5) {
                    clearInterval(blink);
                    creditBox.style.backgroundColor = "";
                }
            }, 200);
        }
    }
});

// Pravidelná aktualizace
setInterval(updateCredit, 2000);
setInterval(updateProject, 5000);

// První spuštění
updateCredit();
updateProject();



// ==========================================
// 🌍 GLOBÁLNÍ MOTTA STARTOMATU
// ==========================================
const mottos = [
    "Proměňte peníze v dobré skutky a velké nápady.",
    "Vložte bankovku. Vyberte srdcem. Změňte realitu.",
    "Změňte sny ve skutečnost. Podpořte dobrý nápad.",
    "Nastartujte změnu. Vyberte projekt. Tvořte s námi lepší svět.",
];

let mottoIndex = 0;
const mottoElement = document.getElementById("globalMotto");

if (mottoElement) {
    // Každých 5 vteřin (5000 ms) se text změní (odpovídá to CSS animaci fadeInOut)
    setInterval(() => {
        mottoIndex = (mottoIndex + 1) % mottos.length;
        mottoElement.textContent = mottos[mottoIndex];
    }, 5000);
}
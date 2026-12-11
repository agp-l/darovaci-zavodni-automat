<?php
ini_set('display_errors', 1);
error_reporting(E_ALL);

header('Content-Type: application/json');

$creditFile = __DIR__ . "/credit.json";

// Získání názvu projektu z POST
$inputRaw = file_get_contents("php://input");
$input = json_decode($inputRaw, true);

if (!$input || !isset($input["project"])) {
    echo json_encode(["status" => "error", "message" => "Chybí parametr 'project'", "input" => $inputRaw]);
    exit;
}

$projectFile = __DIR__ . "/" . basename($input["project"]);

// Načti stav kreditu
if (!file_exists($creditFile)) {
    echo json_encode(["status" => "error", "message" => "Soubor credit.json nenalezen"]);
    exit;
}

$creditData = json_decode(file_get_contents($creditFile), true);
$credit = isset($creditData["credit"]) ? (int)$creditData["credit"] : 0;

// Načti projekt
if (!file_exists($projectFile)) {
    $projectData = ["collected" => 0, "target" => 6000];
} else {
    $projectData = json_decode(file_get_contents($projectFile), true);
    if (!$projectData) {
        $projectData = ["collected" => 0, "target" => 6000];
    }
}

if ($credit > 0) {
    // Přičti kredit do projektu
    $projectData["collected"] += $credit;

    // Ulož projekt
    file_put_contents($projectFile, json_encode($projectData, JSON_PRETTY_PRINT));

    // Vynuluj kredit
    $creditData = ["credit" => 0];
    file_put_contents($creditFile, json_encode($creditData, JSON_PRETTY_PRINT));

    echo json_encode([
        "status" => "ok",
        "invested" => $credit,
        "project" => basename($projectFile),
        "collected" => $projectData["collected"]
    ]);
} else {
    echo json_encode(["status" => "fail", "message" => "Žádný kredit k investování"]);
}

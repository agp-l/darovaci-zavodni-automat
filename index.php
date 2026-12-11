<?php
// Načtení databáze projektů
include 'projects.php';

// Zjistíme, jaký projekt chce uživatel vidět (výchozí je první z pole - lektor)
$project_keys = array_keys($projects);
$current_id = isset($_GET['id']) && isset($projects[$_GET['id']]) ? $_GET['id'] : $project_keys[0];
$project = $projects[$current_id];

// Zjistíme index aktuálního projektu pro tlačítka Předchozí/Další
$current_index = array_search($current_id, $project_keys);
$total_projects = count($project_keys);

// Automatický výpočet ID pro navigaci (kruhový posun)
$prev_id = $project_keys[($current_index - 1 + $total_projects) % $total_projects];
$next_id = $project_keys[($current_index + 1) % $total_projects];
?>
<!DOCTYPE html>
<html lang="cs">
<head>
    <meta charset="utf-8" />
    <title><?= htmlspecialchars($project['page_title']) ?></title>
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <link rel="shortcut icon" href="favicon.ico" />

    <link rel="stylesheet" href="font/css/fontawesome.css">
    <link rel="stylesheet" href="font/css/solid.css">
    <link rel="stylesheet" href="font/css/regular.css">
    <link rel="stylesheet" href="font/css/brands.css"> 
    <link rel="stylesheet" href="style.css">
    <link href="bootstrap/css/bootstrap.min.css" rel="stylesheet" />
</head>
<body data-project-file="<?= htmlspecialchars($project['json_file']) ?>">
    
    <div class="startomat-brand">
        <span>STARTOMAT</span>
    </div>

    <main>
        <div class="container pb-5">

            <!-- PŮVODNÍ HORNÍ SLIDER (Ponechán dle tvého kódu) -->
            <div class="container my-1 mt-4"> 
                <div id="carouselExampleDark" class="carousel carousel-dark slide" data-bs-ride="carousel">
                    <div class="carousel-indicators">
                        <?php foreach($project['carousel_texts'] as $index => $text): ?>
                            <button type="button" data-bs-target="#carouselExampleDark" data-bs-slide-to="<?= $index ?>" class="<?= $index === 0 ? 'active' : '' ?>"></button>
                        <?php endforeach; ?>
                    </div>
                    <div class="carousel-inner">
                        <?php foreach($project['carousel_texts'] as $index => $text): ?>
                            <div class="carousel-item <?= $index === 0 ? 'active' : '' ?>" data-bs-interval="7000">
                                <div style="min-height: 200px;">
                                    <div class="carousel-caption d-block">
                                        <h1><?= htmlspecialchars($text[0]) ?></h1>
                                        <p class="lead mb-4"><?= htmlspecialchars($text[1]) ?></p>
                                    </div>
                                </div>
                            </div>
                        <?php endforeach; ?>
                    </div>
                </div>
            </div>

            <!-- SPODNÍ ČÁST (FOTKY + POPIS) -->
            <div class="row g-5 align-items-start mt-0">
                <div class="col-md-6">
                    <!-- Přidáno position-relative, aby přes to mohl plavat motto-box -->
                    
                    <div id="carouselExampleIndicators" class="carousel slide position-relative" data-bs-ride="carousel">
                        
                    
                    <ol class="carousel-indicators" style="bottom: 70px; z-index: 15;">
                            <?php foreach($project['carousel_images'] as $index => $img): ?>
                                <li data-bs-target="#carouselExampleIndicators" data-bs-slide-to="<?= $index ?>" class="<?= $index === 0 ? 'active' : '' ?>"></li>
                            <?php endforeach; ?>
                        </ol>
                        
                        
                        <div class="carousel-inner rounded shadow-sm">
                            <?php foreach($project['carousel_images'] as $index => $img): ?>
                                <div class="carousel-item <?= $index === 0 ? 'active' : '' ?>">
                                    <img src="image/<?= htmlspecialchars($img) ?>" class="d-block w-100" alt="Slide <?= $index + 1 ?>" />
                                </div>
                            <?php endforeach; ?>
                        </div>

                        <!-- 
                            MOTTO BOX: Je nyní MIMO smyčku obrázků. 
                            Bude jen jeden a díky CSS se vznáší nad měnícími se fotkami. 
                        -->
                               <div class="motto-box">
                            <h4 class="text-white fw-bold mb-0">
                                <span id="globalMotto" class="motto-text d-inline-block">Proměňte peníze v dobré skutky a velké nápady.</span>
                            </h4>
                        </div>
                     

                        <a class="carousel-control-prev" href="#carouselExampleIndicators" role="button" data-bs-slide="prev" style="z-index: 15;">
                            <span class="carousel-control-prev-icon" aria-hidden="true"></span>
                        </a>
                        <a class="carousel-control-next" href="#carouselExampleIndicators" role="button" data-bs-slide="next" style="z-index: 15;">
                            <span class="carousel-control-next-icon" aria-hidden="true"></span>
                        </a>
                    </div>
                </div>

                <!-- PRAVÁ STRANA: TEXTY A KREDIT -->
                <div class="col-md-6 p-5 zubaty-ramecek position-relative rounded" style="background-color: #fdfaf4">
                    <h3 class="text-black mb-3"><?= htmlspecialchars($project['heading']) ?></h3>
                    <p class="mb-2"><?= htmlspecialchars($project['desc_1']) ?></p>
                    <p class="mb-5"><?= htmlspecialchars($project['desc_2']) ?></p>

                    <div class="progress mb-3 shadow-sm" role="progressbar" aria-valuenow="0" aria-valuemin="0" aria-valuemax="100">
                        <div class="progress-bar progress-bar-striped progress-bar-animated bg-warning" style="width: 0%"></div>
                    </div>

                    <h4 class="text-black">
                        Společně jsme pomohli již za <i class="fas fa-heart text-warning"></i> <span id="collected" class="fw-bold fs-4">0</span> Kč
                    </h4>
                    <h3 class="text-muted text-black small mt-2">
                        <?= $project['stats_text'] ?>
                    </h3>
                </div>
            </div>
        </div>

         <div class="d-flex justify-content-center align-items-center mx-2">
            <div class="border border-secondary rounded p-2 d-inline-block mx-2">
                <b>Vloženo: <span id="credit">0</span> Kč </b>
            </div>
            
            <a href="index.php?id=<?= $prev_id ?>" class="btn btn-danger mx-2"><i class="fas fa-angle-left"></i> předchozí projekt</a>
            
            <a class="btn btn-warning text-white" id="investBtn"><?= htmlspecialchars($project['btn_text']) ?></a>

            <a href="index.php?id=<?= $next_id ?>" class="btn btn-success mx-2">další projekt <i class="fas fa-angle-right"></i></a>
        </div>
    </main>

    <script src="bootstrap/js/bootstrap.bundle.min.js"></script>
    <script src="scripts.js"></script>
</body>
</html>
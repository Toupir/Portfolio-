# Determine python command
# On Linux/Mac often python3, on Windows python.
# Assume python is in path.
$pythonCmd = "python3" 
if (!(Get-Command $pythonCmd -ErrorAction SilentlyContinue)) {
    $pythonCmd = "python"
}

Write-Output "=== Outil de Reporting SAÉ 1.05 ==="

# Etape 1 : Selection du dossier
Write-Output "[1/3] Sélection du répertoire..."
$repertoire_base = & $pythonCmd src/scripts/select_dir.py
$repertoire_base = $repertoire_base.Trim()

if (-not $repertoire_base) {
    Write-Output "Erreur : Aucun répertoire sélectionné."
    exit
}

if (Test-Path $repertoire_base) {
    Write-Output "Répertoire cible : $repertoire_base"
    
    # Etape 2 : Analyse
    Write-Output "[2/3] Analyse des fichiers en cours..."
    & $pythonCmd src/scripts/analyze_dir.py "$repertoire_base"
    
    if (Test-Path "gros_fichiers.json") {
        # Etape 3 : Affichage
        Write-Output "[3/3] Lancement de l'interface graphique..."
        & $pythonCmd main.py "gros_fichiers.json" "$repertoire_base"
    } else {
        Write-Output "Erreur : Le fichier JSON n'a pas été généré."
    }
    
} else {
    Write-Output "Erreur : Le répertoire $repertoire_base n'existe pas."
}

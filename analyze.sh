#!/bin/bash

# Configuration
PYTHON_CMD="python3"

echo "=== Outil de Reporting SAÉ 1.05 (Linux) ==="

# 1. Sélection du répertoire
echo "[1/3] Sélection du répertoire..."
REPO_BASE=$($PYTHON_CMD src/scripts/select_dir.py)

# Check if REPO_BASE is empty
if [ -z "$REPO_BASE" ]; then
    echo "Erreur : Aucun répertoire sélectionné ou fermeture de la fenêtre."
    exit 1
fi

echo "Répertoire cible : $REPO_BASE"

# 2. Analyse
echo "[2/3] Analyse des fichiers en cours..."
$PYTHON_CMD src/scripts/analyze_dir.py "$REPO_BASE"

# 3. Affichage
if [ -f "gros_fichiers.json" ]; then
    echo "[3/3] Lancement de l'interface graphique..."
    $PYTHON_CMD main.py "gros_fichiers.json" "$REPO_BASE"
else
    echo "Erreur : Le fichier JSON n'a pas été généré."
fi

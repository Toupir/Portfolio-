import sys
import json
import random
from PyQt5.QtWidgets import QApplication, QFileDialog
from PyQt5.QtGui import QColor

# Import provided classes
from src.gui.Creation_Onglets import Onglets
from src.gui.Creation_Camembert import Camembert
from src.gui.Creation_Legendes import Legendes
from src.gui.Creation_Boutons import Boutons

NB_LEGENDES_PAR_PAGE = 25

def generer_couleurs(nb):
    couleurs = []
    for _ in range(nb):
        # Generating random colors
        couleurs.append(QColor(random.randint(0, 255), random.randint(0, 255), random.randint(0, 255)))
    return couleurs

class ApplicationManager:
    def __init__(self, json_file, repertoire_base):
        self.json_file = json_file
        self.repertoire_base = repertoire_base
        self.liste_fichiers = self.charger_donnees()
        # Generate enough colors
        self.liste_couleurs = generer_couleurs(max(len(self.liste_fichiers), 100))
        self.fenetre = None
        self.pages_legendes = [] # List to hold Legendes objects

    def charger_donnees(self):
        try:
            with open(self.json_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            print(f"Erreur chargement JSON: {e}")
            return []

    def creation_script_suppression(self):
        # Generate the PowerShell script
        script_path = "delete_files.ps1"
        print(f"Génération du script {script_path}...")
        
        lines = []
        # Header text
        lines.append('Write-Output "Script PowerShell pour supprimer des fichiers sans confirmation"')
        lines.append('Write-Output "Attention : cette suppression est définitivement ..."')
        lines.append('$reponse = Read-Host "Veuillez confirmer la suppression de tous ces fichiers : (OUI)"')
        lines.append('if ($reponse -eq "OUI") {')
        lines.append('    $confirmation = Read-Host "Etes-vous bien certain(e) ? (OUI)"')
        lines.append('    if ($confirmation -eq "OUI") {')
        
        count = 0
        # Check all legend pages for checked boxes
        for page_legende in self.pages_legendes:
            etats = page_legende.recupere_etats_case_a_cocher()
            start_index = page_legende.num_legende_start
            
            for i, is_checked in enumerate(etats):
                if is_checked:
                    idx = start_index + i
                    if idx < len(self.liste_fichiers):
                        file_path = self.liste_fichiers[idx][0]
                        # PowerShell command
                        lines.append(f'        Remove-Item -Path "{file_path}" -Force')
                        count += 1

        lines.append('    } else {')
        lines.append('        Write-Output "Opération annulée..."')
        lines.append('    }')
        lines.append('} else {')
        lines.append('    Write-Output "Opération annulée..."')
        lines.append('}')
        
        with open(script_path, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))
            
        print(f"Script généré avec {count} fichiers à supprimer.")

    def run(self):
        app = QApplication(sys.argv)
            
        self.fenetre = Onglets()
        
        # 1. Camembert
        if self.liste_fichiers:
            cam = Camembert(self.liste_fichiers, self.liste_couleurs)
            layout_cam = cam.dessine_camembert()
            self.fenetre.add_onglet("Camembert", layout_cam)
            
            # 2. Legendes (Multiple pages)
            num_files = len(self.liste_fichiers)
            # Calculate pages needed
            num_pages = (num_files + NB_LEGENDES_PAR_PAGE - 1) // NB_LEGENDES_PAR_PAGE
            
            for p in range(num_pages):
                start_idx = p * NB_LEGENDES_PAR_PAGE
                leg = Legendes(self.liste_fichiers, self.liste_couleurs, start_idx)
                self.pages_legendes.append(leg)
                
                layout_leg = leg.dessine_legendes()
                self.fenetre.add_onglet(f"Légende {p + 1}", layout_leg)
                
        # 3. IHM / Boutons
        boutons = Boutons(self.repertoire_base, self.creation_script_suppression)
        layout_boutons = boutons.dessine_boutons()
        self.fenetre.add_onglet("IHM", layout_boutons)
        
        self.fenetre.show()
        sys.exit(app.exec_())

if __name__ == "__main__":
    
    json_path = "gros_fichiers.json"
    repo_base = "Repertoire Par Defaut"
    
    if len(sys.argv) > 1:
        json_path = sys.argv[1]
    
    if len(sys.argv) > 2:
        repo_base = sys.argv[2]
            
    manager = ApplicationManager(json_path, repo_base)
    manager.run()

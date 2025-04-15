import os
from bs4 import BeautifulSoup

css_code = """
    body {
        background-color: #212529;
    }
    .card, #mynetwork {
        border: none;
    }
    canvas {
        border: 1px solid #aaa; /* Remplace #color par une vraie couleur */
        border-radius: 15px;
    }
</style>
"""

css_code_2 = """
    html {
        background-color: #212529;
    }
</style>
"""

# Dossier contenant les fichiers HTML (à adapter)
folder_path = input("Indiquez le chemin absolu du dossier contenant les fichiers HTML : ")

# Parcourt tous les fichiers du dossier
for filename in os.listdir(folder_path):
    if filename.endswith(".html"):
        file_path = os.path.join(folder_path, filename)

        # Lire le fichier HTML
        with open(file_path, "r", encoding="utf-8") as file:
            soup = BeautifulSoup(file, "html.parser")

        # Trouver la balise <body>
        body = soup.body
        if body:
            # Ajouter le style à la fin du body
            style_tag = soup.new_tag("style")
            style_tag.string = css_code.strip()
            body.append(style_tag)

            # Écrire les modifications dans le fichier
            with open(file_path, "w", encoding="utf-8") as file:
                file.write(str(soup.prettify()))
        print(file_path)

print("✅ Styles ajoutés proprement aux fichiers HTML.")

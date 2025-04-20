document.documentElement.setAttribute('data-bs-theme', 'dark');

// Récupération des <tbody> des trois tableaux
const tbody1 = document.querySelector('.subtable-1 tbody');
const tbody2 = document.querySelector('.subtable-2 tbody');
const tbody3 = document.querySelector('.subtable-3 tbody');

// Conversion en tableau de paires [id, nom]
const entries = Object.entries(walletexplorer);

// Calcul des tailles
const total = entries.length;
const size = Math.ceil(total / 3); // arrondi vers le haut pour ne rien perdre

// Découpe en 3 tiers
const firstPart = entries.slice(0, size);
const secondPart = entries.slice(size, size * 2);
const thirdPart = entries.slice(size * 2);

// Fonction d’insertion dans un tableau HTML
function fillTable(tbody, data) {
  data.forEach(([id, nom]) => {
    const row = document.createElement('tr');
    row.innerHTML = `
      <td>${id}</td>
      <td>${nom}</td>
    `;
    tbody.appendChild(row);
  });
}

// Insertion dans les 3 tableaux
fillTable(tbody1, firstPart);
fillTable(tbody2, secondPart);
fillTable(tbody3, thirdPart);
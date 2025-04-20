document.documentElement.setAttribute('data-bs-theme', 'dark');

const $dropdownItems = document.querySelectorAll('.frequency-select .dropdown-item');
const $dropdownButton = document.querySelector('.frequency-select .dropdown-toggle');
const $dateSelector = document.querySelector('input[type="date"]');
const $iframe = document.querySelector('iframe');
const $linkButton = document.querySelector('.link-btn');
const $alertInfo = document.querySelector('.alert-primary');
const $alertSuccess = document.querySelector('.alert-success');
const $alertDanger = document.querySelector('.alert-danger');

let periodicityState = "Général";
let link = ``;

$dropdownItems.forEach($item => {
    $item.addEventListener('click', function () {
        $dropdownButton.innerHTML = `<i class="bi bi-calendar3"></i> ${this.textContent}`;
        periodicityState = this.textContent;
        updateContent();
    });
});

const checkPageExists = async (url) => {
    try {
        const response = await fetch(`https://projet.xyldia.fr/proxy.php?url=${encodeURIComponent(url)}`, { method: 'HEAD' });
        return response.ok;
    } catch (error) {
        return false;
    }
};

const updateContent = async function () {
    if (periodicityState === undefined) {
        $linkButton.classList.toggle("d-none", true);
        $iframe.classList.toggle("d-none", true);
        $alertSuccess.classList.toggle("d-none", true);
        $alertInfo.classList.toggle("d-none", false);
        $alertDanger.classList.toggle("d-none", true);
        return;
    }
    let url = undefined;
    const value = $dateSelector.value;
    switch (periodicityState) {
        case "Général":
            url = `https://www.projet.xyldia.fr/graphs/3/heatmap_general.html`
            break;
        case "Mensuel":
            url = `https://www.projet.xyldia.fr/graphs/3/month/heatmap_${value.replace('-', '_').slice(0, 7)}.html`
            break;
        case "Annuel":
            url = `https://www.projet.xyldia.fr/graphs/3/year/heatmap_${value.slice(0, 4)}.html`
            break;
        default:
            return;
    }
        
    if (!(await checkPageExists(url))) {
        $linkButton.classList.toggle("d-none", true);
        $iframe.classList.toggle("d-none", true);
        $alertSuccess.classList.toggle("d-none", true);
        $alertInfo.classList.toggle("d-none", true);
        $alertDanger.classList.toggle("d-none", false);
    }
    else {
        if(link !== url) {
            $iframe.src = url;
            $linkButton.href = url;
        }
        link = url;
        $linkButton.classList.toggle("d-none", false);
        $iframe.classList.toggle("d-none", false);
        $alertSuccess.classList.toggle("d-none", false);
        $alertInfo.classList.toggle("d-none", true);
        $alertDanger.classList.toggle("d-none", true);
    }
};

$dateSelector.addEventListener("change", updateContent);
updateContent();
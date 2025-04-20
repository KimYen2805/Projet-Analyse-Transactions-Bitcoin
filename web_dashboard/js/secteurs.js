document.documentElement.setAttribute('data-bs-theme', 'dark');

const $dateSelector = document.querySelector('input[type="date"]');
const $iframe = document.querySelector('iframe');
const $linkButton = document.querySelector('.link-btn');
const $alertInfo = document.querySelector('.alert-primary');
const $alertSuccess = document.querySelector('.alert-success');
const $alertDanger = document.querySelector('.alert-danger');

let link = undefined;

const checkPageExists = async (url) => {
    try {
        const response = await fetch(`https://projet.xyldia.fr/proxy.php?url=${encodeURIComponent(url)}`, { method: 'HEAD' });
        return response.ok;
    } catch (error) {
        return false;
    }
};

const updateContent = async function () {
    const value = $dateSelector.value;
    url = `https://www.projet.xyldia.fr/graphs/2/day/graph_${value}.html`
        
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

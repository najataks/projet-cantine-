// static/eleves/js/script.js

// Prevent double submission on add form
document.addEventListener('DOMContentLoaded', function() {
    const form = document.getElementById('eleveForm');
    if (form) {
        form.addEventListener('submit', function() {
            const button = this.querySelector('button');
            button.disabled = true;
            button.textContent = 'Ajout en cours...';
        });
    }

    // Live search on list page
    const searchInput = document.getElementById('searchInput');
    if (searchInput) {
        searchInput.addEventListener('keyup', function() {
            const filter = this.value.toLowerCase();
            const table = document.getElementById('elevesTable');
            const tr = table.getElementsByTagName('tr');

            for (let i = 1; i < tr.length; i++) {
                const td = tr[i].getElementsByTagName('td');
                let found = false;
                for (let j = 0; j < td.length; j++) {
                    if (td[j] && td[j].textContent.toLowerCase().indexOf(filter) > -1) {
                        found = true;
                    }
                }
                tr[i].style.display = found ? "" : "none";
            }
        });
    }

    // Auto-focus first input on add page
    const firstInput = document.querySelector('input[type="text"]');
    if (firstInput) firstInput.focus();
});
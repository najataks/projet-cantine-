// حساب المجموع في صفحة إنشاء الأمر
function updateTotal() {
    let total = 0;
    document.querySelectorAll('.repas-row').forEach(row => {
        const select = row.querySelector('.repas-select');
        const quantite = parseInt(row.querySelector('.quantite-input').value) || 0;
        const prix = parseFloat(select?.selectedOptions[0]?.dataset.prix) || 0;
        const ligneTotal = prix * quantite;

        const prixLigne = row.querySelector('.prix-ligne');
        if (prixLigne) {
            prixLigne.textContent = ligneTotal.toFixed(2) + ' DH';
        }
        total += ligneTotal;
    });

    const totalElement = document.getElementById('total-command');
    if (totalElement) {
        totalElement.textContent = total.toFixed(2);
    }
}

// إضافة سطر وجبة جديد
document.addEventListener('click', function(e) {
    if (e.target.closest('#add-repas')) {
        const container = document.getElementById('repas-container');
        if (!container) return;

        const prototype = container.querySelector('.repas-row');
        if (!prototype) return;

        const newRow = prototype.cloneNode(true);
        newRow.querySelector('.repas-select').value = '';
        newRow.querySelector('.quantite-input').value = 1;
        newRow.querySelector('.prix-ligne').textContent = '0.00 DH';

        container.appendChild(newRow);
        updateTotal();
    }

    // حذف سطر (ما نحذفش الأخير)
    if (e.target.closest('.remove-row')) {
        const rows = document.querySelectorAll('.repas-row');
        if (rows.length > 1) {
            e.target.closest('.repas-row').remove();
            updateTotal();
        }
    }
});

// تفعيل الـ animation لكل العناصر اللي عندها كلاس fade-up
document.addEventListener('DOMContentLoaded', function() {
    const elements = document.querySelectorAll('.fade-up');
    elements.forEach((el, index) => {
        setTimeout(() => {
            el.classList.add('visible');
        }, index * 150);
    });
});

// تحديث المجموع في الوقت الحقيقي
document.addEventListener('change', updateTotal);
document.addEventListener('input', updateTotal);

// تشغيل أول مرة
updateTotal();
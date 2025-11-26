document.addEventListener('DOMContentLoaded', function() {
    const downloadPdfBtn = document.getElementById('download-full-pdf');
    
    if (downloadPdfBtn) {
        downloadPdfBtn.addEventListener('click', function() {
            generateFullReportPDF();
        });
    }

    function generateFullReportPDF() {
        const originalText = downloadPdfBtn.innerHTML;
        downloadPdfBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Генерация PDF...';
        downloadPdfBtn.disabled = true;

        const element = document.getElementById('report-content');
        const opt = {
            margin: [15, 15, 15, 15],
            filename: `vibejam-final-report-${new Date().toISOString().split('T')[0]}.pdf`,
            image: { type: 'jpeg', quality: 0.98 },
            html2canvas: { 
                scale: 2,
                useCORS: true,
                logging: false,
                scrollY: -window.scrollY,
                width: element.scrollWidth,
                height: element.scrollHeight
            },
            jsPDF: { 
                unit: 'mm', 
                format: 'a4', 
                orientation: 'portrait' 
            },
            pagebreak: { mode: ['avoid-all', 'css', 'legacy'] }
        };

        html2pdf().set(opt).from(element).save().then(() => {
            downloadPdfBtn.innerHTML = originalText;
            downloadPdfBtn.disabled = false;
            showNotification('PDF успешно скачан!', 'success');
        }).catch(error => {
            console.error('PDF generation error:', error);
            downloadPdfBtn.innerHTML = originalText;
            downloadPdfBtn.disabled = false;
            showNotification('Ошибка при генерации PDF', 'error');
        });
    }

    function showNotification(message, type) {
        const notification = document.createElement('div');
        notification.style.cssText = `
            position: fixed;
            top: 20px;
            right: 20px;
            padding: 15px 20px;
            background: ${type === 'success' ? '#2ED573' : '#FF4757'};
            color: white;
            border-radius: 12px;
            box-shadow: 0 8px 25px rgba(0,0,0,0.15);
            z-index: 10000;
            animation: slideIn 0.3s ease;
            font-weight: 600;
        `;
        notification.textContent = message;
        
        document.body.appendChild(notification);
        
        setTimeout(() => {
            notification.style.animation = 'slideIn 0.3s ease reverse';
            setTimeout(() => {
                if (notification.parentNode) {
                    notification.parentNode.removeChild(notification);
                }
            }, 300);
        }, 3000);
    }
});
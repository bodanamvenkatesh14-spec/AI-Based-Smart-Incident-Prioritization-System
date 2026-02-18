/**
 * AI-Based Smart Incident Prioritization System
 * Frontend JavaScript
 */

document.addEventListener('DOMContentLoaded', function () {
    // Auto-dismiss flash messages after 5 seconds
    const flashMessages = document.querySelectorAll('.flash-message');
    flashMessages.forEach(function (msg) {
        setTimeout(function () {
            msg.style.animation = 'slideOut 0.4s ease forwards';
            setTimeout(function () { msg.remove(); }, 400);
        }, 5000);
    });

    // Add slide-out animation
    const style = document.createElement('style');
    style.textContent = '@keyframes slideOut { to { transform: translateX(100px); opacity: 0; } }';
    document.head.appendChild(style);

    // Animate score bars on scroll
    const scoreBars = document.querySelectorAll('.score-bar-fill');
    if (scoreBars.length > 0) {
        const observer = new IntersectionObserver(function (entries) {
            entries.forEach(function (entry) {
                if (entry.isIntersecting) {
                    entry.target.style.width = entry.target.style.width || '0%';
                    observer.unobserve(entry.target);
                }
            });
        }, { threshold: 0.1 });
        scoreBars.forEach(function (bar) { observer.observe(bar); });
    }

    // Add animation classes to elements on scroll
    const animateElements = document.querySelectorAll('.animate-in');
    if (animateElements.length > 0) {
        const animObserver = new IntersectionObserver(function (entries) {
            entries.forEach(function (entry) {
                if (entry.isIntersecting) {
                    entry.target.style.opacity = '1';
                    animObserver.unobserve(entry.target);
                }
            });
        }, { threshold: 0.05 });
        animateElements.forEach(function (el) { animObserver.observe(el); });
    }

    // Table row hover effect
    const tableRows = document.querySelectorAll('tbody tr');
    tableRows.forEach(function (row) {
        row.style.cursor = 'pointer';
    });

    // Form validation visual feedback
    const formInputs = document.querySelectorAll('.form-input, .form-textarea, .form-select');
    formInputs.forEach(function (input) {
        input.addEventListener('focus', function () {
            this.parentElement.classList.add('focused');
        });
        input.addEventListener('blur', function () {
            this.parentElement.classList.remove('focused');
        });
    });

    // Character counter for description textarea
    const descTextarea = document.getElementById('description');
    if (descTextarea) {
        const hint = descTextarea.parentElement.querySelector('.form-hint');
        if (hint) {
            descTextarea.addEventListener('input', function () {
                const len = this.value.length;
                const words = this.value.trim().split(/\s+/).filter(function (w) { return w; }).length;
                hint.textContent = words + ' words | More detail = better AI analysis';
            });
        }
    }

    console.log('🧠 AI-Based Smart Incident Prioritization System loaded');
});

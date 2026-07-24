/* ============================================
   SHACKLE ENTERPRISE - MAIN JAVASCRIPT
   ============================================ */

document.addEventListener('DOMContentLoaded', function () {

    // -----------------------------------------------
    // 1. Navbar scroll effect
    // -----------------------------------------------
    const navbar = document.getElementById('navbar');
    if (navbar) {
        window.addEventListener('scroll', () => {
            if (window.scrollY > 50) {
                navbar.classList.add('navbar-scrolled');
            } else {
                navbar.classList.remove('navbar-scrolled');
            }
        }, { passive: true });
    }

    // -----------------------------------------------
    // 2. Mobile menu toggle
    // -----------------------------------------------
    const navToggle = document.getElementById('nav-toggle');
    const mobileMenu = document.getElementById('mobile-menu');

    if (navToggle && mobileMenu) {
        navToggle.addEventListener('click', function () {
            navToggle.classList.toggle('open');
            mobileMenu.classList.toggle('open');
        });

        // Close mobile menu on link click
        document.querySelectorAll('.mobile-link, .mobile-btn').forEach(link => {
            link.addEventListener('click', () => {
                navToggle.classList.remove('open');
                mobileMenu.classList.remove('open');
            });
        });
    }

    // -----------------------------------------------
    // 3. Smooth scroll for anchor links
    // -----------------------------------------------
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function (e) {
            const target = document.querySelector(this.getAttribute('href'));
            if (target) {
                e.preventDefault();
                const offset = 80; // navbar height
                const top = target.getBoundingClientRect().top + window.pageYOffset - offset;
                window.scrollTo({ top, behavior: 'smooth' });
            }
        });
    });

    // -----------------------------------------------
    // 4. Intersection Observer for scroll animations
    // -----------------------------------------------
    const animatedEls = document.querySelectorAll('.animate-on-scroll');
    if (animatedEls.length > 0) {
        const observer = new IntersectionObserver((entries) => {
            entries.forEach((entry, i) => {
                if (entry.isIntersecting) {
                    // Staggered delay for sibling cards
                    const siblings = entry.target.parentElement
                        ? [...entry.target.parentElement.children].filter(c => c.classList.contains('animate-on-scroll'))
                        : [];
                    const index = siblings.indexOf(entry.target);
                    const delay = index * 80;

                    setTimeout(() => {
                        entry.target.classList.add('visible');
                    }, delay);

                    observer.unobserve(entry.target);
                }
            });
        }, {
            threshold: 0.1,
            rootMargin: '0px 0px -40px 0px',
        });

        animatedEls.forEach(el => observer.observe(el));
    }

    // -----------------------------------------------
    // 5. Auto-dismiss flash messages after 6 seconds
    // -----------------------------------------------
    const messagesContainer = document.getElementById('messages-container');
    if (messagesContainer) {
        const alerts = messagesContainer.querySelectorAll('.alert');
        alerts.forEach(alert => {
            setTimeout(() => {
                alert.style.transition = 'opacity 0.4s ease, transform 0.4s ease';
                alert.style.opacity = '0';
                alert.style.transform = 'translateX(100%)';
                setTimeout(() => alert.remove(), 400);
            }, 6000);
        });
    }

    // -----------------------------------------------
    // 6. Form loading state on submit
    // -----------------------------------------------
    function attachLoadingState(formId, btnId, loadingText) {
        const form = document.getElementById(formId);
        const btn = document.getElementById(btnId);
        if (form && btn) {
            form.addEventListener('submit', function () {
                const original = btn.textContent;
                btn.disabled = true;
                btn.textContent = loadingText;
                btn.style.opacity = '0.7';
                // Re-enable after 8s in case of error
                setTimeout(() => {
                    btn.disabled = false;
                    btn.textContent = original;
                    btn.style.opacity = '1';
                }, 8000);
            });
        }
    }

    attachLoadingState('consultation-form', 'consult-submit-btn', 'Sending...');
    attachLoadingState('contact-form', 'contact-submit-btn', 'Sending...');

    // -----------------------------------------------
    // 7. Animated counter for stat numbers
    // -----------------------------------------------
    function animateCounter(el, target, suffix = '') {
        let current = 0;
        const duration = 1500;
        const step = Math.ceil(target / (duration / 16));
        const timer = setInterval(() => {
            current += step;
            if (current >= target) {
                current = target;
                clearInterval(timer);
            }
            el.textContent = current + suffix;
        }, 16);
    }

    const statNumbers = document.querySelectorAll('.stat-number[data-target]');
    if (statNumbers.length > 0) {
        const statObserver = new IntersectionObserver((entries) => {
            entries.forEach(entry => {
                if (entry.isIntersecting) {
                    const el = entry.target;
                    const target = parseInt(el.dataset.target);
                    animateCounter(el, target, '+');
                    statObserver.unobserve(el);
                }
            });
        }, { threshold: 0.5 });

        statNumbers.forEach(el => statObserver.observe(el));
    }

});

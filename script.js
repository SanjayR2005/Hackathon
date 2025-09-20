// DOM elements
const navbar = document.querySelector('.navbar');
const navToggle = document.querySelector('.nav-toggle');
const navMenu = document.querySelector('.nav-menu');
const menuIndicator = document.querySelector('.menu-indicator');
const themeToggle = document.getElementById('themeToggle');
const uploadArea = document.getElementById('uploadArea');
const fileInput = document.getElementById('fileInput');
const processBtn = document.getElementById('processBtn');
const processButtonContainer = document.querySelector('.process-button-container');

// Initialize
document.addEventListener('DOMContentLoaded', function() {
    initTheme();
    initAnimations();
    setupEventListeners();
    setupIntersectionObserver();
    setupFileUpload();
});

// Theme management
function initTheme() {
    // Get saved theme or default to 'dark'
    const savedTheme = localStorage.getItem('theme') || 'dark';
    setTheme(savedTheme);
    
    // Theme toggle event listener
    if (themeToggle) {
        themeToggle.addEventListener('click', toggleTheme);
    }
}

function setTheme(theme) {
    document.documentElement.setAttribute('data-theme', theme);
    localStorage.setItem('theme', theme);
    
    // Update navbar scroll effect colors
    updateNavbarColors();
}

function toggleTheme() {
    const currentTheme = document.documentElement.getAttribute('data-theme');
    const newTheme = currentTheme === 'light' ? 'dark' : 'light';
    setTheme(newTheme);
    
    // Add a nice animation effect
    anime({
        targets: 'body',
        scale: [1, 0.98, 1],
        duration: 300,
        easing: 'easeOutQuad'
    });
}

function updateNavbarColors() {
    // Update navbar background colors based on theme
    const isDark = document.documentElement.getAttribute('data-theme') !== 'light';
    
    window.addEventListener('scroll', function() {
        const scrolled = window.scrollY > 100;
        if (isDark) {
            navbar.style.background = scrolled 
                ? 'color-mix(in srgb, #0a0a0a 98%, transparent)'
                : 'color-mix(in srgb, #0a0a0a 95%, transparent)';
            navbar.style.borderBottom = scrolled
                ? '1px solid rgba(102, 126, 234, 0.3)'
                : '1px solid rgba(255, 255, 255, 0.1)';
        } else {
            navbar.style.background = scrolled 
                ? 'color-mix(in srgb, #ffffff 98%, transparent)'
                : 'color-mix(in srgb, #ffffff 95%, transparent)';
            navbar.style.borderBottom = scrolled
                ? '1px solid rgba(102, 126, 234, 0.3)'
                : '1px solid rgba(0, 0, 0, 0.1)';
        }
    });
}

// Navigation animations and functionality
function setupEventListeners() {
    // Mobile navigation toggle
    navToggle.addEventListener('click', function() {
        navMenu.classList.toggle('active');
        navToggle.classList.toggle('active');
    });

    // Close mobile menu when clicking on a link
    document.querySelectorAll('.nav-link').forEach(link => {
        link.addEventListener('click', () => {
            navMenu.classList.remove('active');
            navToggle.classList.remove('active');
        });
    });

    // Menu indicator functionality (desktop only)
    if (menuIndicator) {
        menuIndicator.addEventListener('click', function() {
            navbar.classList.toggle('show');
        });
        
        menuIndicator.addEventListener('keydown', function(e) {
            if (e.key === 'Enter' || e.key === ' ') {
                e.preventDefault();
                navbar.classList.toggle('show');
            }
            if (e.key === 'Escape') {
                navbar.classList.remove('show');
            }
        });
        
        // Focus management
        menuIndicator.addEventListener('focus', function() {
            navbar.classList.add('show');
        });
        
        // Hide navbar when clicking outside
        document.addEventListener('click', function(e) {
            if (!navbar.contains(e.target) && !menuIndicator.contains(e.target)) {
                navbar.classList.remove('show');
            }
        });
        
        // Hide on escape key
        document.addEventListener('keydown', function(e) {
            if (e.key === 'Escape') {
                navbar.classList.remove('show');
                menuIndicator.blur();
            }
        });
    }

    // Navbar scroll effect is now handled in updateNavbarColors()

    // Smooth scroll for navigation links
    document.querySelectorAll('.nav-link').forEach(link => {
        link.addEventListener('click', function(e) {
            e.preventDefault();
            const targetId = this.getAttribute('href').substring(1);
            scrollToSection(targetId);
            // Hide navbar after navigation on desktop
            if (menuIndicator) {
                navbar.classList.remove('show');
            }
        });
    });
}

// Smooth scroll function
function scrollToSection(targetId) {
    const targetSection = document.getElementById(targetId);
    if (targetSection) {
        const offsetTop = targetSection.offsetTop - 80;
        window.scrollTo({
            top: offsetTop,
            behavior: 'smooth'
        });
    }
}

// Initial animations
function initAnimations() {
    // Ensure elements are visible first
    document.querySelectorAll('.title-line').forEach(el => {
        el.style.opacity = '0';
        el.style.transform = 'translateY(30px)';
    });
    
    document.querySelector('.hero-subtitle').style.opacity = '0';
    document.querySelector('.hero-subtitle').style.transform = 'translateY(20px)';
    
    document.querySelector('.hero-buttons').style.opacity = '0';
    document.querySelector('.hero-buttons').style.transform = 'translateY(20px)';
    
    document.querySelector('.hero-stats').style.opacity = '0';
    document.querySelector('.hero-stats').style.transform = 'translateY(30px)';

    // Simple timeout-based animation for reliability
    setTimeout(() => {
        // Hero title animation
        document.querySelectorAll('.title-line').forEach((line, index) => {
            setTimeout(() => {
                line.style.transition = 'all 0.8s cubic-bezier(0.4, 0, 0.2, 1)';
                line.style.opacity = '1';
                line.style.transform = 'translateY(0)';
            }, index * 200);
        });
        
        // Subtitle
        setTimeout(() => {
            const subtitle = document.querySelector('.hero-subtitle');
            subtitle.style.transition = 'all 0.6s ease-out';
            subtitle.style.opacity = '1';
            subtitle.style.transform = 'translateY(0)';
        }, 800);
        
        // Buttons
        setTimeout(() => {
            const buttons = document.querySelector('.hero-buttons');
            buttons.style.transition = 'all 0.6s ease-out';
            buttons.style.opacity = '1';
            buttons.style.transform = 'translateY(0)';
        }, 1200);
        
        // Stats
        setTimeout(() => {
            const stats = document.querySelector('.hero-stats');
            stats.style.transition = 'all 0.8s ease-out';
            stats.style.opacity = '1';
            stats.style.transform = 'translateY(0)';
        }, 1600);
        
        // Start counters
        setTimeout(() => {
            animateCounters();
        }, 2000);
    }, 100);
}

// Counter animation
function animateCounters() {
    document.querySelectorAll('.stat-number').forEach(counter => {
        const target = parseFloat(counter.getAttribute('data-count'));
        const isDecimal = target % 1 !== 0;
        
        anime({
            targets: counter,
            innerHTML: [0, target],
            duration: 2000,
            round: isDecimal ? 10 : 1,
            easing: 'easeOutExpo',
            update: function(anim) {
                if (isDecimal) {
                    counter.innerHTML = parseFloat(anim.animatables[0].target.innerHTML).toFixed(1);
                } else {
                    counter.innerHTML = Math.round(anim.animatables[0].target.innerHTML).toLocaleString();
                }
            }
        });
    });
}

// Intersection Observer for scroll animations
function setupIntersectionObserver() {
    const observerOptions = {
        threshold: 0.1,
        rootMargin: '0px 0px -50px 0px'
    };

    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                const element = entry.target;
                
                // Different animations based on element class
                if (element.classList.contains('section-header')) {
                    animateSectionHeader(element);
                } else if (element.classList.contains('step-item')) {
                    animateStepItem(element);
                } else if (element.classList.contains('feature-card')) {
                    animateFeatureCard(element);
                } else if (element.classList.contains('upload-area')) {
                    animateUploadArea(element);
                }
                
                observer.unobserve(element);
            }
        });
    }, observerOptions);

    // Observe elements
    document.querySelectorAll('.section-header, .step-item, .feature-card, .upload-area').forEach(el => {
        observer.observe(el);
    });
}

// Animation functions
function animateSectionHeader(element) {
    const title = element.querySelector('.section-title');
    const subtitle = element.querySelector('.section-subtitle');
    
    anime.timeline({
        easing: 'easeOutExpo'
    })
    .add({
        targets: title,
        translateY: [30, 0],
        opacity: [0, 1],
        duration: 800
    })
    .add({
        targets: subtitle,
        translateY: [20, 0],
        opacity: [0, 1],
        duration: 600
    }, '-=400');
}

function animateStepItem(element) {
    anime({
        targets: element,
        translateY: [50, 0],
        opacity: [0, 1],
        duration: 800,
        easing: 'easeOutExpo',
        delay: Math.random() * 200
    });
}

function animateFeatureCard(element) {
    anime({
        targets: element,
        translateY: [30, 0],
        opacity: [0, 1],
        scale: [0.9, 1],
        duration: 600,
        easing: 'easeOutExpo',
        delay: Math.random() * 300
    });
}

function animateUploadArea(element) {
    anime({
        targets: element,
        scale: [0.9, 1],
        opacity: [0, 1],
        duration: 800,
        easing: 'easeOutBack'
    });
}

// File upload functionality
function setupFileUpload() {
    let selectedFiles = [];

    // Drag and drop functionality
    uploadArea.addEventListener('dragover', function(e) {
        e.preventDefault();
        uploadArea.style.borderColor = '#667eea';
        uploadArea.style.transform = 'translateY(-5px)';
    });

    uploadArea.addEventListener('dragleave', function(e) {
        e.preventDefault();
        uploadArea.style.borderColor = 'rgba(255, 255, 255, 0.3)';
        uploadArea.style.transform = 'translateY(0)';
    });

    uploadArea.addEventListener('drop', function(e) {
        e.preventDefault();
        uploadArea.style.borderColor = 'rgba(255, 255, 255, 0.3)';
        uploadArea.style.transform = 'translateY(0)';
        
        const files = Array.from(e.dataTransfer.files);
        handleFiles(files);
    });

    // Click to select files
    uploadArea.addEventListener('click', function() {
        fileInput.click();
    });

    fileInput.addEventListener('change', function(e) {
        const files = Array.from(e.target.files);
        handleFiles(files);
    });

    // Process button functionality
    processBtn.addEventListener('click', function() {
        if (selectedFiles.length > 0) {
            processFiles(selectedFiles);
        }
    });

    function handleFiles(files) {
        const imageFiles = files.filter(file => file.type.startsWith('image/'));
        
        if (imageFiles.length === 0) {
            showNotification('Please select valid image files.', 'error');
            return;
        }

        selectedFiles = imageFiles;
        updateUploadArea(imageFiles);
        showProcessButton();
        showNotification(`${imageFiles.length} files selected for processing.`, 'success');
    }

    function updateUploadArea(files) {
        const uploadTitle = uploadArea.querySelector('.upload-title');
        const uploadDescription = uploadArea.querySelector('.upload-description');
        
        uploadTitle.textContent = `${files.length} files selected`;
        uploadDescription.textContent = 'Click process to begin evaluation';
        
        // Animate the change
        anime({
            targets: [uploadTitle, uploadDescription],
            scale: [1.05, 1],
            duration: 300,
            easing: 'easeOutBack'
        });
    }

    function showProcessButton() {
        processButtonContainer.style.display = 'block';
        anime({
            targets: processButtonContainer,
            opacity: [0, 1],
            translateY: [30, 0],
            duration: 600,
            easing: 'easeOutExpo'
        });
    }

    function processFiles(files) {
        // Show processing animation
        showProcessingAnimation();
        
        // Create FormData for file upload
        const formData = new FormData();
        files.forEach((file, index) => {
            formData.append(`file_${index}`, file);
        });

        // Simulate processing time (replace with actual backend call)
        setTimeout(() => {
            // Redirect to Streamlit app for processing
            window.open('/streamlit', '_blank');
            hideProcessingAnimation();
        }, 2000);
    }

    function showProcessingAnimation() {
        const processingOverlay = document.createElement('div');
        processingOverlay.className = 'processing-overlay';
        processingOverlay.innerHTML = `
            <div class="processing-content">
                <div class="processing-spinner"></div>
                <h3>Processing your OMR sheets...</h3>
                <p>Please wait while we analyze your answer sheets</p>
            </div>
        `;
        
        // Add CSS for processing overlay
        const style = document.createElement('style');
        style.textContent = `
            .processing-overlay {
                position: fixed;
                top: 0;
                left: 0;
                width: 100%;
                height: 100%;
                background: rgba(10, 10, 10, 0.95);
                backdrop-filter: blur(10px);
                display: flex;
                align-items: center;
                justify-content: center;
                z-index: 9999;
                opacity: 0;
            }
            
            .processing-content {
                text-align: center;
                color: white;
            }
            
            .processing-spinner {
                width: 60px;
                height: 60px;
                border: 3px solid rgba(255, 255, 255, 0.3);
                border-top: 3px solid #667eea;
                border-radius: 50%;
                margin: 0 auto 2rem auto;
                animation: spin 1s linear infinite;
            }
            
            @keyframes spin {
                0% { transform: rotate(0deg); }
                100% { transform: rotate(360deg); }
            }
        `;
        
        document.head.appendChild(style);
        document.body.appendChild(processingOverlay);
        
        anime({
            targets: processingOverlay,
            opacity: [0, 1],
            duration: 300
        });
        
        // Store reference for cleanup
        window.currentProcessingOverlay = processingOverlay;
    }

    function hideProcessingAnimation() {
        if (window.currentProcessingOverlay) {
            anime({
                targets: window.currentProcessingOverlay,
                opacity: [1, 0],
                duration: 300,
                complete: () => {
                    document.body.removeChild(window.currentProcessingOverlay);
                    window.currentProcessingOverlay = null;
                }
            });
        }
    }

    function showNotification(message, type = 'info') {
        const notification = document.createElement('div');
        notification.className = `notification notification-${type}`;
        notification.textContent = message;
        
        // Add CSS for notifications
        const style = document.createElement('style');
        style.textContent = `
            .notification {
                position: fixed;
                top: 100px;
                right: 20px;
                padding: 1rem 2rem;
                border-radius: 8px;
                color: white;
                font-weight: 500;
                z-index: 1000;
                transform: translateX(400px);
                opacity: 0;
            }
            
            .notification-success {
                background: linear-gradient(135deg, #10b981, #059669);
            }
            
            .notification-error {
                background: linear-gradient(135deg, #ef4444, #dc2626);
            }
            
            .notification-info {
                background: linear-gradient(135deg, #667eea, #764ba2);
            }
        `;
        
        if (!document.querySelector('style[data-notifications]')) {
            style.setAttribute('data-notifications', 'true');
            document.head.appendChild(style);
        }
        
        document.body.appendChild(notification);
        
        // Animate in
        anime({
            targets: notification,
            translateX: [400, 0],
            opacity: [0, 1],
            duration: 500,
            easing: 'easeOutExpo'
        });
        
        // Auto remove after 3 seconds
        setTimeout(() => {
            anime({
                targets: notification,
                translateX: [0, 400],
                opacity: [1, 0],
                duration: 300,
                complete: () => {
                    if (notification.parentNode) {
                        document.body.removeChild(notification);
                    }
                }
            });
        }, 3000);
    }
}

// Utility functions
function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

// Enhanced hover effects for interactive elements
document.addEventListener('DOMContentLoaded', function() {
    // Add hover effects to cards
    const cards = document.querySelectorAll('.step-item, .feature-card');
    
    cards.forEach(card => {
        card.addEventListener('mouseenter', function() {
            anime({
                targets: this,
                scale: 1.02,
                duration: 300,
                easing: 'easeOutQuad'
            });
        });
        
        card.addEventListener('mouseleave', function() {
            anime({
                targets: this,
                scale: 1,
                duration: 300,
                easing: 'easeOutQuad'
            });
        });
    });

    // Add particle effect on button hover
    const buttons = document.querySelectorAll('.btn-primary, .btn-upload, .btn-process');
    
    buttons.forEach(button => {
        button.addEventListener('mouseenter', function() {
            createParticles(this);
        });
    });
});

function createParticles(element) {
    const rect = element.getBoundingClientRect();
    const particles = [];
    
    for (let i = 0; i < 6; i++) {
        const particle = document.createElement('div');
        particle.className = 'particle';
        particle.style.cssText = `
            position: absolute;
            width: 4px;
            height: 4px;
            background: linear-gradient(45deg, #667eea, #764ba2);
            border-radius: 50%;
            pointer-events: none;
            z-index: 9999;
            left: ${rect.left + rect.width / 2}px;
            top: ${rect.top + rect.height / 2}px;
        `;
        
        document.body.appendChild(particle);
        particles.push(particle);
    }
    
    anime({
        targets: particles,
        translateX: () => anime.random(-50, 50),
        translateY: () => anime.random(-50, 50),
        scale: [0, 1, 0],
        opacity: [0, 1, 0],
        duration: 800,
        easing: 'easeOutExpo',
        complete: () => {
            particles.forEach(particle => {
                if (particle.parentNode) {
                    document.body.removeChild(particle);
                }
            });
        }
    });
}
// Основные функции для интернет-магазина с мобильной оптимизацией
document.addEventListener('DOMContentLoaded', function() {
    // Инициализация всех компонентов
    initializeMobileMenu();
    initializeTouchEvents();
    initializeImageLazyLoading();
    initializeQuantityControls();
    initializeAddToCartButtons();
    initializeFormValidation();
    initializeSmoothScrolling();
    initializeBackToTop();
    
    // Анимации
    animateCartCounter();
    observeIntersections();
    
    console.log('🚀 TechShop мобильная версия загружена!');
});

// Мобильное меню
function initializeMobileMenu() {
    const navbarToggler = document.querySelector('.navbar-toggler');
    const navbarCollapse = document.querySelector('.navbar-collapse');
    
    if (navbarToggler && navbarCollapse) {
        // Закрытие меню при клике на ссылку
        const navLinks = navbarCollapse.querySelectorAll('.nav-link');
        navLinks.forEach(link => {
            link.addEventListener('click', () => {
                if (window.innerWidth < 992) {
                    const bsCollapse = bootstrap.Collapse.getInstance(navbarCollapse);
                    if (bsCollapse) {
                        bsCollapse.hide();
                    }
                }
            });
        });
        
        // Предотвращение закрытия при клике внутри меню
        navbarCollapse.addEventListener('click', (e) => {
            e.stopPropagation();
        });
    }
}

// Обработка тач-событий
function initializeTouchEvents() {
    // Улучшение отзывчивости кнопок
    const buttons = document.querySelectorAll('.btn, .nav-link, .dropdown-item');
    buttons.forEach(btn => {
        btn.addEventListener('touchstart', function() {
            this.style.transform = 'scale(0.98)';
        }, { passive: true });
        
        btn.addEventListener('touchend', function() {
            this.style.transform = '';
        }, { passive: true });
        
        btn.addEventListener('touchcancel', function() {
            this.style.transform = '';
        }, { passive: true });
    });
    
    // Свайп для закрытия модальных окон
    document.querySelectorAll('.modal').forEach(modal => {
        let startX = 0;
        let currentX = 0;
        
        modal.addEventListener('touchstart', (e) => {
            startX = e.touches[0].clientX;
        }, { passive: true });
        
        modal.addEventListener('touchmove', (e) => {
            currentX = e.touches[0].clientX;
            const diff = currentX - startX;
            
            // Если свайп вправо больше 100px, закрываем модалку
            if (diff > 100) {
                const modalInstance = bootstrap.Modal.getInstance(modal);
                if (modalInstance) {
                    modalInstance.hide();
                }
            }
        }, { passive: true });
    });
}

// Ленивая загрузка изображений
function initializeImageLazyLoading() {
    if ('IntersectionObserver' in window) {
        const imageObserver = new IntersectionObserver((entries) => {
            entries.forEach(entry => {
                if (entry.isIntersecting) {
                    const img = entry.target;
                    const src = img.getAttribute('data-src');
                    
                    if (src) {
                        img.src = src;
                        img.removeAttribute('data-src');
                        img.classList.add('fade-in');
                    }
                    
                    imageObserver.unobserve(img);
                }
            });
        }, {
            rootMargin: '50px 0px',
            threshold: 0.1
        });
        
        document.querySelectorAll('img[data-src]').forEach(img => {
            imageObserver.observe(img);
        });
    } else {
        // Fallback для браузеров без IntersectionObserver
        document.querySelectorAll('img[data-src]').forEach(img => {
            img.src = img.getAttribute('data-src');
        });
    }
}

// Управление количеством товаров
function initializeQuantityControls() {
    const quantityInputs = document.querySelectorAll('.quantity-input');
    
    quantityInputs.forEach(input => {
        // Обработка изменения через инпут
        input.addEventListener('change', function() {
            const max = parseInt(this.max) || 99;
            const min = parseInt(this.min) || 1;
            let value = parseInt(this.value) || min;
            
            if (value > max) value = max;
            if (value < min) value = min;
            
            this.value = value;
            
            // Вибрация на мобильных (если поддерживается)
            if (navigator.vibrate) {
                navigator.vibrate(10);
            }
            
            updateCartItem(this);
        });
        
        // Обработка кнопок +/-
        const minusBtn = input.previousElementSibling;
        const plusBtn = input.nextElementSibling;
        
        if (minusBtn && minusBtn.classList.contains('quantity-btn')) {
            minusBtn.addEventListener('click', () => {
                let value = parseInt(input.value) || 1;
                const min = parseInt(input.min) || 1;
                
                if (value > min) {
                    input.value = value - 1;
                    input.dispatchEvent(new Event('change'));
                }
            });
        }
        
        if (plusBtn && plusBtn.classList.contains('quantity-btn')) {
            plusBtn.addEventListener('click', () => {
                let value = parseInt(input.value) || 1;
                const max = parseInt(input.max) || 99;
                
                if (value < max) {
                    input.value = value + 1;
                    input.dispatchEvent(new Event('change'));
                }
            });
        }
    });
}

// Обновление товара в корзине (AJAX)
function updateCartItem(inputElement) {
    const itemId = inputElement.dataset.itemId;
    const quantity = inputElement.value;
    
    if (!itemId) return;
    
    // Показываем индикатор загрузки
    const originalHTML = inputElement.parentElement.innerHTML;
    inputElement.parentElement.innerHTML = '<div class="loading-spinner"></div>';
    
    // Отправляем запрос на сервер
    fetch(`/cart/update/${itemId}`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'X-Requested-With': 'XMLHttpRequest'
        },
        body: JSON.stringify({ quantity: quantity })
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            showNotification(data.message || 'Количество обновлено', 'success');
            // Обновляем итоговую сумму
            if (data.total_price) {
                const totalElement = document.querySelector('.cart-total .total-price');
                if (totalElement) {
                    totalElement.textContent = `${data.total_price} ₽`;
                }
            }
        } else {
            showNotification(data.message || 'Ошибка обновления', 'danger');
        }
    })
    .catch(error => {
        console.error('Error:', error);
        showNotification('Ошибка сети', 'danger');
    })
    .finally(() => {
        // Восстанавливаем элементы управления
        inputElement.parentElement.innerHTML = originalHTML;
        initializeQuantityControls();
    });
}

// Добавление в корзину
function initializeAddToCartButtons() {
    document.querySelectorAll('.add-to-cart-btn').forEach(btn => {
        btn.addEventListener('click', function(e) {
            if (this.classList.contains('disabled')) {
                e.preventDefault();
                return;
            }
            
            const productId = this.dataset.productId;
            
            // Анимация нажатия
            this.classList.add('animate__animated', 'animate__pulse');
            
            // Вибрация на мобильных
            if (navigator.vibrate) {
                navigator.vibrate([50, 50, 50]);
            }
            
            // Если это AJAX кнопка
            if (this.classList.contains('ajax-add')) {
                e.preventDefault();
                
                // Показываем индикатор загрузки
                const originalText = this.innerHTML;
                this.innerHTML = '<span class="spinner-border spinner-border-sm me-2"></span>Добавляем...';
                this.disabled = true;
                
                fetch(`/cart/add/${productId}`, {
                    method: 'POST',
                    headers: {
                        'X-Requested-With': 'XMLHttpRequest'
                    }
                })
                .then(response => response.json())
                .then(data => {
                    if (data.success) {
                        showNotification(data.message, 'success');
                        
                        // Обновляем счетчик в корзине
                        updateCartCounter(data.cart_count || 0);
                    } else {
                        showNotification(data.message, 'danger');
                    }
                })
                .catch(error => {
                    console.error('Error:', error);
                    showNotification('Ошибка сети', 'danger');
                })
                .finally(() => {
                    // Восстанавливаем кнопку
                    this.innerHTML = originalText;
                    this.disabled = false;
                    this.classList.remove('animate__pulse');
                });
            }
            
            setTimeout(() => {
                this.classList.remove('animate__pulse');
            }, 300);
        });
    });
}

// Валидация форм
function initializeFormValidation() {
    const forms = document.querySelectorAll('.needs-validation');
    
    forms.forEach(form => {
        form.addEventListener('submit', function(e) {
            if (!form.checkValidity()) {
                e.preventDefault();
                e.stopPropagation();
                
                // Показываем все ошибки
                const invalidFields = form.querySelectorAll(':invalid');
                invalidFields.forEach(field => {
                    field.classList.add('is-invalid');
                    
                    // Прокручиваем к первой ошибке на мобильных
                    if (window.innerWidth < 768) {
                        field.scrollIntoView({ 
                            behavior: 'smooth', 
                            block: 'center' 
                        });
                    }
                });
            }
            
            form.classList.add('was-validated');
        }, false);
    });
    
    // Убираем сообщение об ошибке при вводе
    document.querySelectorAll('.form-control, .form-select').forEach(input => {
        input.addEventListener('input', function() {
            if (this.classList.contains('is-invalid')) {
                this.classList.remove('is-invalid');
            }
        });
    });
}

// Плавная прокрутка
function initializeSmoothScrolling() {
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function(e) {
            const href = this.getAttribute('href');
            
            if (href === '#') return;
            
            const target = document.querySelector(href);
            if (target) {
                e.preventDefault();
                
                // Для мобильных устройств закрываем меню
                if (window.innerWidth < 992) {
                    const navbarCollapse = document.querySelector('.navbar-collapse');
                    const bsCollapse = bootstrap.Collapse.getInstance(navbarCollapse);
                    if (bsCollapse) {
                        bsCollapse.hide();
                    }
                }
                
                target.scrollIntoView({
                    behavior: 'smooth',
                    block: 'start'
                });
            }
        });
    });
}

// Кнопка "Наверх"
function initializeBackToTop() {
    const backToTopBtn = document.createElement('button');
    backToTopBtn.className = 'btn btn-primary shadow-lg back-to-top';
    backToTopBtn.innerHTML = '<i class="bi bi-chevron-up"></i>';
    backToTopBtn.style.cssText = `
        position: fixed;
        bottom: 20px;
        right: 20px;
        width: 50px;
        height: 50px;
        border-radius: 50%;
        display: none;
        z-index: 1000;
        opacity: 0.9;
    `;
    
    document.body.appendChild(backToTopBtn);
    
    backToTopBtn.addEventListener('click', () => {
        window.scrollTo({ top: 0, behavior: 'smooth' });
    });
    
    // Показываем/скрываем кнопку при прокрутке
    window.addEventListener('scroll', () => {
        if (window.pageYOffset > 300) {
            backToTopBtn.style.display = 'flex';
            backToTopBtn.style.alignItems = 'center';
            backToTopBtn.style.justifyContent = 'center';
        } else {
            backToTopBtn.style.display = 'none';
        }
    });
}

// Анимация счетчика в корзине
function animateCartCounter() {
    const badge = document.querySelector('.cart-badge');
    if (badge) {
        badge.classList.add('animate__animated', 'animate__bounceIn');
        setTimeout(() => {
            badge.classList.remove('animate__bounceIn');
        }, 1000);
    }
}

// Обновление счетчика корзины
function updateCartCounter(count) {
    const badges = document.querySelectorAll('.cart-badge');
    const mobileCart = document.querySelector('.d-lg-none .nav-link .badge');
    
    badges.forEach(badge => {
        if (count > 0) {
            badge.textContent = count;
            badge.style.display = 'inline-block';
            badge.classList.add('animate__animated', 'animate__bounceIn');
            setTimeout(() => {
                badge.classList.remove('animate__bounceIn');
            }, 300);
        } else {
            badge.style.display = 'none';
        }
    });
    
    if (mobileCart) {
        if (count > 0) {
            mobileCart.textContent = count;
            mobileCart.style.display = 'inline-block';
        } else {
            mobileCart.style.display = 'none';
        }
    }
}

// Intersection Observer для анимаций
function observeIntersections() {
    if ('IntersectionObserver' in window) {
        const observer = new IntersectionObserver((entries) => {
            entries.forEach(entry => {
                if (entry.isIntersecting) {
                    entry.target.classList.add('fade-in');
                    observer.unobserve(entry.target);
                }
            });
        }, {
            threshold: 0.1,
            rootMargin: '0px 0px -50px 0px'
        });
        
        document.querySelectorAll('.product-card, .card, .stat-card').forEach(element => {
            observer.observe(element);
        });
    }
}

// Показ уведомлений
function showNotification(message, type = 'info') {
    // Удаляем старые уведомления
    document.querySelectorAll('.custom-notification').forEach(el => el.remove());
    
    // Создание элемента уведомления
    const alert = document.createElement('div');
    alert.className = `custom-notification alert alert-${type} alert-dismissible fade show`;
    alert.style.cssText = `
        position: fixed;
        top: 20px;
        right: 20px;
        left: 20px;
        z-index: 9999;
        border-radius: 12px;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.15);
        animation: slideIn 0.3s ease-out;
        max-width: 400px;
        margin-left: auto;
    `;
    
    const icon = type === 'success' ? 'bi-check-circle-fill' :
                type === 'danger' ? 'bi-exclamation-circle-fill' :
                type === 'warning' ? 'bi-exclamation-triangle-fill' : 'bi-info-circle-fill';
    
    alert.innerHTML = `
        <div class="d-flex align-items-center">
            <i class="bi ${icon} me-2 fs-5"></i>
            <span>${message}</span>
            <button type="button" class="btn-close ms-auto" data-bs-dismiss="alert"></button>
        </div>
    `;
    
    document.body.appendChild(alert);
    
    // Автоматическое закрытие через 3 секунды
    setTimeout(() => {
        if (alert.parentNode) {
            alert.classList.remove('show');
            setTimeout(() => {
                if (alert.parentNode) {
                    alert.parentNode.removeChild(alert);
                }
            }, 150);
        }
    }, 3000);
}

// Фильтрация товаров на мобильных
function initializeMobileFilters() {
    const filterToggle = document.querySelector('[data-bs-target="#filtersCollapse"]');
    if (filterToggle && window.innerWidth < 768) {
        filterToggle.addEventListener('click', function() {
            const target = document.querySelector(this.dataset.bsTarget);
            if (target) {
                target.scrollIntoView({ behavior: 'smooth', block: 'start' });
            }
        });
    }
}

// Обработка изменения ориентации экрана
window.addEventListener('orientationchange', function() {
    // Обновляем высоту viewport для мобильных браузеров
    const vh = window.innerHeight * 0.01;
    document.documentElement.style.setProperty('--vh', `${vh}px`);
    
    // Перезапускаем lazy loading
    setTimeout(initializeImageLazyLoading, 300);
});

// Обработка изменения размера окна
let resizeTimeout;
window.addEventListener('resize', function() {
    clearTimeout(resizeTimeout);
    resizeTimeout = setTimeout(function() {
        // Обновляем высоту viewport
        const vh = window.innerHeight * 0.01;
        document.documentElement.style.setProperty('--vh', `${vh}px`);
        
        // Переинициализируем некоторые компоненты
        initializeMobileMenu();
    }, 250);
});

// Инициализация при загрузке
window.addEventListener('load', function() {
    // Устанавливаем высоту viewport
    const vh = window.innerHeight * 0.01;
    document.documentElement.style.setProperty('--vh', `${vh}px`);
    
    // Убираем preloader если есть
    const preloader = document.querySelector('.preloader');
    if (preloader) {
        setTimeout(() => {
            preloader.classList.add('fade-out');
            setTimeout(() => {
                preloader.style.display = 'none';
            }, 300);
        }, 500);
    }
});

// Добавим классы для анимаций при прокрутке
window.addEventListener('scroll', function() {
    const scrollPosition = window.pageYOffset;
    const elements = document.querySelectorAll('.scroll-animate');
    
    elements.forEach(element => {
        const elementPosition = element.offsetTop;
        const elementHeight = element.offsetHeight;
        
        if (scrollPosition > elementPosition - window.innerHeight + 100) {
            element.classList.add('animate__animated', 'animate__fadeInUp');
        }
    });
});
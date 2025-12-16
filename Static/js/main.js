document.addEventListener("DOMContentLoaded", () => {
    console.log("✅ JavaScript loaded successfully!");

    initializeSmoothScroll();
    initializeStickyHeader();
    initializeMobileMenu();
    initializeProductCart();
    initializeProvinceCityLogic();
    initializeProductTabs();
    initializeProductGallery();
    initializeScrollContainers();
    initializeTabCounts();
    initializeLazyLoading();
    initializeAnimations();
    initializeQuantityControls();
    initializeProductQuantityControls();
    initializeBootstrapReviews();
    initializeWishlistHearts();
    initializeSearchHistory();
    initializeCategoryProducts();
    initializeShareSystem();

});

// ==================== منوی موبایل ====================
function initializeMobileMenu() {
    const menuIcon = document.getElementById("openMenu");
    const mobileMenu = document.getElementById("mobileMenu");
    const closeMenu = document.getElementById("closeMenu");
    const overlay = document.getElementById("overlay");

    if (!menuIcon || !mobileMenu || !closeMenu || !overlay) return;

    const closeMobileMenu = () => {
        mobileMenu.classList.remove("active");
        overlay.classList.remove("active");
        document.body.style.overflow = "";
    };

    menuIcon.addEventListener("click", e => {
        e.preventDefault();
        mobileMenu.classList.add("active");
        overlay.classList.add("active");
        document.body.style.overflow = "hidden";
    });

    closeMenu.addEventListener("click", e => {
        e.preventDefault();
        closeMobileMenu();
    });

    overlay.addEventListener("click", e => {
        if (e.target === overlay) closeMobileMenu();
    });

    document.addEventListener("keydown", e => {
        if (e.key === "Escape" && mobileMenu.classList.contains("active")) {
            closeMobileMenu();
        }
    });
}

// ==================== سبد خرید ====================
function initializeProductCart() {

    const addToCartButtons = document.querySelectorAll('.btn-add-to-cart, .add-to-cart-btn');

    addToCartButtons.forEach(button => {
        if (button.hasAttribute('data-cart-initialized')) return;
        button.setAttribute('data-cart-initialized', 'true');

        button.addEventListener('click', function (e) {
            e.preventDefault();
            e.stopPropagation();

            const productId = this.dataset.productId;
            if (productId && window.cartManager) {
                window.cartManager.addToCart(productId, this);
            }
        });
    });
}

// ==================== تب‌های محصول ====================
function initializeProductTabs() {
    const tabButtons = document.querySelectorAll('.tab-btn');

    tabButtons.forEach(btn => {
        btn.addEventListener('click', function () {
            const tabName = this.getAttribute('data-tab');

            document.querySelectorAll('.tab-content').forEach(tab => {
                tab.classList.remove('active');
                tab.style.display = 'none';
            });
            tabButtons.forEach(b => b.classList.remove('active'));

            const targetTab = document.getElementById(tabName);
            if (targetTab) {
                targetTab.classList.add('active');
                targetTab.style.display = 'block';
                this.classList.add('active');
            }

            // update URL
            const url = new URL(window.location);
            url.searchParams.set('tab', tabName);
            window.history.pushState({}, '', url);
        });
    });

    if (tabButtons.length > 0 && !document.querySelector('.tab-btn.active')) {
        tabButtons[0].click();
    }
}

// ==================== گالری محصول ====================
function initializeProductGallery() {
    const thumbnails = document.querySelectorAll('.thumbnail-item');

    thumbnails.forEach(thumb => {
        thumb.addEventListener('click', function () {
            const img = this.querySelector('img');
            if (img) {
                const main = document.querySelector('.gallery-main-img');
                if (main) main.src = img.src;

                thumbnails.forEach(t => t.classList.remove('active'));
                this.classList.add('active');
            }
        });
    });
}

// ==================== اسکرول محصولات ====================
function initializeScrollContainers() {
    const scrollContainers = document.querySelectorAll('.products-scroll-wrapper');

    scrollContainers.forEach(container => {
        const row = container.querySelector('.products-row');
        const prevBtn = container.querySelector('.scroll-btn-prev');
        const nextBtn = container.querySelector('.scroll-btn-next');

        if (row && prevBtn && nextBtn) {
            const productCard = row.querySelector('.col-md-6.col-lg-3');
            const scrollAmount = productCard ? productCard.offsetWidth + 32 : 300;

            nextBtn.addEventListener('click', () => {
                row.scrollBy({left: -scrollAmount, behavior: 'smooth'});
            });

            prevBtn.addEventListener('click', () => {
                row.scrollBy({left: scrollAmount, behavior: 'smooth'});
            });
        }
    });
}

// ==================== شمارش محصولات ====================
function initializeTabCounts() {
    const tabs = ['newest', 'bestseller', 'discount'];

    tabs.forEach(tab => {
        const count = document.querySelectorAll(`#${tab} .product-card`).length;
        const tabElement = document.querySelector(`#${tab}-tab`);

        if (tabElement && count > 0) {
            const existingBadge = tabElement.querySelector('.product-count-badge');
            if (existingBadge) existingBadge.remove();

            const badge = document.createElement('span');
            badge.className = 'product-count-badge badge bg-warning text-dark me-2';
            badge.textContent = count;
            tabElement.insertBefore(badge, tabElement.firstChild);
        }
    });
}

// ==================== لود بهینه تصاویر ====================
function initializeLazyLoading() {
    const productImages = document.querySelectorAll('.product-image img');

    productImages.forEach(img => {
        if (img.complete) {
            img.style.opacity = '1';
        } else {
            img.style.opacity = '0';
            img.addEventListener('load', function () {
                this.style.opacity = '1';
            });
        }
    });
}

// ==================== انیمیشن‌ها ====================
function initializeAnimations() {
    const featureCards = document.querySelectorAll('.footer-feature-card');
    featureCards.forEach((card, index) => {
        card.style.animationDelay = `${index * 0.1}s`;
    });

    const notes = document.querySelectorAll('.note');
    notes.forEach((note, index) => {
        note.style.animationDelay = `${index * 0.5}s`;
    });
}

// ==================== کنترل تعداد محصول ====================
function increaseQty() {
    const quantityInput = document.getElementById('quantity');
    if (quantityInput) {
        const currentValue = parseInt(quantityInput.value) || 1;
        const max = parseInt(quantityInput.max) || 99;
        quantityInput.value = Math.min(currentValue + 1, max);
    }
}

function decreaseQty() {
    const quantityInput = document.getElementById('quantity');
    if (quantityInput) {
        const currentValue = parseInt(quantityInput.value) || 1;
        const min = parseInt(quantityInput.min) || 1;
        quantityInput.value = Math.max(currentValue - 1, min);
    }
}

function initializeQuantityControls() {
    console.log('🔢 فعال‌سازی کنترل تعداد در سبد خرید...');


    document.addEventListener('click', function (e) {
        const button = e.target.closest('[data-action]');
        if (!button) return;

        const action = button.getAttribute('data-action');
        const itemId = button.getAttribute('data-item-id');

        console.log('🎯 دکمه کلیک شد:', action, 'برای آیتم:', itemId);


        if (action === 'increase' || action === 'decrease') {
            if (!itemId) {
                console.log('❌ item-id پیدا نشد');
                return;
            }

            // پیدا کردن span نمایش تعداد
            const qtyDisplay = document.getElementById(`qty-${itemId}`);
            console.log('🔢 span نمایش تعداد:', qtyDisplay);

            if (!qtyDisplay) {
                console.log('❌ span نمایش تعداد پیدا نشد');
                return;
            }

            let currentQty = parseInt(qtyDisplay.getAttribute('data-current-qty')) || parseInt(qtyDisplay.textContent) || 1;
            const min = 1;
            const max = 99;

            if (action === 'increase') {
                e.preventDefault();
                currentQty = Math.min(currentQty + 1, max);
                updateQuantityDisplay(qtyDisplay, currentQty, itemId, 'increase');
            }

            if (action === 'decrease') {
                e.preventDefault();
                currentQty = Math.max(currentQty - 1, min);
                updateQuantityDisplay(qtyDisplay, currentQty, itemId, 'decrease');
            }
        }


        if (action === 'remove') {
            e.preventDefault();
            console.log('🗑️ درخواست حذف آیتم:', itemId);

            if (confirm('آیا از حذف این محصول از سبد خرید مطمئن هستید؟')) {
                removeCartItem(itemId);
            }
        }
    });

    console.log('✅ کنترل تعداد در سبد خرید فعال شد');
}

// حذف آیتم
function removeCartItem(itemId) {
    console.log('🔄 حذف آیتم از سبد خرید:', itemId);

    const csrfToken = getCSRFToken();

    fetch(`/cart/update/${itemId}/`, {
        method: 'POST',
        headers: {
            'X-CSRFToken': csrfToken,
            'X-Requested-With': 'XMLHttpRequest',
            'Content-Type': 'application/x-www-form-urlencoded',
        },
        body: `action=remove`,
        credentials: 'same-origin'
    })
        .then(response => response.json())
        .then(data => {
            if (data.status === 'success') {
                console.log('✅ آیتم با موفقیت حذف شد');
                showAlert('محصول از سبد خرید حذف شد', 'success');

                // حذف آیتم از UI
                const cartItem = document.querySelector(`.cart-item[data-item-id="${itemId}"]`);
                if (cartItem) {
                    cartItem.remove();
                }


                if (window.cartManager) {
                    window.cartManager.updateCartCount(data.cart_items_count);
                }


                if (data.cart_items_count === 0) {
                    setTimeout(() => {
                        window.location.reload();
                    }, 1000);
                }
            } else {
                console.log('❌ خطا در حذف آیتم:', data.message);
                showAlert(data.message || 'خطا در حذف محصول', 'danger');
            }
        })
        .catch(error => {
            console.log('❌ خطای شبکه:', error);
            showAlert('خطا در ارتباط با سرور', 'danger');
        });
}


// ==================== کنترل تعداد در صفحه محصول ====================
function initializeProductQuantityControls() {
    console.log('🔢 فعال‌سازی کنترل تعداد در صفحه محصول...');

    document.addEventListener('click', function (e) {
        // اگر در صفحه محصول هستیم و روی دکمه‌های تعداد کلیک شد
        if (e.target.closest('[data-action]') && document.getElementById('quantity')) {
            const button = e.target.closest('[data-action]');
            const action = button.getAttribute('data-action');

            if (action === 'increase' || action === 'decrease') {
                e.preventDefault();

                const quantityInput = document.getElementById('quantity');
                if (!quantityInput) return;

                let value = parseInt(quantityInput.value) || 1;
                const min = parseInt(quantityInput.min) || 1;
                const max = parseInt(quantityInput.max) || 99;

                if (action === 'increase') {
                    value = Math.min(value + 1, max);
                } else if (action === 'decrease') {
                    value = Math.max(value - 1, min);
                }

                quantityInput.value = value;
                console.log('🔢 تعداد محصول به‌روزرسانی شد:', value);
            }
        }
    });

    console.log('✅ کنترل تعداد در صفحه محصول فعال شد');
}



function updateQuantityDisplay(qtyDisplay, newQuantity, itemId, action) {
    // به‌روزرسانی نمایش
    qtyDisplay.textContent = newQuantity;
    qtyDisplay.setAttribute('data-current-qty', newQuantity);

    console.log(`🔄 به‌روزرسانی تعداد برای آیتم ${itemId} به ${newQuantity}`);

    // ارسال درخواست به سرور
    updateCartItem(itemId, action);
}


function updateCartItem(itemId, action) {
    console.log('🔄 به‌روزرسانی سبد خرید برای آیتم:', itemId, 'عمل:', action);

    const csrfToken = getCSRFToken();

    fetch(`/cart/update/${itemId}/`, {
        method: 'POST',
        headers: {
            'X-CSRFToken': csrfToken,
            'X-Requested-With': 'XMLHttpRequest',
            'Content-Type': 'application/x-www-form-urlencoded',
        },
        body: `action=${action}`,
        credentials: 'same-origin'
    })
        .then(response => response.json())
        .then(data => {
            if (data.status === 'success') {
                console.log('✅ سبد خرید به‌روزرسانی شد');

                if (data.item_total === 0) {

                    document.querySelector(`[data-item-id="${itemId}"]`)?.closest('.cart-item')?.remove();
                }

                if (window.cartManager) {
                    window.cartManager.updateCartCount(data.cart_items_count);
                }
            } else {
                console.log('❌ خطا در به‌روزرسانی سبد خرید:', data.message);
            }
        })
        .catch(error => {
            console.log('❌ خطای شبکه:', error);
        });
}

// ==================== سیستم مدیریت تب‌ها ====================
function switchTab(tabName) {
    const url = new URL(window.location);
    url.searchParams.set('tab', tabName);
    window.history.pushState({}, '', url);

    document.querySelectorAll('.tab-content').forEach(tab => {
        tab.style.display = 'none';
    });

    document.querySelectorAll('.tab-btn').forEach(btn => {
        btn.classList.remove('active');
    });

    const target = document.getElementById(tabName);
    if (target) target.style.display = 'block';

    const activeBtn = document.querySelector(`[data-tab="${tabName}"]`);
    if (activeBtn) activeBtn.classList.add('active');
}

// ==================== سیستم گالری تصاویر ====================
function changeMainImage(imageUrl) {
    const main = document.querySelector('.gallery-main-img');
    if (main) main.src = imageUrl;
}

// ==================== سیستم علاقه‌مندی ====================
function initializeWishlistHearts() {
    const wishlistIcons = document.querySelectorAll('a.wishlist-icon');

    wishlistIcons.forEach(icon => {
        icon.addEventListener('click', function (e) {
            e.preventDefault();
            e.stopPropagation();

            const href = this.getAttribute('href');
            const productId = href.split('/').filter(part => part).pop();

            if (productId) {
                toggleWishlistAJAX(productId, this);
            }
        });
    });
}

// تابع AJAX برای toggle علاقه‌مندی
function toggleWishlistAJAX(productId, iconElement) {
    const heartIcon = iconElement.querySelector('i');
    const isCurrentlyFilled = heartIcon.classList.contains('bi-heart-fill');

    // تغییر فوری آیکون (بدون آپدیت شمارش)
    if (isCurrentlyFilled) {
        heartIcon.className = 'bi bi-heart';
        heartIcon.classList.remove('text-danger');
    } else {
        heartIcon.className = 'bi bi-heart-fill text-danger';
    }

    // گرفتن CSRF توکن
    const csrfToken = getCSRFToken();
    if (!csrfToken) {
        console.error('CSRF token not found!');
        window.location.href = '/accounts/login/';
        return;
    }

    // ارسال درخواست به سرور
    fetch(`/wishlist/toggle/${productId}/`, {
        method: 'POST',
        headers: {
            'X-CSRFToken': csrfToken,
            'X-Requested-With': 'XMLHttpRequest',
            'Content-Type': 'application/x-www-form-urlencoded',
        },
        credentials: 'same-origin'
    })
        .then(response => {
            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }
            return response.json();
        })
        .then(data => {
            if (data.status === 'success') {

                updateWishlistCountFromServer(data.wishlist_count);
            } else {

                revertWishlistIcon(heartIcon, isCurrentlyFilled);
            }
        })
        .catch(error => {
            console.error('خطا:', error);

            revertWishlistIcon(heartIcon, isCurrentlyFilled);

            if (error.message.includes('403')) {
                window.location.href = '/accounts/login/';
            }
        });
}


function revertWishlistIcon(heartIcon, wasFilled) {
    if (wasFilled) {
        heartIcon.className = 'bi bi-heart-fill text-danger';
    } else {
        heartIcon.className = 'bi bi-heart';
        heartIcon.classList.remove('text-danger');
    }
}

//  آپدیت شمارش از داده سرور
function updateWishlistCountFromServer(count) {
    const countBadge = document.querySelector('.wishlist-count');
    if (countBadge) {
        countBadge.textContent = count;
    }
}


// ==================== سیستم نظرات ====================
function initializeBootstrapReviews() {

    if (typeof initializeRatingStars === 'function') initializeRatingStars();
    if (typeof initializeReviewForm === 'function') initializeReviewForm();
    if (typeof initializeDeleteButtons === 'function') initializeDeleteButtons();
    if (typeof initializeLikeButtons === 'function') initializeLikeButtons();
}


function getCSRFToken() {
    return document.querySelector('[name=csrfmiddlewaretoken]')?.value || null;
}

function showAlert(message, type, duration = 3000) {
    const existingAlerts = document.querySelectorAll('.custom-alert');
    existingAlerts.forEach(alert => alert.remove());

    const alertHTML = `
        <div class="alert alert-${type} alert-dismissible fade show custom-alert" role="alert" 
             style="position: fixed; top: 20px; left: 50%; transform: translateX(-50%); z-index: 9999; min-width: 300px;">
            ${message}
            <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
        </div>
    `;

    document.body.insertAdjacentHTML('afterbegin', alertHTML);

    if (duration > 0) {
        setTimeout(() => {
            const alert = document.querySelector('.custom-alert');
            if (alert) {
                try {
                    const bsAlert = new bootstrap.Alert(alert);
                    bsAlert.close();
                } catch (e) {
                    alert.remove();
                }
            }
        }, duration);
    }
}

function initializeRatingStars() {
    const starInputs = document.querySelectorAll('.rating-stars-input .form-check-input');

    starInputs.forEach(input => {
        input.addEventListener('change', function () {
            const rating = parseInt(this.value, 10);

            const labels = document.querySelectorAll('.rating-stars-input .form-check-label');
            labels.forEach((label, index) => {
                const starIcon = label.querySelector('i');
                if (starIcon) {
                    starIcon.className = index < rating ? 'bi bi-star-fill text-warning' : 'bi bi-star';
                }
            });
        });
    });
}

function initializeReviewForm() {
    const forms = document.querySelectorAll('.review-form');
    if (!forms || forms.length === 0) return;

    forms.forEach(form => {
        if (form.hasAttribute('data-review-init')) return;
        form.setAttribute('data-review-init', 'true');

        form.addEventListener('submit', function (e) {
            e.preventDefault();
            e.stopPropagation();

            if (!form.dataset.userAuthenticated || form.dataset.userAuthenticated !== 'true') {
                showAlert('لطفاً ابتدا به حساب خود وارد شوید.', 'danger', 4000);
                return;
            }

            const ratingSelected = form.querySelector('input[name="rating"]:checked');
            if (!ratingSelected) {
                showAlert('لطفاً به محصول امتیاز دهید (۱ تا ۵ ستاره)', 'warning', 3500);
                return;
            }

            submitReviewForm(form);
        });
    });
}

async function submitReviewForm(form) {
    const submitBtn = form.querySelector('#submit-review-btn');
    const originalHTML = submitBtn ? submitBtn.innerHTML : null;
    if (submitBtn) {
        submitBtn.innerHTML = '<span class="spinner-border spinner-border-sm me-2" role="status" aria-hidden="true"></span> در حال ارسال...';
        submitBtn.disabled = true;
    }

    const activeElement = document.activeElement;
    if (activeElement && typeof activeElement.blur === 'function') {
        try {
            activeElement.blur();
        } catch (e) {
        }
    }

    const formData = new FormData(form);
    const csrf = getCSRFToken();

    try {
        const response = await fetch(form.action, {
            method: 'POST',
            body: formData,
            headers: {
                'X-Requested-With': 'XMLHttpRequest',
                'X-CSRFToken': csrf,
            },
            credentials: 'same-origin'
        });

        const isJSON = response.headers.get('content-type')?.includes('application/json');
        const data = isJSON ? await response.json() : null;

        if (response.ok && data?.status === 'success') {
            showAlert('نظر با موفقیت ثبت شد', 'success', 3000);
            form.reset();

            setTimeout(() => {
                switchToReviewsTab(false);
            }, 700);
        } else {
            const msg = data?.message || 'خطا در ثبت نظر';
            showAlert(msg, 'danger', 3500);
        }
    } catch (err) {
        showAlert('خطا در ارسال نظر. اتصال برقرار نیست.', 'danger', 3500);
    } finally {
        if (submitBtn) {
            submitBtn.innerHTML = originalHTML;
            submitBtn.disabled = false;
        }
    }
}

function switchToReviewsTab(scroll = true) {
    document.querySelectorAll('.tab-btn').forEach(btn => btn.classList.remove('active'));
    document.querySelectorAll('.tab-content').forEach(content => content.style.display = 'none');

    const reviewsTab = document.querySelector('[data-tab="reviews"]');
    const reviewsContent = document.getElementById('reviews');

    if (reviewsTab && reviewsContent) {
        reviewsTab.classList.add('active');
        reviewsContent.style.display = 'block';

        if (scroll) {
            try {
                reviewsContent.scrollIntoView({behavior: 'smooth', block: 'start'});
            } catch (e) {
                // ignore if not supported
            }
        }

        const url = new URL(window.location);
        url.searchParams.set('tab', 'reviews');
        window.history.pushState({}, '', url);
    }
}

function initializeDeleteButtons() {
    document.querySelectorAll('.delete-review').forEach(btn => {
        if (btn.hasAttribute('data-initialized')) return;
        btn.setAttribute('data-initialized', 'true');

        btn.addEventListener('click', function (e) {
            e.preventDefault();
            e.stopImmediatePropagation();

            const reviewId = this.getAttribute('data-review-id');
            if (!reviewId) {
                showAlert('شناسه نظر نامعتبر است', 'danger', 3000);
                return;
            }

            if (!confirm('آیا از حذف این نظر مطمئن هستید؟')) return;

            performDeleteReview(reviewId, this);
        });
    });
}

function performDeleteReview(reviewId, buttonElement) {
    const btn = buttonElement;
    const originalHTML = btn ? btn.innerHTML : null;

    if (btn) {
        btn.innerHTML = '<span class="spinner-border spinner-border-sm me-1"></span> در حال حذف...';
        btn.disabled = true;
    }

    const csrf = getCSRFToken();

    fetch(`/review/${reviewId}/delete/`, {
        method: 'POST',
        headers: {
            'X-CSRFToken': csrf,
            'X-Requested-With': 'XMLHttpRequest',
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({}),
    })
        .then(async response => {
            const isJSON = response.headers.get('content-type')?.includes('application/json');
            const data = isJSON ? await response.json() : null;

            if (response.ok && data && data.status === 'success') {
                showAlert('نظر با موفقیت حذف شد', 'success', 3000);
                removeReviewFromDOM(reviewId);
                updateReviewsCount();
            } else {
                const msg = data?.message || 'خطا در حذف نظر';
                showAlert(msg, 'danger', 3500);
            }
        })
        .catch(error => {
            showAlert('خطا در حذف نظر. اتصال برقرار نیست.', 'danger', 3500);
        })
        .finally(() => {
            if (btn) {
                btn.innerHTML = originalHTML;
                btn.disabled = false;
            }
        });
}

function removeReviewFromDOM(reviewId) {
    const el = document.querySelector(`[data-review="${reviewId}"]`);
    if (el) el.remove();
}

function updateReviewsCount() {
    const countEl = document.querySelector('[data-reviews-count]');
    if (!countEl) return;
    const num = parseInt(countEl.textContent, 10) || 0;
    countEl.textContent = Math.max(0, num - 1);
}

function initializeLikeButtons() {
    document.querySelectorAll('.like-btn').forEach(btn => {
        if (btn.hasAttribute('data-like-init')) return;
        btn.setAttribute('data-like-init', 'true');

        btn.addEventListener('click', function () {
            const span = this.querySelector('span');
            let count = parseInt(span.textContent, 10) || 0;

            if (this.classList.contains('liked')) {
                count = Math.max(0, count - 1);
                this.classList.remove('liked');
                this.querySelector('i').className = 'bi bi-hand-thumbs-up me-1';
            } else {
                count = count + 1;
                this.classList.add('liked');
                this.querySelector('i').className = 'bi bi-hand-thumbs-up-fill me-1';
            }

            span.textContent = count;
        });
    });
}

// ==================== سیستم تاریخچه جستجو ====================
function initializeSearchHistory() {
    const searchForm = document.querySelector('form[action*="search"]');
    const searchInput = document.getElementById('searchInput');
    const clearBtn = document.querySelector('.btn-close-input');

    if (!searchInput) return;

    console.log("🔍 سیستم تاریخچه فعال شد");


    if (searchInput.value.trim()) {
        clearBtn.style.display = 'block';
    }

    // موقع تایپ کردن - نمایش/مخفی کردن دکمه پاک کردن
    searchInput.addEventListener('input', function () {
        if (this.value.trim()) {
            clearBtn.style.display = 'block';
        } else {
            clearBtn.style.display = 'none';
        }
    });

    // لود تاریخچه هنگام بارگذاری صفحه
    loadSearchHistory();

    // ذخیره جستجو هنگام ارسال فرم
    searchForm.addEventListener('submit', function (e) {
        const searchTerm = searchInput.value.trim();
        console.log('📝 جستجو انجام شد:', searchTerm);

        if (searchTerm) {
            saveToSearchHistory(searchTerm);
            console.log('✅ در تاریخچه ذخیره شد');
        }
    });

    // پاک کردن تاریخچه
    const clearHistoryBtn = document.getElementById('clearHistory');
    clearHistoryBtn?.addEventListener('click', clearSearchHistory);
}

function loadSearchHistory() {
    console.log("🔄 لود تاریخچه جستجو...");

    const historyList = document.getElementById('historyList');
    if (!historyList) {
        console.log('❌ المنت historyList پیدا نشد');
        return;
    }

    const history = getSearchHistory();
    console.log('📝 تاریخچه از localStorage:', history);

    if (history.length === 0) {
        historyList.innerHTML = '<p class="text-muted text-center mb-0 small">جستجویی وجود ندارد</p>';
        console.log('📭 تاریخچه خالی است');
        return;
    }

    historyList.innerHTML = history.map(term => `
        <div class="history-item-minimal d-flex justify-content-between align-items-center py-2 px-3 mb-2 rounded">
            <a href="#" class="text-light text-decoration-none small" onclick="searchFromHistory('${term}')">
                ${term}
            </a>
            <button class="btn-close-history btn btn-link p-0" onclick="removeFromHistory('${term}')">
                <i class="bi bi-x text-muted small"></i>
            </button>
        </div>
    `).join('');

    console.log('✅ تاریخچه نمایش داده شد');
}

function saveToSearchHistory(term) {
    console.log('💾 ذخیره کردن:', term);

    let history = getSearchHistory();
    console.log('📋 تاریخچه قبلی:', history);

    history = history.filter(item => item !== term);
    history.unshift(term);
    history = history.slice(0, 5);

    localStorage.setItem('searchHistory', JSON.stringify(history));
    console.log('✅ تاریخچه جدید:', history);

    loadSearchHistory();
}

function getSearchHistory() {
    try {
        return JSON.parse(localStorage.getItem('searchHistory')) || [];
    } catch {
        return [];
    }
}

function searchFromHistory(term) {
    const searchInput = document.getElementById('searchInput');
    if (searchInput) {
        searchInput.value = term;
        const searchForm = document.querySelector('form[action*="search"]');
        if (searchForm) {
            searchForm.submit();
        }
    }
}

function removeFromHistory(term) {
    let history = getSearchHistory();
    history = history.filter(item => item !== term);
    localStorage.setItem('searchHistory', JSON.stringify(history));
    loadSearchHistory();
}

function clearSearchHistory() {
    localStorage.removeItem('searchHistory');
    loadSearchHistory();
}

// تابع پاک کردن input جستجو
function clearSearchInput() {
    const searchInput = document.getElementById('searchInput');
    const clearBtn = document.querySelector('.btn-close-input');

    if (searchInput) {
        searchInput.value = '';
        searchInput.focus();
    }

    if (clearBtn) {
        clearBtn.style.display = 'none';
    }
}


const iranCities = {
    'tehran': ['تهران', 'اسلامشهر', 'شهریار', 'رباط کریم', 'قدس', 'ملارد', 'ورامین', 'پاکدشت'],
    'alborz': ['کرج', 'هشتگرد', 'نظرآباد', 'طالقان', 'اشتهارد', 'فردیس', 'ماهدشت'],
    'markazi': ['اراک', 'ساوه', 'خمین', 'محلات', 'دلیجان', 'تفرش', 'شازند'],
    'isfahan': ['اصفهان', 'کاشان', 'خمینی شهر', 'نجف آباد', 'شهرضا', 'فلاورجان', 'مبارکه'],
    'fars': ['شیراز', 'مرودشت', 'کازرون', 'فسا', 'لار', 'جهرم', 'فسا'],
    'khorasan-razavi': ['مشهد', 'نیشابور', 'سبزوار', 'تربت حیدریه', 'قوچان', 'کاشمر'],
    'kerman': ['کرمان', 'سیرجان', 'رفسنجان', 'بم', 'جیرفت', 'زرند'],
    'kermanshah': ['کرمانشاه', 'اسلام آباد غرب', 'سنقر', 'کنگاور', 'قصر شیرین'],
    'kordestan': ['سنندج', 'مریوان', 'سقز', 'قروه', 'بیجار', 'دهگلان'],
    'hamadan': ['همدان', 'ملایر', 'نهاوند', 'تویسرکان', 'رزن', 'کبودرآهنگ'],
    'lorestan': ['خرم آباد', 'بروجرد', 'دورود', 'کوهدشت', 'الیگودرز'],
    'gilan': ['رشت', 'انزلی', 'لاهیجان', 'لنگرود', 'آستارا', 'تالش'],
    'mazandaran': ['ساری', 'بابل', 'آمل', 'قائم شهر', 'نکا', 'نور', 'رامسر'],
    'golestan': ['گرگان', 'گنبد کاووس', 'آق قلا', 'بندر ترکمن', 'علی آباد'],
    'yazd': ['یزد', 'میبد', 'اردکان', 'بافق', 'مهریز'],
    'qom': ['قم'],
    'qazvin': ['قزوین', 'تاکستان', 'آبیک', 'البرز'],
    'zanjan': ['زنجان', 'ابهر', 'خرمدره', 'طارم'],
    'ardabil': ['اردبیل', 'مشگین شهر', 'گرمی', 'نمین'],
    'kohgiluyeh': ['یاسوج', 'گچساران', 'دنا', 'باشت'],
    'chaharmahal': ['شهرکرد', 'بروجن', 'فارسان', 'لردگان'],
    'bushehr': ['بوشهر', 'برازجان', 'گناوه', 'دیلم', 'کنگان'],
    'hormozgan': ['بندرعباس', 'قشم', 'میناب', 'بندر لنگه', 'حاجی آباد'],
    'sistan': ['زاهدان', 'ایرانشهر', 'چابهار', 'خاش', 'زابل']
};

// آپدیت لیست شهرها بر اساس استان انتخاب شده
function updateCities() {
    const provinceSelect = document.getElementById('province');
    const citySelect = document.getElementById('city');

    if (!provinceSelect || !citySelect) return;

    const selectedProvince = provinceSelect.value;


    citySelect.innerHTML = '<option value="" selected disabled>انتخاب شهر</option>';

    if (selectedProvince && iranCities[selectedProvince]) {

        citySelect.disabled = false;


        iranCities[selectedProvince].forEach(city => {
            const option = document.createElement('option');
            option.value = city;
            option.textContent = city;
            citySelect.appendChild(option);
        });
    } else {

        citySelect.disabled = true;
        citySelect.innerHTML = '<option value="" selected disabled>ابتدا استان را انتخاب کنید</option>';
    }
}

// اضافه کردن event listener به انتخاب استان
function initializeProvinceCityLogic() {
    const provinceSelect = document.getElementById('province');

    if (provinceSelect) {
        provinceSelect.addEventListener('change', updateCities);
        console.log("✅ سیستم استان‌ها و شهرها فعال شد");
    }
}


// ==================== Cart Manager ====================

window.cartManager = {
    addToCart: function (productId, buttonElement) {
        console.log('🎯 افزودن محصول به سبد خرید:', productId);


        const quantityInput = document.getElementById('quantity');
        const quantity = quantityInput ? parseInt(quantityInput.value) || 1 : 1;

        console.log('🔢 تعداد انتخاب شده:', quantity);


        const originalHTML = buttonElement.innerHTML;


        buttonElement.innerHTML = `
            <span class="spinner-border spinner-border-sm me-2"></span>
            در حال افزودن...
        `;
        buttonElement.disabled = true;


        const csrfToken = this.getCSRFToken();

        if (!csrfToken) {
            console.error('❌ CSRF token not found');
            this.showAlert('خطای امنیتی، لطفاً صفحه را رفرش کنید', 'danger');
            this.resetButton(buttonElement, originalHTML);
            return;
        }

        // ارسال درخواست AJAX با quantity
        const formData = new URLSearchParams();
        formData.append('quantity', quantity);

        fetch(`/cart/add/${productId}/`, {
            method: 'POST',
            headers: {
                'X-CSRFToken': csrfToken,
                'X-Requested-With': 'XMLHttpRequest',
                'Content-Type': 'application/x-www-form-urlencoded',
            },
            body: formData,
            credentials: 'same-origin'
        })
            .then(response => {
                if (!response.ok) {
                    throw new Error(`HTTP error! status: ${response.status}`);
                }
                return response.json();
            })
            .then(data => {
                if (data.status === 'success') {
                    this.showAlert('✅ ' + data.message, 'success');
                    this.updateCartCount(data.cart_items_count);
                    this.animateSuccess(buttonElement);
                } else {
                    this.showAlert('❌ ' + data.message, 'danger');
                    this.resetButton(buttonElement, originalHTML);
                }
            })
            .catch(error => {
                console.error('❌ Error:', error);
                this.showAlert('❌ خطا در ارتباط با سرور', 'danger');
                this.resetButton(buttonElement, originalHTML);
            });
    },


    getCSRFToken: function () {
        const tokenFromMeta = document.querySelector('meta[name="csrf-token"]')?.content;
        const tokenFromForm = document.querySelector('[name=csrfmiddlewaretoken]')?.value;
        return tokenFromMeta || tokenFromForm;
    },

    showAlert: function (message, type) {
        if (typeof showAlert === 'function') {
            showAlert(message, type);
        } else {
            alert(message);
        }
    },

    updateCartCount: function (count) {
        const cartBadges = document.querySelectorAll('.cart-count-badge, .cart-count');
        cartBadges.forEach(badge => {
            badge.textContent = count;
            badge.style.display = count > 0 ? 'inline-block' : 'none';

            // انیمیشن
            badge.classList.add('pulse-animation');
            setTimeout(() => {
                badge.classList.remove('pulse-animation');
            }, 600);
        });
    },

    animateSuccess: function (buttonElement) {
        buttonElement.innerHTML = `
            <i class="bi bi-check2-circle me-2"></i>
            افزوده شد
        `;
        buttonElement.classList.add('btn-success');
        buttonElement.classList.remove('btn-primary');

        setTimeout(() => {
            this.resetButtonToOriginal(buttonElement);
        }, 2000);
    },

    resetButton: function (buttonElement, originalHTML) {
        buttonElement.innerHTML = originalHTML;
        buttonElement.disabled = false;
    },

    resetButtonToOriginal: function (buttonElement) {
        buttonElement.innerHTML = `
            <i class="bi bi-cart-plus me-2"></i>
            افزودن به سبد خرید
        `;
        buttonElement.classList.add('btn-primary');
        buttonElement.classList.remove('btn-success');
        buttonElement.disabled = false;
    }
};
// ==================== Event Delegation برای دکمه‌های سبد خرید ====================
document.addEventListener('click', function (e) {

    if (e.target.closest('.btn-add-to-cart')) {
        e.preventDefault();
        e.stopPropagation();

        const button = e.target.closest('.btn-add-to-cart');
        const productId = button.getAttribute('data-product-id');

        if (productId && window.cartManager) {
            window.cartManager.addToCart(productId, button);
        } else {
            console.error('❌ Product ID or CartManager not found');
        }
    }
});

// static/js/payment.js
document.addEventListener('DOMContentLoaded', function () {
    console.log('🎯 صفحه پرداخت فعال شد');


    const cardNumberInput = document.getElementById('card_number');
    if (cardNumberInput) {
        cardNumberInput.addEventListener('input', function (e) {
            let value = e.target.value.replace(/\D/g, '');
            if (value.length > 16) value = value.substr(0, 16);

            // فرمت کردن: XXXX-XXXX-XXXX-XXXX
            let formatted = '';
            for (let i = 0; i < value.length; i++) {
                if (i > 0 && i % 4 === 0) formatted += ' - ';
                formatted += value[i];
            }
            e.target.value = formatted;
        });
    }


    const expireInput = document.getElementById('expire_date');
    if (expireInput) {
        expireInput.addEventListener('input', function (e) {
            let value = e.target.value.replace(/\D/g, '');
            if (value.length > 4) value = value.substr(0, 4);

            if (value.length >= 2) {
                value = value.substr(0, 2) + '/' + value.substr(2);
            }
            e.target.value = value;
        });
    }


    const testPaymentBtn = document.getElementById('testPaymentBtn');
    if (testPaymentBtn) {
        testPaymentBtn.addEventListener('click', function () {
            console.log('🔧 پرداخت آزمایشی موفق فعال شد');

            document.getElementById('card_number').value = '6037 - 7991 - 1234 - 5678';
            document.getElementById('expire_date').value = '12/28';
            document.getElementById('cvv2').value = '123';


            const payButton = document.getElementById('payButton');
            const originalText = payButton.innerHTML;
            payButton.innerHTML = '<span class="spinner-border spinner-border-sm me-2"></span> در حال پردازش...';
            payButton.disabled = true;

            setTimeout(() => {
                console.log('✅ پرداخت آزمایشی موفق انجام شد');
                document.getElementById('paymentForm').submit();
            }, 2000);
        });
    }


    const testFailBtn = document.getElementById('testFailBtn');
    if (testFailBtn) {
        testFailBtn.addEventListener('click', function () {
            console.log('🔧 پرداخت آزمایشی ناموفق فعال شد');

            document.getElementById('card_number').value = '6037 - 7991 - 9999 - 9999';
            document.getElementById('expire_date').value = '12/28';
            document.getElementById('cvv2').value = '123';

            const payButton = document.getElementById('payButton');
            const originalText = payButton.innerHTML;
            payButton.innerHTML = '<span class="spinner-border spinner-border-sm me-2"></span> در حال پردازش...';
            payButton.disabled = true;

            setTimeout(() => {
                console.log('❌ پرداخت آزمایشی ناموفق انجام شد');

                payButton.innerHTML = originalText;
                payButton.disabled = false;

                showAlert('پرداخت ناموفق بود. لطفاً مجدداً تلاش کنید.', 'danger');
            }, 2000);
        });
    }

    const paymentForm = document.getElementById('paymentForm');
    if (paymentForm) {
        paymentForm.addEventListener('submit', function (e) {
            console.log('🔒 اعتبارسنجی فرم پرداخت');

            const cardNumber = document.getElementById('card_number').value.replace(/\D/g, '');
            const expireDate = document.getElementById('expire_date').value;
            const cvv2 = document.getElementById('cvv2').value;

            if (cardNumber.length !== 16) {
                e.preventDefault();
                showAlert('شماره کارت باید ۱۶ رقم باشد', 'warning');
                return;
            }

            if (!/^\d{2}\/\d{2}$/.test(expireDate)) {
                e.preventDefault();
                showAlert('فرمت تاریخ انقضا صحیح نیست (مثال: 12/28)', 'warning');
                return;
            }

            if (!/^\d{3,4}$/.test(cvv2)) {
                e.preventDefault();
                showAlert('کد CVV2 باید ۳ یا ۴ رقم باشد', 'warning');
                return;
            }

            console.log('✅ فرم پرداخت معتبر است');
        });
    }


    function showAlert(message, type) {
        const existingAlerts = document.querySelectorAll('.custom-alert');
        existingAlerts.forEach(alert => alert.remove());

        const alertHTML = `
            <div class="alert alert-${type} alert-dismissible fade show custom-alert" role="alert" 
                 style="position: fixed; top: 20px; left: 50%; transform: translateX(-50%); z-index: 9999; min-width: 300px;">
                ${message}
                <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
            </div>
        `;

        document.body.insertAdjacentHTML('afterbegin', alertHTML);

        setTimeout(() => {
            const alert = document.querySelector('.custom-alert');
            if (alert) {
                try {
                    const bsAlert = new bootstrap.Alert(alert);
                    bsAlert.close();
                } catch (e) {
                    alert.remove();
                }
            }
        }, 5000);
    }
});


// ==================== اسکرول نرم برای لینک‌های داخلی ====================
function initializeSmoothScroll() {
    console.log('🎯 فعال‌سازی اسکرول نرم...');

    window.scrollTo(0, 0);

    const internalLinks = document.querySelectorAll('a[href*="#"]');

    internalLinks.forEach(link => {
        link.addEventListener('click', function (e) {
            const href = this.getAttribute('href');

            if (href.includes('#') && (href.includes('index') || href.startsWith('#') || window.location.pathname === '/')) {
                e.preventDefault();

                const targetId = href.split('#')[1];
                const targetElement = document.getElementById(targetId);

                if (targetElement) {
                    console.log(`🎯 اسکرول به بخش: ${targetId}`);

                    targetElement.scrollIntoView({
                        behavior: 'smooth',
                        block: 'start'
                    });

                    const mobileMenu = document.getElementById('mobileMenu');
                    const overlay = document.getElementById('overlay');
                    if (mobileMenu && mobileMenu.classList.contains('active')) {
                        mobileMenu.classList.remove('active');
                        overlay.classList.remove('active');
                        document.body.style.overflow = '';
                    }

                    const newUrl = `${window.location.pathname}#${targetId}`;
                    window.history.pushState({}, '', newUrl);
                }
            }
        });
    });
}

// ==================== هدر استیکای - بهبود یافته برای همه صفحات ====================
function initializeStickyHeader() {
    console.log('🎯 فعال‌سازی هدر استیکای برای همه صفحات...');

    const header = document.querySelector('.main-header');
    if (!header) return;

    const isHomePage = window.location.pathname === '/' ||
                      window.location.pathname === '/index' ||
                      window.location.pathname === '/home' ||
                      window.location.pathname === '';

    const slider = document.getElementById('music-slider');

    function handleScroll() {
        const scrollY = window.scrollY;

        if (isHomePage && slider) {
            const sliderRect = slider.getBoundingClientRect();
            const headerHeight = header.offsetHeight;

            if (sliderRect.bottom < headerHeight) {
                header.classList.add('scrolled');
            } else {
                header.classList.remove('scrolled');
            }
        } else {

            if (scrollY > 50) {
                header.classList.add('scrolled');
            } else {
                header.classList.remove('scrolled');
            }
        }
    }

    window.addEventListener('scroll', handleScroll);
    window.addEventListener('load', handleScroll);
    window.addEventListener('resize', handleScroll);

    handleScroll();
}


function initializeCategoryProducts() {
    console.log('🎯 فعال‌سازی مدیریت دسته‌بندی محصولات...');

    const categoryAddToCartButtons = document.querySelectorAll('.category-products .btn-add-to-cart');

    categoryAddToCartButtons.forEach(button => {
        if (button.hasAttribute('data-category-initialized')) return;
        button.setAttribute('data-category-initialized', 'true');

        button.addEventListener('click', function (e) {
            e.preventDefault();
            e.stopPropagation();

            const productId = this.getAttribute('data-product-id');
            if (productId && window.cartManager) {
                window.cartManager.addToCart(productId, this);
            }
        });
    });

    initializeCategoryScroll();

    console.log('✅ مدیریت دسته‌بندی محصولات فعال شد');
}


function initializeCategoryScroll() {
    const categoryRows = document.querySelectorAll('.category-products .products-row');

    categoryRows.forEach(row => {
        const prevBtn = row.parentElement.querySelector('.scroll-btn-prev');
        const nextBtn = row.parentElement.querySelector('.scroll-btn-next');

        if (prevBtn && nextBtn) {
            const productCard = row.querySelector('.col-md-6');
            const scrollAmount = productCard ? productCard.offsetWidth + 32 : 300;

            nextBtn.addEventListener('click', () => {
                row.scrollBy({left: -scrollAmount, behavior: 'smooth'});
            });

            prevBtn.addEventListener('click', () => {
                row.scrollBy({left: scrollAmount, behavior: 'smooth'});
            });
        }
    });
}


function showCategoryToast(type, message) {
    const toast = document.createElement('div');
    toast.className = `alert alert-${type} alert-dismissible fade show position-fixed`;
    toast.style.cssText = 'top: 20px; left: 50%; transform: translateX(-50%); z-index: 9999; min-width: 300px;';
    toast.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;
    document.body.appendChild(toast);

    setTimeout(() => {
        toast.remove();
    }, 3000);
}

// ==================== سیستم اشتراک‌گذاری مقالات ====================

function showSharePopup() {
    const popup = document.getElementById('sharePopup');
    popup.style.display = 'block';
}

function hideSharePopup() {
    const popup = document.getElementById('sharePopup');
    popup.style.display = 'none';
}

function copyToClipboard() {
    const urlInput = document.getElementById('articleUrl');

    urlInput.select();
    urlInput.setSelectionRange(0, 99999);

    navigator.clipboard.writeText(urlInput.value).then(function() {

        const copyBtn = document.querySelector('.share-copy-btn');
        copyBtn.innerHTML = '<i class="bi bi-check2"></i> کپی شد!';
        copyBtn.classList.add('success');

        setTimeout(() => {
            hideSharePopup();

            setTimeout(() => {
                copyBtn.innerHTML = '<i class="bi bi-clipboard"></i> کپی لینک';
                copyBtn.classList.remove('success');
            }, 100);
        }, 1000);

    }).catch(function(err) {
        console.error('خطا در کپی کردن:', err);
        alert('خطا در کپی کردن لینک');
    });
}

function setupSharePopupEvents() {
    document.addEventListener('click', function(e) {
        const popup = document.getElementById('sharePopup');
        const shareBtn = document.querySelector('[onclick="showSharePopup()"]');

        if (popup.style.display === 'block' &&
            !popup.contains(e.target) &&
            !shareBtn.contains(e.target)) {
            hideSharePopup();
        }
    });
}

function initializeShareSystem() {
    console.log('🔗 سیستم اشتراک‌گذاری فعال شد');
    setupSharePopupEvents();
}

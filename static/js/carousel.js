// carousel.js - Control del carrusel de cards

class Carousel {
    constructor(container) {
        this.carousel = container;
        this.wrapper = this.carousel.querySelector('.carousel-wrapper');
        this.container = this.carousel.querySelector('.carousel-container');
        this.cards = Array.from(this.container.querySelectorAll('.grupo1'));
        this.prevBtn = this.carousel.querySelector('.carousel-button.prev');
        this.nextBtn = this.carousel.querySelector('.carousel-button.next');
        this.indicatorsContainer = document.querySelector('.carousel-indicators');
        
        this.currentIndex = 0;
        this.cardsPerView = this.getCardsPerView();
        this.totalSlides = Math.ceil(this.cards.length / this.cardsPerView);
        
        this.init();
    }
    
    getCardsPerView() {
        const width = window.innerWidth;
        if (width < 768) return 1;
        if (width < 1024) return 2;
        return 3;
    }
    
    init() {
        this.createIndicators();
        this.updateButtons();
        this.setupEventListeners();
        this.setupResponsive();
    }
    
    createIndicators() {
        this.indicatorsContainer.innerHTML = '';
        
        for (let i = 0; i < this.totalSlides; i++) {
            const dot = document.createElement('div');
            dot.className = `dot ${i === 0 ? 'active' : ''}`;
            dot.addEventListener('click', () => this.goToSlide(i));
            this.indicatorsContainer.appendChild(dot);
        }
    }
    
    setupEventListeners() {
        this.prevBtn.addEventListener('click', () => this.prev());
        this.nextBtn.addEventListener('click', () => this.next());
        
        // Navegación con teclado
        document.addEventListener('keydown', (e) => {
            if (e.key === 'ArrowLeft') this.prev();
            if (e.key === 'ArrowRight') this.next();
        });
        
        // Touch events para móviles
        let startX = 0;
        let endX = 0;
        
        this.container.addEventListener('touchstart', (e) => {
            startX = e.touches[0].clientX;
        });
        
        this.container.addEventListener('touchend', (e) => {
            endX = e.changedTouches[0].clientX;
            this.handleSwipe(startX, endX);
        });
    }
    
    handleSwipe(startX, endX) {
        const diff = startX - endX;
        const swipeThreshold = 50;
        
        if (Math.abs(diff) > swipeThreshold) {
            if (diff > 0) {
                this.next();
            } else {
                this.prev();
            }
        }
    }
    
    setupResponsive() {
        window.addEventListener('resize', () => {
            this.cardsPerView = this.getCardsPerView();
            this.totalSlides = Math.ceil(this.cards.length / this.cardsPerView);
            this.createIndicators();
            this.goToSlide(0);
        });
    }
    
    prev() {
        if (this.currentIndex > 0) {
            this.currentIndex--;
            this.updateCarousel();
        }
    }
    
    next() {
        if (this.currentIndex < this.totalSlides - 1) {
            this.currentIndex++;
            this.updateCarousel();
        }
    }
    
    goToSlide(index) {
        this.currentIndex = index;
        this.updateCarousel();
    }
    
    updateCarousel() {
        const cardWidth = this.cards[0].offsetWidth + 32; // width + gap
        const translateX = -this.currentIndex * cardWidth * this.cardsPerView;
        
        this.container.style.transform = `translateX(${translateX}px)`;
        this.updateButtons();
        this.updateIndicators();
    }
    
    updateButtons() {
        this.prevBtn.disabled = this.currentIndex === 0;
        this.nextBtn.disabled = this.currentIndex === this.totalSlides - 1;
        
        // Estilos visuales para botones deshabilitados
        if (this.prevBtn.disabled) {
            this.prevBtn.style.opacity = '0.5';
            this.prevBtn.style.cursor = 'not-allowed';
        } else {
            this.prevBtn.style.opacity = '1';
            this.prevBtn.style.cursor = 'pointer';
        }
        
        if (this.nextBtn.disabled) {
            this.nextBtn.style.opacity = '0.5';
            this.nextBtn.style.cursor = 'not-allowed';
        } else {
            this.nextBtn.style.opacity = '1';
            this.nextBtn.style.cursor = 'pointer';
        }
    }
    
    updateIndicators() {
        const dots = this.indicatorsContainer.querySelectorAll('.dot');
        dots.forEach((dot, index) => {
            dot.classList.toggle('active', index === this.currentIndex);
        });
    }
    
    // Auto-play opcional
    startAutoPlay(interval = 5000) {
        this.autoPlayInterval = setInterval(() => {
            if (this.currentIndex < this.totalSlides - 1) {
                this.next();
            } else {
                this.goToSlide(0);
            }
        }, interval);
    }
    
    stopAutoPlay() {
        if (this.autoPlayInterval) {
            clearInterval(this.autoPlayInterval);
        }
    }
}

// Inicializar el carrusel cuando el DOM esté listo
document.addEventListener('DOMContentLoaded', function() {
    const carouselElement = document.querySelector('.carousel');
    if (carouselElement) {
        const carousel = new Carousel(carouselElement);
        
        // Opcional: Iniciar auto-play (descomenta la siguiente línea si lo quieres)
        // carousel.startAutoPlay();
        
        // Pausar auto-play cuando el mouse está sobre el carrusel
        carouselElement.addEventListener('mouseenter', () => {
            carousel.stopAutoPlay();
        });
        
        carouselElement.addEventListener('mouseleave', () => {
            // Opcional: Reanudar auto-play (descomenta si usas auto-play)
            // carousel.startAutoPlay();
        });
    }
});
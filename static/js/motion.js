const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
const spring = 'cubic-bezier(0.34, 1.56, 0.64, 1)';

function burst(x, y, count, spread) {
    for (let i = 0; i < count; i++) {
        const heart = document.createElement('span');
        heart.className = 'heart';
        heart.style.left = x + 'px';
        heart.style.top = y + 'px';
        document.body.append(heart);
        const dx = (Math.random() - 0.5) * spread;
        const dy = -Math.random() * spread;
        const animation = heart.animate(
            [
                { transform: 'scale(0.4) rotate(45deg)', opacity: 1 },
                { transform: `translate(${dx}px, ${dy}px) scale(1.2) rotate(45deg)`, opacity: 1 },
                { transform: `translate(${dx * 1.3}px, ${dy + 120}px) scale(0.6) rotate(45deg)`, opacity: 0 }
            ],
            { duration: 900 + Math.random() * 500, easing: 'cubic-bezier(0.22, 1, 0.36, 1)' }
        );
        animation.onfinish = () => heart.remove();
    }
}

function fly(form) {
    const image = document.querySelector('.detail-media img');
    const cart = document.querySelector('[data-cart]');
    const button = form.querySelector('button');
    const box = button.getBoundingClientRect();
    burst(box.left + box.width / 2, box.top, 14, 220);
    if (!image || !cart) {
        return Promise.resolve();
    }
    const from = image.getBoundingClientRect();
    const to = cart.getBoundingClientRect();
    const copy = image.cloneNode();
    copy.className = 'flying';
    Object.assign(copy.style, {
        left: from.left + 'px',
        top: from.top + 'px',
        width: from.width + 'px',
        height: from.height + 'px',
        viewTransitionName: 'none'
    });
    document.body.append(copy);
    const dx = to.left + to.width / 2 - (from.left + from.width / 2);
    const dy = to.top + to.height / 2 - (from.top + from.height / 2);
    const flight = copy.animate(
        [
            { transform: 'none', opacity: 1 },
            { transform: `translate(${dx}px, ${dy}px) scale(0.06) rotate(25deg)`, opacity: 0.6 }
        ],
        { duration: 700, easing: 'cubic-bezier(0.6, 0, 0.2, 1)', fill: 'forwards' }
    );
    return flight.finished.then(() => {
        copy.remove();
        cart.animate(
            [{ transform: 'scale(1)' }, { transform: 'scale(1.35)' }, { transform: 'scale(1)' }],
            { duration: 350, easing: spring }
        );
        return new Promise(done => setTimeout(done, 250));
    });
}

function slideOut(form) {
    return form.closest('.row').animate(
        [
            { transform: 'none', opacity: 1 },
            { transform: 'translateX(-110%)', opacity: 0 }
        ],
        { duration: 350, easing: 'ease-in', fill: 'forwards' }
    ).finished;
}

if (!calm) {
    document.querySelectorAll('form[data-fly], form[data-remove]').forEach(form => {
        form.addEventListener('submit', event => {
            event.preventDefault();
            if (form.dataset.busy) {
                return;
            }
            form.dataset.busy = 'yes';
            const play = form.hasAttribute('data-fly') ? fly(form) : slideOut(form);
            play.then(() => form.submit());
        });
    });

    addEventListener('pageshow', event => {
        if (event.persisted) {
            location.reload();
        }
    });

    if (matchMedia('(hover: hover)').matches) {
        document.querySelectorAll('.product-grid li:not(.empty)').forEach(card => {
            card.addEventListener('pointermove', event => {
                const box = card.getBoundingClientRect();
                const x = (event.clientX - box.left) / box.width - 0.5;
                const y = (event.clientY - box.top) / box.height - 0.5;
                card.style.transform = `perspective(700px) rotateY(${x * 14}deg) rotateX(${-y * 14}deg)`;
                card.style.setProperty('--x', (x + 0.5) * 100 + '%');
                card.style.setProperty('--y', (y + 0.5) * 100 + '%');
            });
            card.addEventListener('pointerleave', () => {
                card.style.transform = '';
            });
        });
    }

    if (document.querySelector('[data-cart-page] .message.success')) {
        burst(innerWidth / 2, innerHeight / 2, 60, 600);
    }
}

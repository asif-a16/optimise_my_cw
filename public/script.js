/*
  Its been a while since I wrote any actual pure javascript
  so this is a little all over the place, but its just for the documentation
  so isnt the end of the world.
*/

const CLASSES = {
    DROPDOWN_BTN: '.dropdown-btn',
    NAV_GROUP: '.nav-group',
    ACCORDION_HEADER: '.accordion-header',
    ACCORDION_ITEM: '.accordion-item',
    CODE_CONTAINER: '.code-container',
    CODE_HEADER: '.code-header',
    CODE_PRE: 'pre code',
    COPY_BTN: 'copy-button',
    COPY_BTN_COPIED: 'copied',
    ACTIVE: 'active',
    DARK_MODE: 'dark-mode'
};

document.addEventListener('click', (e) => {
    // Sidebar
    const dropdownBtn = e.target.closest(CLASSES.DROPDOWN_BTN);
    if (dropdownBtn) {
        const parent = dropdownBtn.parentElement;

        document.querySelectorAll(CLASSES.NAV_GROUP).forEach(group => {
            if (group !== parent) group.classList.remove(CLASSES.ACTIVE);
        });

        parent.classList.toggle(CLASSES.ACTIVE);
        return;
    }

    // Accordion management
    const accordionHeader = e.target.closest(CLASSES.ACCORDION_HEADER);
    if (accordionHeader) {
        const item = accordionHeader.parentElement;

        document.querySelectorAll(CLASSES.ACCORDION_ITEM).forEach(otherItem => {
            if (otherItem !== item) otherItem.classList.remove(CLASSES.ACTIVE);
        });

        item.classList.toggle(CLASSES.ACTIVE);
        return;
    }
});

document.addEventListener('DOMContentLoaded', () => {
    const themeBtn = document.querySelector('theme-toggle');
    const body = document.body;

    const savedTheme = localStorage.getItem('theme');
    if (savedTheme === 'dark') body.classList.add(CLASSES.DARK_MODE);

    if (themeBtn) {
        themeBtn.addEventListener('click', () => {
            body.classList.toggle(CLASSES.DARK_MODE);
            localStorage.setItem('theme', body.classList.contains(CLASSES.DARK_MODE) ? 'dark' : 'light');
        });
    }

    const codeBlocks = document.querySelectorAll(CLASSES.CODE_CONTAINER);
    codeBlocks.forEach(container => {
        const header = container.querySelector(CLASSES.CODE_HEADER);
        const codeElement = container.querySelector(CLASSES.CODE_PRE);

        if (header && codeElement && !header.querySelector(`.${CLASSES.COPY_BTN}`)) {
            const copyBtn = document.createElement('button');
            copyBtn.className = CLASSES.COPY_BTN;
            copyBtn.innerHTML = 'Copy';

            copyBtn.addEventListener('click', (e) => {
                e.stopPropagation();
                const text = codeElement.innerText.trim();
                navigator.clipboard.writeText(text).then(() => {
                    copyBtn.innerText = 'Copied!';
                    copyBtn.classList.add(CLASSES.COPY_BTN_COPIED);
                    setTimeout(() => {
                        copyBtn.innerText = 'Copy';
                        copyBtn.classList.remove(CLASSES.COPY_BTN_COPIED);
                    }, 2000);
                });
            });
            header.appendChild(copyBtn);
        }
    });
});

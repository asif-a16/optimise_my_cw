document.addEventListener('click', (e) => {
    // 1. Sidebar Dropdown Logic
    const dropdownBtn = e.target.closest('.dropdown-btn');
    if (dropdownBtn) {
        const parent = dropdownBtn.parentElement;

        // Close other groups
        document.querySelectorAll('.nav-group').forEach(group => {
            if (group !== parent) group.classList.remove('active');
        });

        // Toggle current group
        parent.classList.toggle('active');
        return; // Exit early
    }

    // 2. Accordion Logic
    const accordionHeader = e.target.closest('.accordion-header');
    if (accordionHeader) {
        const item = accordionHeader.parentElement;

        // Optional: Close other items
        document.querySelectorAll('.accordion-item').forEach(otherItem => {
            if (otherItem !== item) otherItem.classList.remove('active');
        });

        item.classList.toggle('active');
        return;
    }
});

// Theme Toggle and Code Copy logic (These need specific initialization)
document.addEventListener('DOMContentLoaded', () => {
    // 3. Theme Toggle Logic
    // Note: We search for the tag <theme-toggle> since you removed the ID
    const themeBtn = document.querySelector('theme-toggle');
    const body = document.body;

    const savedTheme = localStorage.getItem('theme');
    if (savedTheme === 'dark') body.classList.add('dark-mode');

    if (themeBtn) {
        themeBtn.addEventListener('click', () => {
            body.classList.toggle('dark-mode');
            localStorage.setItem('theme', body.classList.contains('dark-mode') ? 'dark' : 'light');
        });
    }

    // 4. Code Copy Logic
    // We run this once on load. If you add code blocks dynamically later,
    // we'd move this to a function.
    const codeBlocks = document.querySelectorAll('.code-container');
    codeBlocks.forEach(container => {
        const header = container.querySelector('.code-header');
        const codeElement = container.querySelector('pre code');

        if (header && codeElement && !header.querySelector('.copy-button')) {
            const copyBtn = document.createElement('button');
            copyBtn.className = 'copy-button';
            copyBtn.innerHTML = 'Copy';

            copyBtn.addEventListener('click', (e) => {
                e.stopPropagation(); // Don't trigger other clicks
                const text = codeElement.innerText.trim();
                navigator.clipboard.writeText(text).then(() => {
                    copyBtn.innerText = 'Copied!';
                    copyBtn.classList.add('copied');
                    setTimeout(() => {
                        copyBtn.innerText = 'Copy';
                        copyBtn.classList.remove('copied');
                    }, 2000);
                });
            });
            header.appendChild(copyBtn);
        }
    });
});

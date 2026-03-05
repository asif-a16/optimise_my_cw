document.addEventListener('DOMContentLoaded', () => {
    const dropdownBtns = document.querySelectorAll('.dropdown-btn');

    const themeToggle = document.getElementById('theme-toggle');
    const body = document.body;

    const savedTheme = localStorage.getItem('theme');
    if (savedTheme === 'dark') {
        body.classList.add('dark-mode');
    }

    themeToggle.addEventListener('click', () => {
        body.classList.toggle('dark-mode');

        // Save preference
        if (body.classList.contains('dark-mode')) {
            localStorage.setItem('theme', 'dark');
        } else {
            localStorage.setItem('theme', 'light');
        }
    });

    dropdownBtns.forEach(btn => {
        btn.addEventListener('click', function() {
            const parent = this.parentElement;

            // Toggle the active class on the parent li
            parent.classList.toggle('active');

            document.querySelectorAll('.nav-group').forEach(group => {
               if (group !== parent) group.classList.remove('active');
            });
        });
    });

    const accordionHeaders = document.querySelectorAll('.accordion-header');

    accordionHeaders.forEach(header => {
        header.addEventListener('click', () => {
            const item = header.parentElement;

            // Toggle active class
            item.classList.toggle('active');

            // Optional: Close other items when one opens
            document.querySelectorAll('.accordion-item').forEach(otherItem => {
                if (otherItem !== item) {
                    otherItem.classList.remove('active');
                }
            });
        });
    });

    const codeBlocks = document.querySelectorAll('.code-container');
    codeBlocks.forEach(container => {
        const header = container.querySelector('.code-header');
        const codeElement = container.querySelector('pre code');

        if (header && codeElement) {
            // Create the button
            const copyBtn = document.createElement('button');
            copyBtn.className = 'copy-button';
            copyBtn.innerHTML = 'Copy';

            // Add click functionality
            copyBtn.addEventListener('click', () => {
                const text = codeElement.innerText.trim();
                navigator.clipboard.writeText(text).then(() => {
                    // Feedback UI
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

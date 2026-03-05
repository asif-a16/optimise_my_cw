class ThemeToggle extends HTMLElement {
    connectedCallback() {
        this.innerHTML = `
          <button id="theme-toggle" style="position: fixed; top: 10px; right: 10px; cursor:pointer; border:none; background:none; font-size: 1.2rem; z-index: 1000;">
              🌓
          </button>
        `;
    }
}
customElements.define('theme-toggle', ThemeToggle);

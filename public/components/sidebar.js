class WikiSidebar extends HTMLElement {
    connectedCallback() {
        this.innerHTML = `
          <nav class="sidebar">
              <div class="sidebar-header">
                  <h2>Wiki</h2>
              </div>

              <ul class="nav-links">
                  <li class="nav-group">
                      <button class="dropdown-btn">
                          <span class="label">API</span>
                          <span class="arrow">▸</span>
                      </button>
                      <ul class="subtabs">
                          <li><a href="/pages/api/index.html#api-bg">Quick Start</a></li>
                          <li><a href="/pages/api/index.html#endpoints-summary">Endpoints</a></li>
                          <li><a href="/pages/api/index.html#for-developers">For Developers</a></li>
                          <li><a href="/pages/api/index.html#api-docs">Docs</a></li>
                      </ul>
                  </li>

                  <li class="nav-group">
                      <button class="dropdown-btn">
                          <span class="label">Scientia</span>
                          <span class="arrow">▸</span>
                      </button>
                      <ul class="subtabs">
                          <li><a href="/pages/scientia/index.html#sci-overview">Overview</a></li>
                          <li><a href="/pages/scientia/index.html#sci-using">Using Scientia</a></li>
                          <li><a href="/pages/scientia/index.html#sci-developers">For Developers</a></li>
                          <li><a href="/pages/scientia/index.html#sci-links">Links</a></li>

                      </ul>
                  </li>
              </ul>
          </nav>
        `;
    }
}
customElements.define('wiki-sidebar', WikiSidebar);

// Centralized API configuration for frontend.
// Exposes `window.API_PORT`, `window.API_BASE` and `window.authFetchGlobal`.
(function () {
  // Default port for backend API — change here to affect all frontend scripts.
  const DEFAULT_API_PORT = 5000;

  // Allow an override from a global variable set before this script (e.g., in HTML)
  window.API_PORT = window.API_PORT || DEFAULT_API_PORT;

  // Build API base URL from current location and configured port.
  // If someone already set window.API_BASE before, keep it.
  if (!window.API_BASE) {
    const proto = location.protocol || "http:";
    const host = location.hostname || "localhost";
    window.API_BASE = proto + "//" + host + ":" + String(window.API_PORT);
  }

  // A small global helper for credentialed fetches to the API.
  window.authFetchGlobal = async function (url, options = {}) {
    options = Object.assign({}, options);
    options.credentials = options.credentials || "include";
    options.headers = Object.assign({}, options.headers || {});

    const target =
      typeof url === "string" && url.startsWith("/api/")
        ? window.API_BASE + url
        : url;
    return fetch(target, options);
  };

  // For convenience, expose a function that mirrors authFetch behavior used in admin.js
  window.ensureApiConfig = function () {
    return { base: window.API_BASE, port: window.API_PORT };
  };

  // Theme management
  const THEME_STORAGE_KEY = 'vibejam-theme';
  
  // Initialize theme on load
  function initTheme() {
    const savedTheme = localStorage.getItem(THEME_STORAGE_KEY) || 'light';
    document.documentElement.setAttribute('data-theme', savedTheme);
    updateThemeToggle(savedTheme);
  }
  
  function toggleTheme() {
    const currentTheme = document.documentElement.getAttribute('data-theme') || 'light';
    const newTheme = currentTheme === 'light' ? 'dark' : 'light';
    
    console.log('Toggling theme:', currentTheme, '->', newTheme);
    
    document.documentElement.setAttribute('data-theme', newTheme);
    localStorage.setItem(THEME_STORAGE_KEY, newTheme);
    
    console.log('Theme attribute set to:', document.documentElement.getAttribute('data-theme'));
    
    updateThemeToggle(newTheme);
    
    // Force a repaint to ensure theme applies
    document.body.style.transition = 'none';
    document.body.offsetHeight; // Trigger reflow
    document.body.style.transition = '';
    
    // Force CSS variable update
    const root = document.documentElement;
    root.style.setProperty('forced-theme-update', 'true');
    setTimeout(() => root.style.removeProperty('forced-theme-update'), 100);
    
    // Update CodeMirror theme if editor is available
    if (window.editor) {
      const cmTheme = newTheme === 'dark' ? 'material-darker' : 'default';
      window.editor.setOption('theme', cmTheme);
    }
    
    console.log('Theme toggle completed');
  }
  
  function updateThemeToggle(theme) {
    const toggle = document.getElementById('theme-toggle');
    if (toggle) {
      const icon = toggle.querySelector('i');
      const text = toggle.querySelector('span') || toggle;
      
      if (theme === 'dark') {
        icon.className = 'fas fa-sun';
        if (text !== toggle) text.textContent = ' Светлая тема';
        toggle.title = 'Переключить на светлую тему';
      } else {
        icon.className = 'fas fa-moon';
        if (text !== toggle) text.textContent = ' Темная тема';
        toggle.title = 'Переключить на темную тему';
      }
    }
  }
  
  // Make functions globally available
  window.toggleTheme = toggleTheme;
  window.initTheme = initTheme;
  
  // Auto-initialize when DOM is ready
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', function() {
      initTheme();
      setupThemeToggle();
      observeThemeToggle();
    });
  } else {
    initTheme();
    setupThemeToggle();
    observeThemeToggle();
  }
  
  // Setup theme toggle click handlers
  function setupThemeToggle() {
    const themeToggle = document.getElementById('theme-toggle');
    console.log('Setting up theme toggle, button found:', !!themeToggle);
    if (themeToggle) {
      attachClickListener(themeToggle);
    } else {
      console.log('Theme toggle button not found in DOM');
    }
  }
  
  function attachClickListener(button) {
    // Remove existing listeners to avoid duplicates
    const newButton = button.cloneNode(true);
    button.parentNode.replaceChild(newButton, button);
    
    newButton.addEventListener('click', function(e) {
      e.preventDefault();
      e.stopPropagation();
      console.log('Theme toggle clicked!');
      toggleTheme();
    });
    console.log('Theme toggle handler attached successfully');
  }
  
  // Watch for theme toggle buttons being added to DOM
  function observeThemeToggle() {
    const observer = new MutationObserver(function(mutations) {
      mutations.forEach(function(mutation) {
        if (mutation.type === 'childList') {
          mutation.addedNodes.forEach(function(node) {
            if (node.nodeType === 1) { // Element node
              // Check if this node or its children contain theme toggle
              const themeToggle = node.id === 'theme-toggle' ? node : 
                                node.querySelector ? node.querySelector('#theme-toggle') : null;
              if (themeToggle) {
                console.log('Theme toggle button detected via observer');
                attachClickListener(themeToggle);
              }
            }
          });
        }
      });
    });
    
    observer.observe(document.body, {
      childList: true,
      subtree: true
    });
  }
})();

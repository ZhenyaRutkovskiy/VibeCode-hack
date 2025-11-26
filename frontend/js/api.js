// Centralized API configuration for frontend.
// Exposes `window.API_PORT`, `window.API_BASE` and `window.authFetchGlobal`.
(function(){
    // Default port for backend API — change here to affect all frontend scripts.
    const DEFAULT_API_PORT = 5000;

    // Allow an override from a global variable set before this script (e.g., in HTML)
    window.API_PORT = window.API_PORT || DEFAULT_API_PORT;

    // Build API base URL from current location and configured port.
    // If someone already set window.API_BASE before, keep it.
    if (!window.API_BASE) {
        const proto = location.protocol || 'http:';
        const host = location.hostname || 'localhost';
        window.API_BASE = proto + '//' + host + ':' + String(window.API_PORT);
    }

    // A small global helper for credentialed fetches to the API.
    window.authFetchGlobal = async function(url, options = {}) {
        options = Object.assign({}, options);
        options.credentials = options.credentials || 'include';
        options.headers = Object.assign({}, options.headers || {});

        const target = (typeof url === 'string' && url.startsWith('/api/')) ? (window.API_BASE + url) : url;
        return fetch(target, options);
    };

    // For convenience, expose a function that mirrors authFetch behavior used in admin.js
    window.ensureApiConfig = function() {
        return { base: window.API_BASE, port: window.API_PORT };
    };
})();

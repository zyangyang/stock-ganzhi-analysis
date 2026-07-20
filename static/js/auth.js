(function(global) {
    'use strict';

    const TOKEN_KEY = 'danpiao_auth_token';
    const USER_CACHE_KEY = 'danpiao_user_cache';
    const USER_CACHE_TTL_MS = 5 * 60 * 1000;
    const LOGIN_PATH = '/login';

    function getToken() {
        return localStorage.getItem(TOKEN_KEY);
    }

    function setToken(token) {
        localStorage.setItem(TOKEN_KEY, token);
        clearUserCache();
    }

    function clearToken() {
        localStorage.removeItem(TOKEN_KEY);
        clearUserCache();
    }

    function getCachedUser() {
        try {
            const raw = sessionStorage.getItem(USER_CACHE_KEY);
            if (!raw) return null;
            const cached = JSON.parse(raw);
            if (Date.now() - cached.timestamp > USER_CACHE_TTL_MS) {
                sessionStorage.removeItem(USER_CACHE_KEY);
                return null;
            }
            return cached.user;
        } catch (e) {
            return null;
        }
    }

    function setCachedUser(user) {
        try {
            sessionStorage.setItem(USER_CACHE_KEY, JSON.stringify({
                timestamp: Date.now(),
                user
            }));
        } catch (e) {
            // sessionStorage 可能被禁用，忽略
        }
    }

    function clearUserCache() {
        try {
            sessionStorage.removeItem(USER_CACHE_KEY);
        } catch (e) { /* ignore */ }
    }

    function redirectToLogin() {
        clearToken();
        window.location.href = LOGIN_PATH;
    }

    async function apiFetch(url, options = {}) {
        const token = getToken();
        const headers = new Headers(options.headers || {});
        
        if (token) {
            headers.set('Authorization', `Bearer ${token}`);
        }
        
        if (!headers.has('Content-Type') && options.body) {
            if (typeof options.body === 'string') {
                headers.set('Content-Type', 'application/json');
            }
        }

        const response = await fetch(url, {
            ...options,
            headers
        });

        if (response.status === 401) {
            redirectToLogin();
            throw new Error('未登录或登录已过期');
        }

        return response;
    }

    async function checkAuth(requiredRole = null) {
        const token = getToken();

        if (!token) {
            return { valid: false, needRedirect: true };
        }

        const cachedUser = getCachedUser();
        if (cachedUser) {
            if (requiredRole && cachedUser.role !== requiredRole) {
                return { valid: false, needRedirect: true, isAdmin: cachedUser.role === 'admin' };
            }
            return { valid: true, user: cachedUser, isAdmin: cachedUser.role === 'admin' };
        }

        try {
            const response = await apiFetch('/auth/me');

            if (!response.ok) {
                if (response.status === 401 || response.status === 403) {
                    return { valid: false, needRedirect: true };
                }
                return { valid: false, needRedirect: false };
            }

            const data = await response.json();
            setCachedUser(data);

            if (requiredRole && data.role !== requiredRole) {
                return { valid: false, needRedirect: true, isAdmin: data.role === 'admin' };
            }

            return { valid: true, user: data, isAdmin: data.role === 'admin' };
        } catch (error) {
            console.error('认证检查失败:', error);
            return { valid: false, needRedirect: true };
        }
    }

    async function handleAuthCheck(requiredRole = null) {
        const result = await checkAuth(requiredRole);
        
        if (result.needRedirect) {
            redirectToLogin();
            return null;
        }

        if (!result.valid) {
            alert('认证失败，请重新登录');
            redirectToLogin();
            return null;
        }

        return result;
    }

    function logout() {
        clearToken();
        redirectToLogin();
    }

    function createLogoutButton(containerId) {
        const container = document.getElementById(containerId);
        if (!container) return;

        const button = document.createElement('button');
        button.className = 'text-white hover:text-gray-200 px-3 py-1 rounded hover:bg-white/10 transition-colors flex items-center';
        button.innerHTML = '<i class="fa fa-sign-out mr-2"></i>退出登录';
        button.addEventListener('click', logout);
        
        container.innerHTML = '';
        container.appendChild(button);
    }

    function createAdminLink(containerId) {
        const container = document.getElementById(containerId);
        if (!container) return;

        const link = document.createElement('a');
        link.href = '/admin';
        link.className = 'text-white hover:text-gray-200 px-3 py-1 rounded hover:bg-white/10 transition-colors flex items-center mr-2';
        link.innerHTML = '<i class="fa fa-cog mr-2"></i>管理后台';
        
        container.innerHTML = '';
        container.appendChild(link);
    }

    const Auth = {
        getToken,
        setToken,
        clearToken,
        redirectToLogin,
        apiFetch,
        checkAuth,
        handleAuthCheck,
        logout,
        createLogoutButton,
        createAdminLink
    };

    global.Auth = Auth;
})(window);

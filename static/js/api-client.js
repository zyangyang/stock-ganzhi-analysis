/**
 * API 客户端工具库
 * 
 * 提供统一的 API 请求处理和错误处理功能
 * 
 * @author 开发团队
 * @version 1.0.0
 */

// API 基础配置 - 自动检测API地址
const API_BASE_URL = typeof window !== 'undefined' && window.location.protocol !== 'file:' 
    ? `${window.location.protocol}//${window.location.hostname}:8001` 
    : 'http://localhost:8001';

const API_CONFIG = {
    baseURL: window.API_BASE_URL || API_BASE_URL,
    timeout: 30000,  // 30秒超时
    retries: 3,      // 重试次数
    retryDelay: 1000 // 重试延迟（毫秒）
};

/**
 * API 错误类
 */
class ApiError extends Error {
    /**
     * @param {string} message - 错误信息
     * @param {number} status - HTTP 状态码
     * @param {object} data - 错误响应数据
     */
    constructor(message, status = 0, data = null) {
        super(message);
        this.name = 'ApiError';
        this.status = status;
        this.data = data;
    }
}

/**
 * 网络错误类
 */
class NetworkError extends Error {
    constructor(message = '网络连接失败，请检查网络后重试') {
        super(message);
        this.name = 'NetworkError';
    }
}

/**
 * 超时错误类
 */
class TimeoutError extends Error {
    constructor(message = '请求超时，请稍后重试') {
        super(message);
        this.name = 'TimeoutError';
    }
}

/**
 * 显示错误提示
 * @param {string} message - 错误信息
 * @param {string} type - 提示类型: 'error' | 'success' | 'warning' | 'info'
 * @param {number} duration - 显示时长（毫秒）
 */
function showNotification(message, type = 'error', duration = 3000) {
    // 查找或创建通知容器
    let container = document.getElementById('notification-container');
    if (!container) {
        container = document.createElement('div');
        container.id = 'notification-container';
        container.style.cssText = `
            position: fixed;
            top: 20px;
            right: 20px;
            z-index: 9999;
            display: flex;
            flex-direction: column;
            gap: 10px;
        `;
        document.body.appendChild(container);
    }

    // 创建通知元素
    const notification = document.createElement('div');
    const colors = {
        error: 'bg-red-500',
        success: 'bg-green-500',
        warning: 'bg-yellow-500',
        info: 'bg-blue-500'
    };
    const icons = {
        error: 'fa-exclamation-circle',
        success: 'fa-check-circle',
        warning: 'fa-exclamation-triangle',
        info: 'fa-info-circle'
    };

    notification.className = `${colors[type]} text-white px-4 py-3 rounded-lg shadow-lg flex items-center gap-2 min-w-[300px] transform transition-all duration-300 translate-x-full`;
    notification.innerHTML = `
        <i class="fa ${icons[type]}"></i>
        <span class="flex-1">${message}</span>
        <button onclick="this.parentElement.remove()" class="hover:opacity-80">
            <i class="fa fa-times"></i>
        </button>
    `;

    container.appendChild(notification);

    // 动画显示
    requestAnimationFrame(() => {
        notification.classList.remove('translate-x-full');
    });

    // 自动关闭
    if (duration > 0) {
        setTimeout(() => {
            notification.classList.add('translate-x-full', 'opacity-0');
            setTimeout(() => notification.remove(), 300);
        }, duration);
    }

    return notification;
}

/**
 * 显示加载状态
 * @param {boolean} show - 是否显示
 * @param {string} message - 加载提示文字
 */
function showLoading(show = true, message = '加载中...') {
    let loadingEl = document.getElementById('global-loading');
    
    if (show) {
        if (!loadingEl) {
            loadingEl = document.createElement('div');
            loadingEl.id = 'global-loading';
            loadingEl.className = 'fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50';
            loadingEl.innerHTML = `
                <div class="bg-white p-6 rounded-lg flex items-center space-x-4 shadow-lg">
                    <div class="w-8 h-8 border-4 border-blue-500 border-t-transparent rounded-full animate-spin"></div>
                    <p class="font-medium text-gray-700" id="loading-message">${message}</p>
                </div>
            `;
            document.body.appendChild(loadingEl);
        } else {
            const msgEl = document.getElementById('loading-message');
            if (msgEl) msgEl.textContent = message;
            loadingEl.classList.remove('hidden');
        }
    } else if (loadingEl) {
        loadingEl.classList.add('hidden');
    }
}

/**
 * 带超时的 fetch 请求
 * @param {string} url - 请求 URL
 * @param {object} options - fetch 选项
 * @param {number} timeout - 超时时间（毫秒）
 * @returns {Promise<Response>}
 */
async function fetchWithTimeout(url, options = {}, timeout = API_CONFIG.timeout) {
    const controller = new AbortController();
    const timeoutId = setTimeout(() => controller.abort(), timeout);
    
    try {
        const response = await fetch(url, {
            ...options,
            signal: controller.signal
        });
        clearTimeout(timeoutId);
        return response;
    } catch (error) {
        clearTimeout(timeoutId);
        if (error.name === 'AbortError') {
            throw new TimeoutError();
        }
        throw error;
    }
}

/**
 * 发送 API 请求（带重试机制）
 * @param {string} endpoint - API 端点
 * @param {object} options - 请求选项
 * @param {number} retryCount - 当前重试次数
 * @returns {Promise<object>}
 */
async function apiRequest(endpoint, options = {}, retryCount = 0) {
    const url = endpoint.startsWith('http') ? endpoint : `${API_CONFIG.baseURL}${endpoint}`;
    
    const defaultOptions = {
        headers: {
            'Content-Type': 'application/json',
            'Accept': 'application/json'
        }
    };

    try {
        showLoading(true, options.loadingMessage || '加载中...');
        
        const response = await fetchWithTimeout(url, {
            ...defaultOptions,
            ...options,
            headers: {
                ...defaultOptions.headers,
                ...options.headers
            }
        });

        showLoading(false);

        // 处理 HTTP 错误状态
        if (!response.ok) {
            let errorData = null;
            try {
                errorData = await response.json();
            } catch (e) {
                // 响应不是 JSON 格式
            }
            
            const errorMessage = errorData?.detail || errorData?.message || `请求失败: ${response.status}`;
            throw new ApiError(errorMessage, response.status, errorData);
        }

        // 解析响应数据
        const data = await response.json();
        return data;

    } catch (error) {
        showLoading(false);

        // 网络错误重试
        if (error instanceof TypeError && retryCount < API_CONFIG.retries) {
            console.warn(`请求失败，${API_CONFIG.retries - retryCount}秒后重试...`);
            await new Promise(resolve => setTimeout(resolve, API_CONFIG.retryDelay));
            return apiRequest(endpoint, options, retryCount + 1);
        }

        // 转换错误类型
        if (error instanceof TypeError) {
            throw new NetworkError();
        }
        
        throw error;
    }
}

/**
 * GET 请求
 * @param {string} endpoint - API 端点
 * @param {object} params - URL 参数
 * @param {object} options - 额外选项
 * @returns {Promise<object>}
 */
async function apiGet(endpoint, params = {}, options = {}) {
    const queryString = new URLSearchParams(params).toString();
    const url = queryString ? `${endpoint}?${queryString}` : endpoint;
    return apiRequest(url, { ...options, method: 'GET' });
}

/**
 * POST 请求
 * @param {string} endpoint - API 端点
 * @param {object} data - 请求体数据
 * @param {object} options - 额外选项
 * @returns {Promise<object>}
 */
async function apiPost(endpoint, data = {}, options = {}) {
    return apiRequest(endpoint, {
        ...options,
        method: 'POST',
        body: JSON.stringify(data)
    });
}

/**
 * 处理 API 错误的统一函数
 * @param {Error} error - 错误对象
 * @param {object} options - 处理选项
 * @returns {object|null}
 */
function handleApiError(error, options = {}) {
    const { 
        showNotification: showNotif = true,
        defaultValue = null,
        context = ''
    } = options;

    let message = '操作失败，请稍后重试';
    let type = 'error';

    if (error instanceof ApiError) {
        switch (error.status) {
            case 400:
                message = error.message || '请求参数错误';
                break;
            case 401:
                message = '登录已过期，请重新登录';
                break;
            case 403:
                message = '没有权限执行此操作';
                break;
            case 404:
                message = '请求的资源不存在';
                break;
            case 500:
                message = '服务器内部错误，请联系管理员';
                break;
            case 503:
                message = '服务暂时不可用，请稍后重试';
                break;
            default:
                message = error.message || `请求失败 (${error.status})`;
        }
    } else if (error instanceof NetworkError) {
        message = error.message;
        type = 'warning';
    } else if (error instanceof TimeoutError) {
        message = error.message;
        type = 'warning';
    } else {
        message = error.message || '未知错误';
    }

    if (context) {
        message = `${context}: ${message}`;
    }

    console.error('API Error:', error);

    if (showNotif) {
        showNotification(message, type);
    }

    return defaultValue;
}

/**
 * 执行 API 调用并自动处理错误
 * @param {Function} apiCall - API 调用函数
 * @param {object} options - 选项
 * @returns {Promise<object|null>}
 */
async function safeApiCall(apiCall, options = {}) {
    try {
        return await apiCall();
    } catch (error) {
        return handleApiError(error, options);
    }
}

// 导出 API 客户端
window.ApiClient = {
    config: API_CONFIG,
    Error: ApiError,
    NetworkError,
    TimeoutError,
    get: apiGet,
    post: apiPost,
    request: apiRequest,
    handleError: handleApiError,
    safeCall: safeApiCall,
    showNotification,
    showLoading
};

// 向后兼容的简写
window.apiGet = apiGet;
window.apiPost = apiPost;
window.apiRequest = apiRequest;
window.showNotification = showNotification;
window.showLoading = showLoading;

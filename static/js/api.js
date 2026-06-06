/**
 * 校园二手交易平台 - API 交互模块
 * 封装所有与后端 API 的交互逻辑
 */

const API_BASE = '/api';

// ========== 工具函数 ==========

/**
 * 发送 API 请求的通用方法
 * @param {string} endpoint - API 端点（如 '/auth/login'）
 * @param {object} options - fetch 选项（method, body, headers 等）
 */
async function apiRequest(endpoint, options = {}) {
    const url = `${API_BASE}${endpoint}`;
    const defaultHeaders = {
        'Content-Type': 'application/json'
    };

    const config = {
        ...options,
        headers: {
            ...defaultHeaders,
            ...options.headers
        },
        credentials: 'same-origin'  // 发送 cookies
    };

    try {
        const response = await fetch(url, config);
        const data = await response.json();
        return { success: response.ok, data, status: response.status };
    } catch (error) {
        console.error('API 请求失败:', error);
        return { success: false, error: error.message, status: 0 };
    }
}

/**
 * 显示 Toast 提示信息
 * @param {string} message - 提示文本
 * @param {string} type - 类型：success, error, warning, info
 */
function showToast(message, type = 'info') {
    // 移除已存在的 toast
    const existingToast = document.querySelector('.toast-container');
    if (existingToast) existingToast.remove();

    const toastHtml = `
        <div class="toast-container position-fixed top-0 end-0 p-3" style="z-index: 9999;">
            <div class="toast show align-items-center text-white bg-${type === 'success' ? 'success' : type === 'error' ? 'danger' : type === 'warning' ? 'warning' : 'primary'} border-0" role="alert">
                <div class="d-flex">
                    <div class="toast-body">${message}</div>
                    <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast"></button>
                </div>
            </div>
        </div>
    `;
    document.body.insertAdjacentHTML('beforeend', toastHtml);

    // 3秒后自动移除
    setTimeout(() => {
        const toast = document.querySelector('.toast-container');
        if (toast) toast.remove();
    }, 3000);
}

// ========== 用户认证模块 ==========

const AuthAPI = {
    /**
     * 用户注册
     * @param {string} username - 用户名
     * @param {string} password - 密码
     * @param {string} student_id - 学号
     */
    async register(username, password, student_id) {
        return apiRequest('/auth/register', {
            method: 'POST',
            body: JSON.stringify({ username, password, student_id })
        });
    },

    /**
     * 用户登录
     * @param {string} login_key - 用户名或学号
     * @param {string} password - 密码
     */
    async login(login_key, password) {
        return apiRequest('/auth/login', {
            method: 'POST',
            body: JSON.stringify({ login_key, password })
        });
    },

    /**
     * 用户登出
     */
    async logout() {
        return apiRequest('/auth/logout', { method: 'POST' });
    },

    /**
     * 获取当前登录用户信息
     */
    async getCurrentUser() {
        return apiRequest('/auth/me');
    }
};

// ========== 商品模块 ==========

const GoodsAPI = {
    /**
     * 发布商品
     * @param {object} goodsData - 商品数据 { name, category_id, price, content }
     */
    async publish(goodsData) {
        return apiRequest('/goods/publish', {
            method: 'POST',
            body: JSON.stringify(goodsData)
        });
    },

    /**
     * 获取商品列表（支持搜索和筛选）
     * @param {object} params - 查询参数 { category_id, keyword, status, page, per_page }
     */
    async list(params = {}) {
        const queryString = new URLSearchParams(
            Object.fromEntries(Object.entries(params).filter(([_, v]) => v !== undefined && v !== ''))
        ).toString();
        return apiRequest(`/goods/list?${queryString}`);
    },

    /**
     * 获取商品详情
     * @param {number} goodsId - 商品 ID
     */
    async detail(goodsId) {
        return apiRequest(`/goods/detail/${goodsId}`);
    },

    /**
     * 获取所有分类
     */
    async categories() {
        return apiRequest('/goods/categories');
    }
};

// ========== 管理模块 ==========

const ManageAPI = {
    /**
     * 修改商品
     * @param {number} goodsId - 商品 ID
     * @param {object} updateData - 更新数据 { name, category_id, price, content }
     */
    async update(goodsId, updateData) {
        return apiRequest(`/manage/update/${goodsId}`, {
            method: 'PUT',
            body: JSON.stringify(updateData)
        });
    },

    /**
     * 下架商品
     * @param {number} goodsId - 商品 ID
     */
    async takeOff(goodsId) {
        return apiRequest(`/manage/take_off/${goodsId}`, { method: 'PUT' });
    },

    /**
     * 删除商品
     * @param {number} goodsId - 商品 ID
     */
    async delete(goodsId) {
        return apiRequest(`/manage/delete/${goodsId}`, { method: 'DELETE' });
    },

    /**
     * 获取我的商品列表
     * @param {number} status - 商品状态（可选）
     */
    async myGoods(status) {
        const params = status !== undefined ? `?status=${status}` : '';
        return apiRequest(`/manage/my_goods${params}`);
    }
};

// ========== 导出模块 ==========
window.AuthAPI = AuthAPI;
window.GoodsAPI = GoodsAPI;
window.ManageAPI = ManageAPI;
window.showToast = showToast;
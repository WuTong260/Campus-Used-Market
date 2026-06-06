"""
装饰器工具
包含登录验证等核心装饰器
"""
from functools import wraps
from flask import session, jsonify


def login_required(f):
    """
    登录验证装饰器

    用途：保护需要登录才能访问的 API 接口

    业务逻辑：
    1. 检查 session 中是否存在 'user_id'
    2. 如果存在，说明用户已登录，执行原函数
    3. 如果不存在，返回未登录错误

    防越权说明：
    - 此装饰器确保只有登录用户才能访问敏感操作
    - 结合商品管理模块的 owner 检查，可防止垂直越权
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return jsonify({
                'success': False,
                'message': '请先登录',
                'code': 401
            }), 401
        return f(*args, **kwargs)
    return decorated_function


def get_current_user_id():
    """
    获取当前登录用户的 ID

    返回:
        int: 用户 ID，如果未登录返回 None
    """
    return session.get('user_id')
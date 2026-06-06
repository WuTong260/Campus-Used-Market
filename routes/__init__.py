"""
路由模块
包含所有 API 路由的蓝图注册
"""
# 从各模块导入已创建的蓝图
from .auth import auth_bp
from .goods import goods_bp
from .manage import manage_bp
from .order import order_bp

# 统一导出
__all__ = ['auth_bp', 'goods_bp', 'manage_bp', 'order_bp']
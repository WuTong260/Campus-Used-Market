"""
API 响应工具
提供统一的 JSON 响应格式
"""
from flask import jsonify


def api_success(data=None, message='操作成功', code=200):
    """
    成功响应格式化

    参数:
        data: 返回的数据
        message: 成功消息
        code: HTTP 状态码

    返回:
        Flask Response 对象
    """
    response = {
        'success': True,
        'message': message,
        'data': data
    }
    return jsonify(response), code


def api_error(message='操作失败', code=400, errors=None):
    """
    错误响应格式化

    参数:
        message: 错误消息
        code: HTTP 状态码
        errors: 详细的错误信息（字典格式）

    返回:
        Flask Response 对象
    """
    response = {
        'success': False,
        'message': message,
        'errors': errors
    }
    return jsonify(response), code
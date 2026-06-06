"""
商品管理模块
包含修改商品、下架商品、删除商品接口

重要：所有接口都包含所有权校验，防止越权操作
"""
from flask import Blueprint, request
from models import db, Goods, Category
from utils.decorators import login_required, get_current_user_id
from utils.responses import api_success, api_error

manage_bp = Blueprint('manage', __name__, url_prefix='/api/manage')


def verify_goods_ownership(goods_id, user_id):
    """
    校验商品所有权

    参数:
        goods_id: 商品ID
        user_id: 用户ID

    返回:
        Goods 对象如果存在且属于该用户，None 如果不存在或不属于

    业务逻辑:
    1. 查询商品是否存在
    2. 校验商品是否属于当前登录用户
    3. 返回商品对象或 None

    防越权说明:
    这是核心的防越权检查，确保用户只能操作自己的商品
    """
    goods = Goods.query.get(goods_id)
    if not goods:
        return None, '商品不存在'
    if goods.user_id != user_id:
        return None, '无权操作该商品'
    return goods, None


@manage_bp.route('/update/<int:goods_id>', methods=['PUT'])
@login_required
def update_goods(goods_id):
    """
    修改商品接口

    请求方式: PUT
    URL 参数:
        goods_id: 商品ID (路径参数)

    请求体参数:
        name: 商品名称 (可选)
        category_id: 分类ID (可选)
        price: 价格 (可选)
        content: 商品描述 (可选)

    业务逻辑:
    1. 校验用户是否登录（@login_required）
    2. 校验商品是否存在且属于当前用户（verify_goods_ownership）
    3. 校验要更新的字段值是否合法
    4. 更新商品信息并保存

    防越权说明:
    - @login_required: 确保用户已登录
    - verify_goods_ownership: 确保用户只能修改自己的商品，防止垂直越权
    """
    # 获取当前登录用户 ID（从 session 获取，防止伪造）
    user_id = get_current_user_id()

    # 校验所有权：确保商品属于当前登录用户
    goods, error_msg = verify_goods_ownership(goods_id, user_id)
    if error_msg:
        status_code = 404 if '不存在' in error_msg else 403
        return api_error(error_msg, status_code)

    # 获取请求参数
    data = request.get_json()
    if not data:
        return api_error('请求参数不能为空', 400)

    # 可选字段：名称
    if 'name' in data:
        name = data['name'].strip()
        if not name:
            return api_error('商品名不能为空', 400)
        goods.name = name

    # 可选字段：分类
    if 'category_id' in data:
        category_id = data['category_id']
        category = Category.query.get(category_id)
        if not category:
            return api_error('分类不存在', 404)
        goods.category_id = category_id

    # 可选字段：价格
    if 'price' in data:
        try:
            price = float(data['price'])
            if price < 0:
                return api_error('价格不能为负数', 400)
            goods.price = price
        except (ValueError, TypeError):
            return api_error('价格格式不正确', 400)

    # 可选字段：描述
    if 'content' in data:
        goods.content = data['content'].strip()

    # 可选字段：图片
    if 'image_url' in data:
        goods.image_url = data['image_url']

    try:
        db.session.commit()
        return api_success(
            data=goods.to_dict(),
            message='商品更新成功'
        )
    except Exception as e:
        db.session.rollback()
        return api_error(f'更新失败: {str(e)}', 500)


@manage_bp.route('/take_off/<int:goods_id>', methods=['PUT'])
@login_required
def take_off_goods(goods_id):
    """
    下架商品接口（修改状态为 0）

    请求方式: PUT
    URL 参数:
        goods_id: 商品ID (路径参数)

    业务逻辑:
    1. 校验用户是否登录
    2. 校验商品是否存在且属于当前用户
    3. 修改商品状态为 0（已售/下架）

    防越权说明:
    - @login_required: 确保用户已登录
    - verify_goods_ownership: 确保用户只能下架自己的商品，防止垂直越权
    """
    user_id = get_current_user_id()

    # 校验所有权
    goods, error_msg = verify_goods_ownership(goods_id, user_id)
    if error_msg:
        status_code = 404 if '不存在' in error_msg else 403
        return api_error(error_msg, status_code)

    # 修改状态为已售/下架
    goods.status = Goods.STATUS_SOLD

    try:
        db.session.commit()
        return api_success(
            data=goods.to_dict(),
            message='商品已下架'
        )
    except Exception as e:
        db.session.rollback()
        return api_error(f'操作失败: {str(e)}', 500)


@manage_bp.route('/delete/<int:goods_id>', methods=['DELETE'])
@login_required
def delete_goods(goods_id):
    """
    删除商品接口

    请求方式: DELETE
    URL 参数:
        goods_id: 商品ID (路径参数)

    业务逻辑:
    1. 校验用户是否登录
    2. 校验商品是否存在且属于当前用户
    3. 从数据库中删除商品记录

    防越权说明:
    - @login_required: 确保用户已登录
    - verify_goods_ownership: 确保用户只能删除自己的商品，防止垂直越权
    - 数据库外键配置了 ON DELETE CASCADE，删除用户时会自动删除其商品
    """
    user_id = get_current_user_id()

    # 校验所有权
    goods, error_msg = verify_goods_ownership(goods_id, user_id)
    if error_msg:
        status_code = 404 if '不存在' in error_msg else 403
        return api_error(error_msg, status_code)

    try:
        db.session.delete(goods)
        db.session.commit()
        return api_success(message='商品删除成功')
    except Exception as e:
        db.session.rollback()
        return api_error(f'删除失败: {str(e)}', 500)


@manage_bp.route('/my_goods', methods=['GET'])
@login_required
def my_goods():
    """
    获取当前用户的商品列表

    请求方式: GET
    URL 参数:
        status: 商品状态 (可选，默认显示所有状态)

    业务逻辑:
    1. 校验用户是否登录
    2. 查询当前用户发布的所有商品
    3. 支持按状态筛选

    防越权说明:
    - @login_required: 确保用户已登录
    - 查询条件限定 user_id = 当前用户，只能查看自己的商品
    """
    user_id = get_current_user_id()
    status = request.args.get('status', type=int)

    query = Goods.query.filter(Goods.user_id == user_id)

    if status is not None:
        query = query.filter(Goods.status == status)

    query = query.order_by(Goods.publish_time.desc())

    goods_list = [g.to_dict(include_publisher=False, include_category=True)
                  for g in query.all()]

    return api_success(data={
        'items': goods_list,
        'total': len(goods_list)
    })
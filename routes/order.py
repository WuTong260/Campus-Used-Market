"""
订单模块
包含下单、订单管理等接口
"""
from flask import Blueprint, request
from models import db, Order, Goods
from utils.decorators import login_required, get_current_user_id
from utils.responses import api_success, api_error

order_bp = Blueprint('order', __name__, url_prefix='/api/order')


@order_bp.route('/create', methods=['POST'])
@login_required
def create_order():
    """
    创建订单（下单购买）

    请求方式: POST
    Content-Type: application/json

    请求体参数:
        goods_id: 商品ID (必填)
        contact: 联系方式 (必填)
        message: 买家留言 (可选)

    业务逻辑:
    1. 校验商品是否存在且在售
    2. 买家不能购买自己发布的商品
    3. 创建订单，状态为"待确认"
    4. 商品自动下架（避免重复销售）

    防越权说明:
    - @login_required 确保用户已登录
    - buyer_id 从 session 获取，防止伪造买家
    - 校验商品属于卖家，防止跨用户操作
    """
    data = request.get_json()
    if not data:
        return api_error('请求参数不能为空', 400)

    goods_id = data.get('goods_id')
    contact = data.get('contact', '').strip()
    message = data.get('message', '').strip()

    # 参数校验
    if not goods_id:
        return api_error('商品ID不能为空', 400)
    if not contact:
        return api_error('联系方式不能为空', 400)

    # 获取当前买家
    buyer_id = get_current_user_id()

    # 查询商品
    goods = Goods.query.get(goods_id)
    if not goods:
        return api_error('商品不存在', 404)
    if goods.status != Goods.STATUS_ON_SALE:
        return api_error('商品已下架或已售出', 400)
    if goods.user_id == buyer_id:
        return api_error('不能购买自己发布的商品', 400)

    # 创建订单
    order = Order(
        goods_id=goods_id,
        buyer_id=buyer_id,
        seller_id=goods.user_id,
        contact=contact,
        message=message,
        status=Order.STATUS_PENDING
    )

    try:
        # 商品自动下架
        goods.status = Goods.STATUS_SOLD

        db.session.add(order)
        db.session.commit()

        return api_success(
            data=order.to_dict(),
            message='下单成功，请等待卖家确认',
            code=201
        )
    except Exception as e:
        db.session.rollback()
        return api_error(f'下单失败: {str(e)}', 500)


@order_bp.route('/my_buy', methods=['GET'])
@login_required
def my_buy_orders():
    """
    获取我买到的订单（作为买家）

    请求方式: GET

    业务逻辑:
    - 查询当前用户作为买家的所有订单
    - 按下单时间倒序排列
    """
    user_id = get_current_user_id()

    orders = Order.query.filter_by(buyer_id=user_id)\
        .order_by(Order.created_at.desc()).all()

    return api_success(data={
        'items': [o.to_dict() for o in orders],
        'total': len(orders)
    })


@order_bp.route('/my_sell', methods=['GET'])
@login_required
def my_sell_orders():
    """
    获取我卖出的订单（作为卖家）

    请求方式: GET

    业务逻辑:
    - 查询当前用户作为卖家的所有订单
    - 按下单时间倒序排列
    """
    user_id = get_current_user_id()

    orders = Order.query.filter_by(seller_id=user_id)\
        .order_by(Order.created_at.desc()).all()

    return api_success(data={
        'items': [o.to_dict() for o in orders],
        'total': len(orders)
    })


@order_bp.route('/<int:order_id>/confirm', methods=['PUT'])
@login_required
def confirm_order(order_id):
    """
    确认订单（卖家操作）

    请求方式: PUT
    URL 参数:
        order_id: 订单ID

    业务逻辑:
    1. 校验订单是否存在
    2. 校验当前用户是否是该订单的卖家
    3. 修改订单状态为"交易完成"

    防越权说明:
    - 只有卖家才能确认订单
    """
    user_id = get_current_user_id()

    order = Order.query.get(order_id)
    if not order:
        return api_error('订单不存在', 404)
    if order.seller_id != user_id:
        return api_error('无权操作此订单', 403)
    if order.status != Order.STATUS_PENDING:
        return api_error('订单状态不允许确认', 400)

    order.status = Order.STATUS_CONFIRMED

    try:
        db.session.commit()
        return api_success(data=order.to_dict(), message='订单已确认，交易完成')
    except Exception as e:
        db.session.rollback()
        return api_error(f'操作失败: {str(e)}', 500)


@order_bp.route('/<int:order_id>/cancel', methods=['PUT'])
@login_required
def cancel_order(order_id):
    """
    取消订单

    请求方式: PUT
    URL 参数:
        order_id: 订单ID

    业务逻辑:
    1. 校验订单是否存在
    2. 买家或卖家都可以取消
    3. 只能取消"待确认"状态的订单
    4. 取消后商品恢复为"在售"状态

    防越权说明:
    - 买家和卖家都可以取消自己的订单
    """
    user_id = get_current_user_id()

    order = Order.query.get(order_id)
    if not order:
        return api_error('订单不存在', 404)

    # 买家或卖家都可以取消
    if order.buyer_id != user_id and order.seller_id != user_id:
        return api_error('无权操作此订单', 403)
    if order.status != Order.STATUS_PENDING:
        return api_error('订单状态不允许取消', 400)

    order.status = Order.STATUS_CANCELLED

    # 商品恢复为在售
    if order.goods:
        order.goods.status = Goods.STATUS_ON_SALE

    try:
        db.session.commit()
        return api_success(data=order.to_dict(), message='订单已取消')
    except Exception as e:
        db.session.rollback()
        return api_error(f'操作失败: {str(e)}', 500)
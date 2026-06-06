"""
商品浏览模块
包含发布商品、浏览/搜索/筛选商品、商品详情接口
"""
from flask import Blueprint, request
from models import db, Goods, Category
from utils.decorators import login_required, get_current_user_id
from utils.responses import api_success, api_error

goods_bp = Blueprint('goods', __name__, url_prefix='/api/goods')


@goods_bp.route('/publish', methods=['POST'])
@login_required
def publish_goods():
    """
    发布商品接口

    请求方式: POST
    Content-Type: application/json

    请求体参数:
        name: 商品名称 (必填)
        category_id: 分类ID (必填)
        price: 价格 (必填)
        content: 商品描述 (可选)

    业务逻辑:
    1. 校验必填参数
    2. 验证分类是否存在
    3. 获取当前登录用户 ID（通过 session）
    4. 创建新商品记录，默认状态为 1（在售）

    防越权说明:
    - 使用 @login_required 装饰器确保只有登录用户才能发布
    - user_id 从 session 获取，而非客户端传入，防止伪装他人发布
    """
    data = request.get_json()
    if not data:
        return api_error('请求参数不能为空', 400)

    name = data.get('name', '').strip()
    category_id = data.get('category_id')
    price = data.get('price')
    content = data.get('content', '').strip()
    image_url = data.get('image_url')  # 获取图片URL

    # 参数校验
    if not all([name, category_id, price]):
        return api_error('商品名、分类、价格不能为空', 400)

    try:
        price = float(price)
        if price < 0:
            return api_error('价格不能为负数', 400)
    except (ValueError, TypeError):
        return api_error('价格格式不正确', 400)

    # 验证分类是否存在
    category = Category.query.get(category_id)
    if not category:
        return api_error('分类不存在', 404)

    # 获取当前登录用户 ID（从 session 获取，防止伪造）
    user_id = get_current_user_id()

    # 创建商品记录
    new_goods = Goods(
        user_id=user_id,
        name=name,
        category_id=category_id,
        price=price,
        content=content,
        image_url=image_url,
        status=Goods.STATUS_ON_SALE  # 默认在售状态
    )

    try:
        db.session.add(new_goods)
        db.session.commit()
        return api_success(
            data=new_goods.to_dict(),
            message='商品发布成功',
            code=201
        )
    except Exception as e:
        db.session.rollback()
        return api_error(f'发布失败: {str(e)}', 500)


@goods_bp.route('/list', methods=['GET'])
def list_goods():
    """
    浏览/搜索/筛选商品接口

    请求方式: GET
    URL 参数:
        category_id: 分类ID (可选，按分类筛选)
        keyword: 搜索关键词 (可选，按名称模糊搜索)
        status: 商品状态 (可选，默认筛选在售商品)
        page: 页码 (可选，默认1)
        per_page: 每页数量 (可选，默认10)

    业务逻辑:
    1. 支持按 category_id 精确筛选
    2. 支持按 name 模糊搜索（使用 LIKE %keyword%）
    3. 支持按 status 筛选（默认只显示在售商品）
    4. 按照发布时间倒序排列（最新发布的在前）
    5. 实现分页查询

    索引优化说明:
    - goods.category_id 字段有索引，分类筛选高效
    - goods.status 字段有索引，状态筛选高效
    - 名称模糊搜索无法使用索引（LIKE %xxx%），数据量大时考虑全文索引
    """
    # 获取查询参数
    category_id = request.args.get('category_id', type=int)
    keyword = request.args.get('keyword', '').strip()
    status = request.args.get('status', type=int, default=Goods.STATUS_ON_SALE)
    page = request.args.get('page', type=int, default=1)
    per_page = request.args.get('per_page', type=int, default=10)

    # 限制每页数量，防止一次查询过多数据
    per_page = min(per_page, 100)

    # 构建查询
    query = Goods.query

    # 按分类筛选（命中 idx_category_id 索引）
    if category_id:
        query = query.filter(Goods.category_id == category_id)

    # 按名称模糊搜索（无法命中索引，LIKE %xxx% 全表扫描）
    if keyword:
        query = query.filter(Goods.name.like(f'%{keyword}%'))

    # 按状态筛选（命中 idx_status 索引）
    if status is not None:
        query = query.filter(Goods.status == status)

    # 按发布时间倒序排列（最新发布的在前）
    query = query.order_by(Goods.publish_time.desc())

    # 分页查询
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)

    # 转换为字典列表
    goods_list = [g.to_dict(include_publisher=True, include_category=True)
                  for g in pagination.items]

    return api_success(data={
        'items': goods_list,
        'total': pagination.total,
        'page': pagination.page,
        'per_page': pagination.per_page,
        'pages': pagination.pages
    })


@goods_bp.route('/detail/<int:goods_id>', methods=['GET'])
def goods_detail(goods_id):
    """
    商品详情接口

    请求方式: GET
    URL 参数:
        goods_id: 商品ID (路径参数)

    业务逻辑:
    1. 根据商品 ID 查询商品信息
    2. 联表查询获取发布人的用户名（避免 N+1 查询）
    3. 联表查询获取分类名称

    关联查询说明:
    - 通过 SQLAlchemy 的 relationship 自动联表
    - publisher.username 和 category.name 会通过 JOIN 获取
    """
    goods = Goods.query.get(goods_id)

    if not goods:
        return api_error('商品不存在', 404)

    # to_dict 方法会通过 relationship 自动获取关联的发布人和分类信息
    return api_success(data=goods.to_dict(
        include_publisher=True,
        include_category=True
    ))


@goods_bp.route('/categories', methods=['GET'])
def list_categories():
    """
    获取所有分类接口

    请求方式: GET

    业务逻辑:
    查询所有分类并返回
    """
    categories = Category.query.all()
    return api_success(data=[c.to_dict() for c in categories])
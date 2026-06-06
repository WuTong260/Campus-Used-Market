"""
数据库模型定义
使用 Flask-SQLAlchemy ORM 映射数据库表
"""
from datetime import datetime
from flask_sqlalchemy import SQLAlchemy

# 创建 SQLAlchemy 实例，后续在 app.py 中与 Flask 关联
db = SQLAlchemy()


class User(db.Model):
    """
    用户模型
    对应 user 表
    """
    __tablename__ = 'user'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    username = db.Column(db.String(50), unique=True, nullable=False, comment='用户名')
    password = db.Column(db.String(255), nullable=False, comment='加密后的密码')
    student_id = db.Column(db.String(20), unique=True, nullable=False, comment='学号')
    created_at = db.Column(db.DateTime, default=datetime.now, comment='注册时间')

    # 反向引用：获取该用户发布的所有商品
    goods = db.relationship('Goods', backref='publisher', lazy='dynamic',
                            cascade='all, delete-orphan')

    def to_dict(self):
        """转换为字典格式（不包含敏感信息）"""
        return {
            'id': self.id,
            'username': self.username,
            'student_id': self.student_id,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S') if self.created_at else None
        }


class Category(db.Model):
    """
    分类模型
    对应 category 表
    """
    __tablename__ = 'category'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(50), unique=True, nullable=False, comment='分类名称')

    # 反向引用：获取该分类下的所有商品
    goods = db.relationship('Goods', backref='category', lazy='dynamic')

    def to_dict(self):
        """转换为字典格式"""
        return {
            'id': self.id,
            'name': self.name
        }


class Goods(db.Model):
    """
    商品模型
    对应 goods 表
    """
    __tablename__ = 'goods'

    # 商品状态常量
    STATUS_ON_SALE = 1   # 在售
    STATUS_SOLD = 0     # 已售/下架
    STATUS_MAP = {
        STATUS_ON_SALE: '在售',
        STATUS_SOLD: '已售/下架'
    }

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id', ondelete='CASCADE'),
                        nullable=False, comment='发布人ID')
    name = db.Column(db.String(100), nullable=False, comment='商品名')
    category_id = db.Column(db.Integer, db.ForeignKey('category.id'),
                             nullable=False, comment='分类ID')
    price = db.Column(db.Numeric(10, 2), nullable=False, comment='价格')
    content = db.Column(db.Text, nullable=True, comment='商品描述')
    image_url = db.Column(db.String(500), nullable=True, comment='商品图片路径')
    publish_time = db.Column(db.DateTime, default=datetime.now, comment='发布时间')
    status = db.Column(db.Integer, default=STATUS_ON_SALE, comment='状态：1=在售，0=已售/下架')

    def to_dict(self, include_publisher=True, include_category=True):
        """
        转换为字典格式

        参数:
            include_publisher: 是否包含发布人信息
            include_category: 是否包含分类信息
        """
        result = {
            'id': self.id,
            'name': self.name,
            'price': float(self.price) if self.price else 0,
            'content': self.content,
            'image_url': self.image_url,
            'publish_time': self.publish_time.strftime('%Y-%m-%d %H:%M:%S') if self.publish_time else None,
            'status': self.status,
            'status_text': self.STATUS_MAP.get(self.status, '未知')
        }
        if include_publisher and self.publisher:
            result['publisher'] = {
                'id': self.publisher.id,
                'username': self.publisher.username
            }
        if include_category and self.category:
            result['category'] = {
                'id': self.category.id,
                'name': self.category.name
            }
        return result


class Order(db.Model):
    """
    订单模型
    对应 order 表

    业务逻辑：
    - 买家下单后创建订单，状态为"待确认"
    - 卖家确认后，状态变为"交易完成"
    - 任意一方可取消订单，状态变为"已取消"
    - 订单创建时，商品自动下架（status=0）
    """
    __tablename__ = 'order'

    # 订单状态常量
    STATUS_PENDING = 0    # 待确认
    STATUS_CONFIRMED = 1  # 已确认/交易完成
    STATUS_CANCELLED = 2  # 已取消
    STATUS_MAP = {
        STATUS_PENDING: '待确认',
        STATUS_CONFIRMED: '交易完成',
        STATUS_CANCELLED: '已取消'
    }

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    goods_id = db.Column(db.Integer, db.ForeignKey('goods.id', ondelete='SET NULL'),
                         nullable=True, comment='商品ID')
    buyer_id = db.Column(db.Integer, db.ForeignKey('user.id', ondelete='CASCADE'),
                         nullable=False, comment='买家ID')
    seller_id = db.Column(db.Integer, db.ForeignKey('user.id', ondelete='CASCADE'),
                          nullable=False, comment='卖家ID')
    contact = db.Column(db.String(100), nullable=False, comment='联系方式')
    message = db.Column(db.String(500), nullable=True, comment='买家留言')
    status = db.Column(db.Integer, default=STATUS_PENDING, comment='状态：0=待确认，1=交易完成，2=已取消')
    created_at = db.Column(db.DateTime, default=datetime.now, comment='下单时间')

    # 关联关系
    buyer = db.relationship('User', foreign_keys=[buyer_id], backref='buy_orders')
    seller = db.relationship('User', foreign_keys=[seller_id], backref='sell_orders')
    goods = db.relationship('Goods', foreign_keys=[goods_id], backref='orders')

    def to_dict(self, include_goods=True, include_buyer=True, include_seller=True):
        """
        转换为字典格式
        """
        result = {
            'id': self.id,
            'contact': self.contact,
            'message': self.message,
            'status': self.status,
            'status_text': self.STATUS_MAP.get(self.status, '未知'),
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S') if self.created_at else None
        }
        if include_goods and self.goods:
            result['goods'] = {
                'id': self.goods.id,
                'name': self.goods.name,
                'price': float(self.goods.price) if self.goods.price else 0
            }
        if include_buyer and self.buyer:
            result['buyer'] = {
                'id': self.buyer.id,
                'username': self.buyer.username
            }
        if include_seller and self.seller:
            result['seller'] = {
                'id': self.seller.id,
                'username': self.seller.username
            }
        return result
"""
Flask 应用入口

校园二手物品交易小平台 - 后端 API 服务
"""
import os
from flask import Flask, render_template, request, jsonify, send_from_directory
from werkzeug.utils import secure_filename
from flask_session import Session
from config import Config
from models import db

# 配置上传文件夹
UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), 'static', 'uploads')
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}

# 确保上传目录存在
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


def create_app():
    """
    应用工厂函数

    创建并配置 Flask 应用实例

    返回:
        Flask 应用实例
    """
    app = Flask(__name__)

    # 加载配置
    app.config.from_object(Config)

    # 初始化数据库
    db.init_app(app)

    # 初始化 Session（使用服务器端存储）
    Session(app)

    # 注册蓝图
    from routes import auth_bp, goods_bp, manage_bp, order_bp
    app.register_blueprint(auth_bp)
    app.register_blueprint(goods_bp)
    app.register_blueprint(manage_bp)
    app.register_blueprint(order_bp)

    # 健康检查端点
    @app.route('/health')
    def health_check():
        return {'status': 'ok', 'message': '服务运行正常'}

    # ==============================================
    # 页面渲染路由（Render Routes）
    # 返回 HTML 页面，而非 JSON 数据
    # ==============================================

    @app.route('/')
    def index_page():
        """
        首页 - 商品列表页

        功能：
        - 展示所有在售商品
        - 支持分类筛选
        - 支持关键词搜索
        - 分页显示
        """
        return render_template('index.html')

    @app.route('/login')
    def login_page():
        """
        用户登录页

        功能：
        - 用户登录表单
        - 登录成功后跳转到首页
        """
        return render_template('login.html')

    @app.route('/register')
    def register_page():
        """
        用户注册页

        功能：
        - 用户注册表单
        - 注册成功后跳转到登录页
        """
        return render_template('register.html')

    @app.route('/goods/<int:goods_id>')
    def detail_page(goods_id):
        """
        商品详情页

        参数：
        - goods_id: 商品 ID

        功能：
        - 展示商品完整信息
        - 展示发布人信息
        """
        return render_template('detail.html', goods_id=goods_id)

    @app.route('/dashboard')
    def dashboard_page():
        """
        我的商品管理页

        功能：
        - 展示当前用户发布的所有商品
        - 提供修改、下架、删除操作
        - 需要登录才能访问
        """
        return render_template('dashboard.html')

    @app.route('/publish')
    def publish_goods_page():
        """
        发布商品页

        功能：
        - 发布新商品表单
        - 需要登录才能访问
        """
        return render_template('publish.html')

    @app.route('/orders')
    def orders_page():
        """
        订单管理页

        功能：
        - 展示我买到的订单
        - 展示我卖出的订单
        - 卖家确认/取消订单
        - 需要登录才能访问
        """
        return render_template('orders.html')

    # ==============================================
    # 文件上传路由
    # ==============================================

    def allowed_file(filename):
        """检查文件扩展名是否允许"""
        return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

    @app.route('/api/upload', methods=['POST'])
    def upload_image():
        """
        图片上传接口

        请求方式: POST
        Content-Type: multipart/form-data

        表单字段:
            file: 图片文件

        返回:
            成功: { success: true, data: { url: '/static/uploads/文件名' } }
            失败: { success: false, message: '错误信息' }
        """
        if 'file' not in request.files:
            return jsonify({'success': False, 'message': '没有文件'}), 400

        file = request.files['file']

        if file.filename == '':
            return jsonify({'success': False, 'message': '没有选择文件'}), 400

        if file and allowed_file(file.filename):
            # 安全地获取文件名
            filename = secure_filename(file.filename)
            # 添加时间戳避免文件名冲突
            import time
            timestamp = int(time.time())
            filename = f"{timestamp}_{filename}"
            # 保存文件
            file_path = os.path.join(UPLOAD_FOLDER, filename)
            file.save(file_path)
            # 返回访问URL
            file_url = f'/static/uploads/{filename}'
            return jsonify({'success': True, 'data': {'url': file_url}})
        else:
            return jsonify({'success': False, 'message': '不支持的文件类型'}), 400

    @app.route('/uploads/')
    def uploaded_file(filename):
        """访问上传的文件"""
        return send_from_directory(UPLOAD_FOLDER, filename)

    # 创建数据库表（开发环境使用，生产环境建议手动执行 schema.sql）
    with app.app_context():
        db.create_all()

        # 初始化默认分类（如果分类表为空）
        from models import Category
        if Category.query.count() == 0:
            default_categories = ['书籍', '数码', '生活用品', '运动装备']
            for name in default_categories:
                db.session.add(Category(name=name))
            db.session.commit()
            print('✅ 默认分类已初始化')

    return app


# 创建应用实例
app = create_app()


if __name__ == '__main__':
    """
    开发环境启动命令

    运行方式: python app.py

    访问地址: http://127.0.0.1:5000
    """
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=True  # 开发环境开启调试模式，生产环境务必关闭
    )
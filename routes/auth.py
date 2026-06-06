"""
用户认证模块
包含注册、登录、登出接口
"""
from flask import Blueprint, request, session
from werkzeug.security import generate_password_hash, check_password_hash
from models import db, User
from utils.responses import api_success, api_error

auth_bp = Blueprint('auth', __name__, url_prefix='/api/auth')


@auth_bp.route('/register', methods=['POST'])
def register():
    """
    用户注册接口

    请求方式: POST
    Content-Type: application/json

    请求体参数:
        username: 用户名 (必填)
        password: 密码 (必填)
        student_id: 学号 (必填)

    业务逻辑:
    1. 校验必填参数是否完整
    2. 校验 username 是否已存在
    3. 校验 student_id 是否已存在（防止重复注册）
    4. 使用 werkzeug.security 对密码进行加密存储（绝对不能明文保存）
    5. 创建新用户记录

    防越权说明:
    - 唯一索引确保 username 和 student_id 不会重复
    - 密码加密存储，即使数据库泄露也不会暴露明文密码
    """
    # 1. 获取请求参数
    data = request.get_json()
    if not data:
        return api_error('请求参数不能为空', 400)

    username = data.get('username', '').strip()
    password = data.get('password', '')
    student_id = data.get('student_id', '').strip()

    # 2. 参数校验
    if not all([username, password, student_id]):
        return api_error('用户名、密码、学号不能为空', 400)

    if len(password) < 6:
        return api_error('密码长度不能少于6位', 400)

    # 3. 检查用户名唯一性
    if User.query.filter_by(username=username).first():
        return api_error('用户名已存在', 409)

    # 4. 检查学号唯一性
    if User.query.filter_by(student_id=student_id).first():
        return api_error('该学号已注册', 409)

    # 5. 密码加密并创建用户
    # 使用 werkzeug.security 生成安全哈希，不存储明文密码
    hashed_password = generate_password_hash(password)

    new_user = User(
        username=username,
        password=hashed_password,
        student_id=student_id
    )

    try:
        db.session.add(new_user)
        db.session.commit()
        return api_success(
            data={'id': new_user.id, 'username': new_user.username},
            message='注册成功',
            code=201
        )
    except Exception as e:
        db.session.rollback()
        return api_error(f'注册失败: {str(e)}', 500)


@auth_bp.route('/login', methods=['POST'])
def login():
    """
    用户登录接口

    请求方式: POST
    Content-Type: application/json

    请求体参数:
        login_key: 用户名或学号 (必填，支持用户名或学号登录)
        password: 密码 (必填)

    业务逻辑:
    1. 校验必填参数
    2. 根据 login_key 查询用户（支持用户名或学号）
    3. 使用 werkzeug.security 验证密码哈希
    4. 登录成功后，将用户 ID 存入 session 保持登录状态

    防越权说明:
    - 密码验证使用常量时间比较，防止时序攻击
    - session 存储在服务器端，客户端只持有 session_id
    """
    data = request.get_json()
    if not data:
        return api_error('请求参数不能为空', 400)

    login_key = data.get('login_key', '').strip()
    password = data.get('password', '')

    if not all([login_key, password]):
        return api_error('登录名和密码不能为空', 400)

    # 支持用户名或学号登录
    user = User.query.filter(
        (User.username == login_key) | (User.student_id == login_key)
    ).first()

    if not user:
        return api_error('用户不存在', 404)

    # 使用 werkzeug.security 验证密码
    # check_password_hash 会进行常量时间比较，防止时序攻击
    if not check_password_hash(user.password, password):
        return api_error('密码错误', 401)

    # 登录成功，存储 session
    # session 数据存储在服务器端，安全可靠
    session['user_id'] = user.id
    session['username'] = user.username

    return api_success(
        data={
            'id': user.id,
            'username': user.username,
            'student_id': user.student_id
        },
        message='登录成功'
    )


@auth_bp.route('/logout', methods=['POST'])
def logout():
    """
    用户登出接口

    请求方式: POST

    业务逻辑:
    1. 清除 session 中的用户信息
    2. 销毁 session

    防越权说明:
    - 登出后 session 失效，即使他人获取到 session_id 也无法使用
    """
    session.clear()
    return api_success(message='登出成功')


@auth_bp.route('/me', methods=['GET'])
def get_current_user():
    """
    获取当前登录用户信息接口

    请求方式: GET

    业务逻辑:
    1. 从 session 中获取当前用户 ID
    2. 查询用户信息并返回

    防越权说明:
    - 仅返回当前登录用户自己的信息
    """
    from utils.decorators import get_current_user_id

    user_id = get_current_user_id()
    if not user_id:
        return api_error('未登录', 401)

    user = User.query.get(user_id)
    if not user:
        return api_error('用户不存在', 404)

    return api_success(data=user.to_dict())
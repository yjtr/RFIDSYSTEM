from flask import Flask, render_template, request, jsonify, session, redirect, url_for
from flask_cors import CORS
from database import Database
from config import Config
import hashlib
from functools import wraps

app = Flask(__name__)
app.config['SECRET_KEY'] = Config.SECRET_KEY
CORS(app)

db = Database()

def login_required(f):
    """登录验证装饰器"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return jsonify({'success': False, 'message': '请先登录'}), 401
        return f(*args, **kwargs)
    return decorated_function

@app.route('/')
def index():
    """首页，重定向到登录页"""
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/login')
def login():
    """登录页面"""
    return render_template('login.html')

@app.route('/api/login', methods=['POST'])
def api_login():
    """用户登录API"""
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')
    
    if not username or not password:
        return jsonify({'success': False, 'message': '用户名和密码不能为空'}), 400
    
    # 密码加密（使用MD5，实际项目中应使用更安全的方式）
    password_hash = hashlib.md5(password.encode()).hexdigest()
    
    # 查询用户
    query = "SELECT * FROM users WHERE username = %s AND password = %s"
    result = db.execute_query(query, (username, password_hash))
    
    if result and len(result) > 0:
        user = result[0]
        session['user_id'] = user['id']
        session['username'] = user['username']
        return jsonify({
            'success': True,
            'message': '登录成功',
            'user': {
                'id': user['id'],
                'username': user['username']
            }
        })
    else:
        return jsonify({'success': False, 'message': '用户名或密码错误'}), 401

@app.route('/api/logout', methods=['POST'])
def api_logout():
    """用户登出API"""
    session.clear()
    return jsonify({'success': True, 'message': '已退出登录'})

@app.route('/dashboard')
def dashboard():
    """数据展示页面"""
    if 'user_id' not in session:
        return redirect(url_for('login'))
    return render_template('dashboard.html')

@app.route('/api/warehouse/items', methods=['GET'])
@login_required
def get_warehouse_items():
    """获取仓库物品列表"""
    try:
        query = """
            SELECT 
                id, item_name, item_code, category, 
                quantity, unit, location, 
                rfid_tag, status, 
                DATE_FORMAT(created_at, '%Y-%m-%d %H:%i:%s') as created_at,
                DATE_FORMAT(updated_at, '%Y-%m-%d %H:%i:%s') as updated_at
            FROM warehouse_items 
            ORDER BY updated_at DESC
        """
        items = db.execute_query(query)
        
        if items is None:
            return jsonify({'success': False, 'message': '数据库查询失败'}), 500
        
        return jsonify({
            'success': True,
            'data': items,
            'total': len(items)
        })
    except Exception as e:
        return jsonify({'success': False, 'message': f'获取数据失败: {str(e)}'}), 500

@app.route('/api/warehouse/stats', methods=['GET'])
@login_required
def get_warehouse_stats():
    """获取仓库统计信息"""
    try:
        # 总物品数
        total_query = "SELECT COUNT(*) as total FROM warehouse_items"
        total_result = db.execute_query(total_query)
        total = total_result[0]['total'] if total_result else 0
        
        # 总库存量
        quantity_query = "SELECT SUM(quantity) as total_quantity FROM warehouse_items"
        quantity_result = db.execute_query(quantity_query)
        total_quantity = quantity_result[0]['total_quantity'] if quantity_result and quantity_result[0]['total_quantity'] else 0
        
        # 按类别统计
        category_query = """
            SELECT category, COUNT(*) as count, SUM(quantity) as total_qty
            FROM warehouse_items 
            GROUP BY category
        """
        category_result = db.execute_query(category_query)
        
        return jsonify({
            'success': True,
            'data': {
                'total_items': total,
                'total_quantity': total_quantity,
                'categories': category_result if category_result else []
            }
        })
    except Exception as e:
        return jsonify({'success': False, 'message': f'获取统计信息失败: {str(e)}'}), 500

if __name__ == '__main__':
    # 初始化数据库连接
    if db.connect():
        print("数据库连接成功")
    else:
        print("数据库连接失败，请检查配置")
    
    app.run(debug=Config.DEBUG, host='0.0.0.0', port=5000)

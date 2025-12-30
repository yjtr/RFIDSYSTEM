"""
数据库初始化脚本
用于创建数据库表结构和初始数据
"""
import mysql.connector
from mysql.connector import Error
from config import Config

def create_database():
    """创建数据库（如果不存在）"""
    try:
        connection = mysql.connector.connect(
            host=Config.MYSQL_HOST,
            port=Config.MYSQL_PORT,
            user=Config.MYSQL_USER,
            password=Config.MYSQL_PASSWORD
        )
        cursor = connection.cursor()
        
        # 创建数据库
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS {Config.MYSQL_DATABASE} CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
        print(f"数据库 {Config.MYSQL_DATABASE} 创建成功或已存在")
        
        cursor.close()
        connection.close()
    except Error as e:
        print(f"创建数据库错误: {e}")

def create_tables():
    """创建数据表"""
    try:
        connection = mysql.connector.connect(
            host=Config.MYSQL_HOST,
            port=Config.MYSQL_PORT,
            user=Config.MYSQL_USER,
            password=Config.MYSQL_PASSWORD,
            database=Config.MYSQL_DATABASE
        )
        cursor = connection.cursor()
        
        # 创建用户表
        users_table = """
        CREATE TABLE IF NOT EXISTS users (
            id INT AUTO_INCREMENT PRIMARY KEY,
            username VARCHAR(50) UNIQUE NOT NULL,
            password VARCHAR(255) NOT NULL,
            real_name VARCHAR(100),
            email VARCHAR(100),
            role VARCHAR(20) DEFAULT 'user',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
        """
        cursor.execute(users_table)
        print("用户表创建成功")
        
        # 创建仓库物品表
        warehouse_items_table = """
        CREATE TABLE IF NOT EXISTS warehouse_items (
            id INT AUTO_INCREMENT PRIMARY KEY,
            item_name VARCHAR(200) NOT NULL COMMENT '物品名称',
            item_code VARCHAR(50) UNIQUE NOT NULL COMMENT '物品编码',
            category VARCHAR(50) COMMENT '类别',
            quantity DECIMAL(10, 2) DEFAULT 0 COMMENT '数量',
            unit VARCHAR(20) DEFAULT '件' COMMENT '单位',
            location VARCHAR(100) COMMENT '存放位置',
            rfid_tag VARCHAR(100) UNIQUE COMMENT 'RFID标签',
            status VARCHAR(20) DEFAULT '正常' COMMENT '状态',
            description TEXT COMMENT '描述',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
        """
        cursor.execute(warehouse_items_table)
        print("仓库物品表创建成功")
        
        connection.commit()
        cursor.close()
        connection.close()
        print("所有表创建成功")
    except Error as e:
        print(f"创建表错误: {e}")

def insert_sample_data():
    """插入示例数据"""
    import hashlib
    
    try:
        connection = mysql.connector.connect(
            host=Config.MYSQL_HOST,
            port=Config.MYSQL_PORT,
            user=Config.MYSQL_USER,
            password=Config.MYSQL_PASSWORD,
            database=Config.MYSQL_DATABASE
        )
        cursor = connection.cursor()
        
        # 检查是否已有用户数据
        cursor.execute("SELECT COUNT(*) FROM users")
        user_count = cursor.fetchone()[0]
        
        if user_count == 0:
            # 插入默认管理员用户（用户名: admin, 密码: admin123）
            admin_password = hashlib.md5('admin123'.encode()).hexdigest()
            cursor.execute("""
                INSERT INTO users (username, password, real_name, role) 
                VALUES (%s, %s, %s, %s)
            """, ('admin', admin_password, '系统管理员', 'admin'))
            print("默认管理员用户创建成功 (用户名: admin, 密码: admin123)")
        
        # 检查是否已有物品数据
        cursor.execute("SELECT COUNT(*) FROM warehouse_items")
        item_count = cursor.fetchone()[0]
        
        if item_count == 0:
            # 插入示例物品数据
            sample_items = [
                ('笔记本电脑', 'ITEM001', '电子产品', 50, '台', 'A区-01-01', 'RFID001', '正常', '联想ThinkPad系列'),
                ('办公桌椅', 'ITEM002', '办公家具', 30, '套', 'B区-02-01', 'RFID002', '正常', '实木办公桌椅'),
                ('打印机', 'ITEM003', '办公设备', 15, '台', 'A区-01-02', 'RFID003', '正常', 'HP激光打印机'),
                ('纸张', 'ITEM004', '办公用品', 200, '包', 'C区-03-01', 'RFID004', '正常', 'A4打印纸'),
                ('投影仪', 'ITEM005', '电子产品', 8, '台', 'A区-01-03', 'RFID005', '正常', '明基投影仪'),
            ]
            
            cursor.executemany("""
                INSERT INTO warehouse_items 
                (item_name, item_code, category, quantity, unit, location, rfid_tag, status, description)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
            """, sample_items)
            print(f"插入了 {len(sample_items)} 条示例物品数据")
        
        connection.commit()
        cursor.close()
        connection.close()
        print("示例数据插入完成")
    except Error as e:
        print(f"插入示例数据错误: {e}")

if __name__ == '__main__':
    print("开始初始化数据库...")
    create_database()
    create_tables()
    insert_sample_data()
    print("数据库初始化完成！")

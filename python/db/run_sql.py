# import os
# import re
# from sqlalchemy import create_engine, text
#
# DATABASE_URL = os.getenv("ECOM_DATABASE_URL", "mysql+pymysql://root:123456@127.0.0.1:3306/ecommerce?charset=utf8mb4")
#
#
# def run_sql_file(filename):
#     if not os.path.exists(filename):
#         print(f"❌ 错误：找不到 SQL 文件 '{filename}'")
#         return
#
#     try:
#         engine = create_engine(DATABASE_URL, echo=False)
#
#         with open(filename, 'r', encoding='utf-8') as f:
#             sql_content = f.read()
#
#         # 1. 使用正则抹除所有 /* ... */ 多行注释 和 -- 单行注释
#         sql_content = re.sub(r'/\*.*?\*/', '', sql_content, flags=re.DOTALL)
#         sql_content = re.sub(r'--.*?\n', '\n', sql_content)
#
#         # 2. 按分号分割并剔除空白段落
#         statements = [stmt.strip() for stmt in sql_content.split(';') if stmt.strip()]
#
#         print(f"📖 成功解析出 {len(statements)} 组有效的 SQL 执行块。")
#         print("🚀 开始执行（强力覆盖模式）...")
#
#         with engine.connect() as connection:
#             with connection.begin():
#
#                 total_affected_rows = 0
#                 for stmt in statements:
#                     result = connection.execute(text(stmt))
#                     if result.rowcount and result.rowcount > 0:
#                         total_affected_rows += result.rowcount
#
#                 print(f"▓ 进度: 语句执行完毕。实际写入/变更了 {total_affected_rows} 行数据。")
#
#         print("\n🎉 事务已成功 Commit！数据已完美刷入数据库。")
#
#     except Exception as e:
#         print(f"\n❌ 执行失败！已自动 Rollback。错误详情:\n{e}")
#
#
# if __name__ == "__main__":
#     run_sql_file("seed.sql")


import os
import hashlib
from sqlalchemy import create_engine, text

# 你的数据库连接配置
DATABASE_URL = os.getenv("ECOM_DATABASE_URL", "mysql+pymysql://root:ecommerce123@127.0.0.1:3306/ecommerce?charset=utf8mb4")


def generate_custom_hash(username, password="123456"):
    """完美逆向还原你系统的密码加密逻辑"""
    # 1. 生成专属盐值：seed-用户名
    salt_str = f"seed-{username}"
    salt_bytes = salt_str.encode('utf-8')
    salt_hex = salt_bytes.hex()

    # 2. 计算 PBKDF2 哈希 (260000次迭代, SHA256)
    hash_bytes = hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), salt_bytes, 260000)
    hash_hex = hash_bytes.hex()

    # 3. 拼接成系统要求的底层格式
    return f"pbkdf2_sha256$260000${salt_hex}${hash_hex}"


def main():
    try:
        print("正在连接数据库...")
        engine = create_engine(DATABASE_URL)

        with engine.begin() as conn:
            # 1. 查出所有需要修补的新用户
            result = conn.execute(
                text("SELECT user_id, username FROM user_accounts WHERE user_id BETWEEN 'user_004' AND 'user_023'"))
            users = result.fetchall()

            if not users:
                print("⚠️ 没有找到目标用户，请检查数据库是否存在 user_004 到 user_023。")
                return

            print("🚀 开始为新用户重新计算并生成合法密码哈希...")

            # 2. 逐一根据 username 计算真实哈希并更新
            for user_id, username in users:
                new_hash = generate_custom_hash(username, "123456")

                conn.execute(
                    text("UPDATE user_accounts SET password_hash = :hash WHERE user_id = :uid"),
                    {"hash": new_hash, "uid": user_id}
                )
                print(f"✅ 成功重置: 账号 [{username}] 的密码已生效为 123456")

        print("\n🎉 大功告成！底层密码体系已修复。")
        print("💡 提示：现在去登录页面，使用用户名 (如 david99) 和密码 123456 即可完美登录！")

    except Exception as e:
        print(f"\n❌ 执行失败！错误详情:\n{e}")


if __name__ == "__main__":
    main()




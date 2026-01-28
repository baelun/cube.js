import jwt
import datetime

# 必須與 Cube 的 CUBEJS_API_SECRET 一致
SECRET = "supersecret"

def generate_cube_token(user_id, tenant_id):
    payload = {
        "user_id": user_id,
        "tenant_id": tenant_id,
        "iat": datetime.datetime.now(),
        "exp": datetime.datetime.now() + datetime.timedelta(hours=24)
    }
    # 使用 HS256 加密
    token = jwt.encode(payload, SECRET, algorithm="HS256")
    return token

# 測試產生一個 Token
print(generate_cube_token("01", "company_A"))
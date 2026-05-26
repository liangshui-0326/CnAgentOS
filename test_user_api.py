import json
import urllib.request
import urllib.parse

BASE_URL = "http://localhost:10086"
COOKIE = "admin_username=admin"

def api_get(url, params=None):
    if params:
        url += "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(BASE_URL + url, headers={"Cookie": COOKIE})
    resp = urllib.request.urlopen(req)
    return json.loads(resp.read().decode("utf-8"))

def api_post(url, data):
    req = urllib.request.Request(
        BASE_URL + url,
        data=urllib.parse.urlencode(data).encode(),
        headers={"Cookie": COOKIE},
        method="POST"
    )
    resp = urllib.request.urlopen(req)
    return json.loads(resp.read().decode("utf-8"))

def api_delete(url, data):
    req = urllib.request.Request(
        BASE_URL + url,
        data=json.dumps(data).encode(),
        headers={"Cookie": COOKIE, "Content-Type": "application/json"},
        method="DELETE"
    )
    resp = urllib.request.urlopen(req)
    return json.loads(resp.read().decode("utf-8"))

print("=" * 50)
print("用户管理功能验证测试")
print("=" * 50)

# 1. 测试获取用户列表
print("\n[1] 测试获取用户列表...")
result = api_get("/admin/api/user", {"page": 1, "limit": 20})
print(f"状态码: {result['code']}, 用户总数: {result['count']}")
if result['data']:
    print(f"当前页用户数: {len(result['data'])}")
    for u in result['data'][:3]:
        print(f"  - ID: {u['id']}, 用户名: {u['username']}, 创建时间: {u['create_at']}")

# 2. 测试新增用户
print("\n[2] 测试新增用户...")
result = api_post("/admin/api/user", {
    "action": "add",
    "username": "testuser001",
    "password": "test123456"
})
print(f"新增结果: {result['msg']}")

# 3. 测试重复新增
print("\n[3] 测试重复新增（应失败）...")
result = api_post("/admin/api/user", {
    "action": "add",
    "username": "testuser001",
    "password": "test123456"
})
print(f"重复新增结果: {result['msg']}")

# 4. 测试编辑用户（修改密码）
print("\n[4] 测试编辑用户（修改密码）...")
# 先获取刚创建的用户ID
users = api_get("/admin/api/user", {"page": 1, "limit": 20, "keyword": "testuser001"})
if users['data']:
    user_id = users['data'][0]['id']
    result = api_post("/admin/api/user", {
        "action": "edit",
        "id": str(user_id),
        "password": "newpassword123"
    })
    print(f"修改密码结果: {result['msg']}")
else:
    print("未找到测试用户")

# 5. 测试删除用户
print("\n[5] 测试删除用户...")
users = api_get("/admin/api/user", {"page": 1, "limit": 20, "keyword": "testuser001"})
if users['data']:
    user_id = users['data'][0]['id']
    result = api_delete("/admin/api/user", {"ids": [user_id]})
    print(f"删除结果: {result['msg']}")
else:
    print("未找到测试用户")

# 6. 测试删除管理员（应失败）
print("\n[6] 测试删除管理员账号（应失败）...")
result = api_delete("/admin/api/user", {"ids": [1]})
print(f"删除管理员结果: {result['msg']}")

# 7. 测试搜索功能
print("\n[7] 测试搜索功能...")
result = api_get("/admin/api/user", {"page": 1, "limit": 20, "keyword": "admin"})
print(f"搜索 'admin' 结果: 找到 {result['count']} 个用户")

print("\n" + "=" * 50)
print("测试完成！")
print("=" * 50)

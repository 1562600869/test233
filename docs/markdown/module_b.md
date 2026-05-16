# module_b

测试模块B - 用于测试重名类功能

## 模块常量

- `DEBUG` = `True`

## 类

### User

用户类B

这个类在module_b中定义，与module_a中的User重名

#### 方法

#### __init__(self, user_id: int, email: str)

初始化用户

**参数:**

- `user_id`: 用户ID，数字类型
- `email`: 用户邮箱地址， 需要符合邮箱格式

## 函数

#### __init__(self, user_id: int, email: str)

初始化用户

**参数:**

- `user_id`: 用户ID，数字类型
- `email`: 用户邮箱地址， 需要符合邮箱格式

#### send_email(user: [User](../search.html?q=User), message: str) -> bool

发送邮件给用户

**参数:**

- `user`: 要发送邮件的用户对象， 类型是本模块中的User类
- `message`: 邮件内容

**返回:**

- : 发送是否成功

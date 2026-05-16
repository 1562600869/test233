# module_a

测试模块A - 用于测试重名类功能

## 模块常量

- `VERSION` = `"1.0.0"`

## 类

### User

用户类A

这个类在module_a中定义

#### 方法

#### __init__(self, name: str, age: int)

初始化用户

**参数:**

- `name`: 用户名，这是一个很长的描述， 需要多行才能显示完整
- `age`: 用户年龄

## 函数

#### __init__(self, name: str, age: int)

初始化用户

**参数:**

- `name`: 用户名，这是一个很长的描述， 需要多行才能显示完整
- `age`: 用户年龄

#### process_user(user: [User](../search.html?q=User)) -> bool

处理用户

**参数:**

- `user`: 要处理的用户对象， 类型是本模块中的User类

**返回:**

- : 处理是否成功

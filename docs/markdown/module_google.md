# module_google

Google风格docstring测试模块

这个模块演示了Google风格的文档字符串格式。

## 模块常量

- `VERSION` = `"1.0.0"`
- `MAX_RETRIES` = `3`

## 类

### User

用户类，用于表示系统中的用户信息。

这个类包含了用户的基本信息和相关操作方法。

#### 方法

#### __init__(self, name: str, age: int)

初始化用户对象。

**参数:**

- `name`: 用户名
- `age`: 用户年龄

#### get_info(self) -> str

获取用户信息字符串。

**返回:**

- : 格式化的用户信息字符串

**异常:**

- `ValueError`: 当用户名为空时抛出
- `Unknown`: 

**示例:**

```python
>>> user = User("张三", 25)
    >>> user.get_info()
    '张三, 25岁'
```

## 函数

#### __init__(self, name: str, age: int)

初始化用户对象。

**参数:**

- `name`: 用户名
- `age`: 用户年龄

#### get_info(self) -> str

获取用户信息字符串。

**返回:**

- : 格式化的用户信息字符串

**异常:**

- `ValueError`: 当用户名为空时抛出
- `Unknown`: 

**示例:**

```python
>>> user = User("张三", 25)
    >>> user.get_info()
    '张三, 25岁'
```

#### calculate_sum(a: int, b: int) -> int

计算两个整数的和。

**参数:**

- `a`: 第一个整数
- `b`: 第二个整数

**返回:**

- : 两个整数相加的结果

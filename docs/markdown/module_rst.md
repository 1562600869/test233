# module_rst

reStructuredText风格docstring测试模块

这个模块演示了reStructuredText风格的文档字符串格式。

## 模块常量

- `API_KEY` = `"test-12345"`
- `TIMEOUT` = `30`

## 类

### Database

数据库连接类。

这个类用于管理数据库连接和执行查询操作。

#### 方法

#### __init__(self, host: str, port: int)

初始化数据库连接。

**参数:**

- `host` (str): 数据库主机地址
- `port` (int): 数据库端口号

#### query(self, sql: str) -> list

执行SQL查询。

**参数:**

- `sql` (str): 要执行的SQL语句

**返回:**

-  (list): 查询结果列表

**异常:**

- `ValueError`: 当SQL语句为空时抛出

## 函数

#### __init__(self, host: str, port: int)

初始化数据库连接。

**参数:**

- `host` (str): 数据库主机地址
- `port` (int): 数据库端口号

#### query(self, sql: str) -> list

执行SQL查询。

**参数:**

- `sql` (str): 要执行的SQL语句

**返回:**

-  (list): 查询结果列表

**异常:**

- `ValueError`: 当SQL语句为空时抛出

#### divide(a: float, b: float) -> float

除法函数，计算两个数的商。

**参数:**

- `a` (float): 被除数
- `b` (float): 除数

**返回:**

-  (float): 两个数相除的结果

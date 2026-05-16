# module_numpy

NumPy风格docstring测试模块

这个模块演示了NumPy风格的文档字符串格式。

## 模块常量

- `AUTHOR` = `"测试作者"`
- `DEBUG` = `True`

## 类

### Calculator

计算器类，提供基本数学运算功能。

这个类实现了常见的数学运算，包括加减乘除等。

#### 方法

#### __init__(self, initial_value: float)

**参数:**

- `initial_value` (float, optional):  计算器的初始值，默认为0.0

#### add(self, number: float) -> float

加法运算。

**参数:**

- `number` (float):  要加上的数字

**示例:**

```python
--------
>>> calc = Calculator(10)
>>> calc.add(5)
15.0
```

## 函数

#### __init__(self, initial_value: float)

**参数:**

- `initial_value` (float, optional):  计算器的初始值，默认为0.0

#### add(self, number: float) -> float

加法运算。

**参数:**

- `number` (float):  要加上的数字

**示例:**

```python
--------
>>> calc = Calculator(10)
>>> calc.add(5)
15.0
```

#### multiply(a: float, b: float) -> float

乘法函数，计算两个数的乘积。

**参数:**

- `a` (float):  第一个乘数
- `b` (float):  第二个乘数

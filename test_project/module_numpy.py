"""NumPy风格docstring测试模块

这个模块演示了NumPy风格的文档字符串格式。
"""

AUTHOR = "测试作者"
DEBUG = True


class Calculator:
    """计算器类，提供基本数学运算功能。
    
    这个类实现了常见的数学运算，包括加减乘除等。
    """
    
    def __init__(self, initial_value: float = 0.0):
        """
        Parameters
        ----------
        initial_value : float, optional
            计算器的初始值，默认为0.0
        """
        self.value = initial_value
    
    def add(self, number: float) -> float:
        """加法运算。
        
        Parameters
        ----------
        number : float
            要加上的数字
            
        Returns
        -------
        float
            加法运算后的结果
            
        Examples
        --------
        >>> calc = Calculator(10)
        >>> calc.add(5)
        15.0
        """
        self.value += number
        return self.value


def multiply(a: float, b: float) -> float:
    """乘法函数，计算两个数的乘积。
    
    Parameters
    ----------
    a : float
        第一个乘数
    b : float
        第二个乘数
        
    Returns
    -------
    float
        两个数的乘积
    """
    return a * b

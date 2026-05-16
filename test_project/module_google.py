"""Google风格docstring测试模块

这个模块演示了Google风格的文档字符串格式。
"""

VERSION = "1.0.0"
MAX_RETRIES = 3


class User:
    """用户类，用于表示系统中的用户信息。
    
    这个类包含了用户的基本信息和相关操作方法。
    """
    
    def __init__(self, name: str, age: int):
        """初始化用户对象。
        
        Args:
            name: 用户名
            age: 用户年龄
        """
        self.name = name
        self.age = age
    
    def get_info(self) -> str:
        """获取用户信息字符串。
        
        Returns:
            格式化的用户信息字符串
            
        Raises:
            ValueError: 当用户名为空时抛出
            
        Examples:
            >>> user = User("张三", 25)
            >>> user.get_info()
            '张三, 25岁'
        """
        if not self.name:
            raise ValueError("用户名不能为空")
        return f"{self.name}, {self.age}岁"


def calculate_sum(a: int, b: int) -> int:
    """计算两个整数的和。
    
    Args:
        a: 第一个整数
        b: 第二个整数
        
    Returns:
        两个整数相加的结果
    """
    return a + b

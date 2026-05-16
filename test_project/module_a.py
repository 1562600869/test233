"""测试模块A - 用于测试重名类功能"""

VERSION = "1.0.0"


class User:
    """用户类A
    
    这个类在module_a中定义
    """
    
    def __init__(self, name: str, age: int):
        """初始化用户
        
        Args:
            name: 用户名，这是一个很长的描述，
                需要多行才能显示完整
            age: 用户年龄
        """
        self.name = name
        self.age = age


def process_user(user: User) -> bool:
    """处理用户
    
    Args:
        user: 要处理的用户对象，
            类型是本模块中的User类
    
    Returns:
        处理是否成功
    """
    return True

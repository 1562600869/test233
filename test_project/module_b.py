"""测试模块B - 用于测试重名类功能"""

DEBUG = True


class User:
    """用户类B
    
    这个类在module_b中定义，与module_a中的User重名
    """
    
    def __init__(self, user_id: int, email: str):
        """初始化用户
        
        Args:
            user_id: 用户ID，数字类型
            email: 用户邮箱地址，
                需要符合邮箱格式
        """
        self.user_id = user_id
        self.email = email


def send_email(user: User, message: str) -> bool:
    """发送邮件给用户
    
    Args:
        user: 要发送邮件的用户对象，
            类型是本模块中的User类
        message: 邮件内容
    
    Returns:
        发送是否成功
    """
    return True

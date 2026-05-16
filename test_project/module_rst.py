"""reStructuredText风格docstring测试模块

这个模块演示了reStructuredText风格的文档字符串格式。
"""

API_KEY = "test-12345"
TIMEOUT = 30


class Database:
    """数据库连接类。
    
    这个类用于管理数据库连接和执行查询操作。
    """
    
    def __init__(self, host: str, port: int):
        """初始化数据库连接。
        
        :param host: 数据库主机地址
        :type host: str
        :param port: 数据库端口号
        :type port: int
        """
        self.host = host
        self.port = port
    
    def query(self, sql: str) -> list:
        """执行SQL查询。
        
        :param sql: 要执行的SQL语句
        :type sql: str
        :return: 查询结果列表
        :rtype: list
        :raises ValueError: 当SQL语句为空时抛出
        """
        if not sql:
            raise ValueError("SQL语句不能为空")
        return []


def divide(a: float, b: float) -> float:
    """除法函数，计算两个数的商。
    
    :param a: 被除数
    :type a: float
    :param b: 除数
    :type b: float
    :return: 两个数相除的结果
    :rtype: float
    """
    if b == 0:
        raise ZeroDivisionError("除数不能为零")
    return a / b

"""
全局异常处理
"""


class AppException(Exception):
    """应用基础异常"""
    def __init__(self, message: str, code: int = 400):
        self.message = message
        self.code = code
        super().__init__(message)


class NotFoundException(AppException):
    """资源未找到"""
    def __init__(self, message: str = "资源不存在"):
        super().__init__(message, code=404)


class UnauthorizedException(AppException):
    """未认证"""
    def __init__(self, message: str = "未登录或登录已过期"):
        super().__init__(message, code=401)


class ForbiddenException(AppException):
    """无权限"""
    def __init__(self, message: str = "没有权限执行此操作"):
        super().__init__(message, code=403)


class ConflictException(AppException):
    """冲突"""
    def __init__(self, message: str = "资源已存在"):
        super().__init__(message, code=409)


class ValidationException(AppException):
    """验证失败"""
    def __init__(self, message: str = "参数验证失败"):
        super().__init__(message, code=422)

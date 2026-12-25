class AppError(Exception):
    def __init__(self, detail: str, status_code: int = 400):
        self.detail = detail
        self.status_code = status_code


class NotAuthenticatedError(AppError):
    def __init__(self):
        super().__init__("Требуется авторизация", 401)


class AccessDeniedError(AppError):
    def __init__(self):
        super().__init__("Недостаточно прав", 403)


class NotFoundError(AppError):
    def __init__(self, detail: str = "Ресурс не найден"):
        super().__init__(detail, 404)
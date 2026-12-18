
class ApiError(Exception):
    def __init__(self,code, info):
        super().__init__(f"{code}: {info}")
        self.code = code
        self.info = info
    
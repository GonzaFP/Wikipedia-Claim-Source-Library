
class ApiError(Exception):
    def __init__(self,code, info):
        self.code = code
        self.info = info
    
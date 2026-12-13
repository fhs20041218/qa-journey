# 脚本要有输入(__main___),输出(函数),数据(日志)才叫脚本

def is_valid_phone(phone: str) -> bool:
    return bool(re.match(r"1[3-9]\d{9}]",phone or ""))
def is_valid_email(email: str) -> bool:
    return bool(re.match(r"[\w.+-]+@[\w-]+\.[\w.]+",email or ""))

if __name__ == "__main__":
    print(is_valid_email(""))
    print(is_valid_email(""))
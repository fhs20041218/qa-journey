def mask_phone(phone):
    return re.sub(r"1[3-9]\d{9}","1[3-9][3-9]****\d{4}",phone)

def mask_idcard(idcard):
    return re.sub(r"\d{18}","\d{5}********\d{4}",idcard)
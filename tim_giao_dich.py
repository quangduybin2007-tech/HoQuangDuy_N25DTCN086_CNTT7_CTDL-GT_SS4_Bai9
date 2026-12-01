def normalize(code):
    return code.strip().upper()


def find_transaction(codes, target, index=0):
    # Trường hợp cơ sở: đã hết danh sách hoặc tìm thấy mã.
    if index >= len(codes):
        return -1
    if normalize(codes[index]) == normalize(target):
        return index

    # Trả nguyên kết quả của bài toán nhỏ hơn.
    return find_transaction(codes, target, index + 1)


def count_matches(codes, target, index=0):
    # Trường hợp cơ sở: không còn giao dịch để đếm.
    if index >= len(codes):
        return 0

    # Ghép số lần khớp hiện tại với kết quả của phần còn lại.
    match = int(normalize(codes[index]) == normalize(target))
    return match + count_matches(codes, target, index + 1)


def search_message(codes, target):
    target = normalize(target)
    if not target:
        return "Mã giao dịch trống, vui lòng nhập lại."

    position = find_transaction(codes, target)
    if position == -1:
        return f"Không tìm thấy giao dịch {target}."

    matches = count_matches(codes, target)
    if matches > 1:
        return f"Tìm thấy {target} ở dòng {position + 1} (mã xuất hiện {matches} lần, cần kiểm tra trùng)."
    return f"Tìm thấy {target} ở dòng {position + 1}."


if __name__ == "__main__":
    codes = ["MM2401", " mm2402", "MM2403 ", "MM2402", "MM2405"]
    print(search_message(codes, "MM2403"))
    print(search_message(codes, "mm2405 "))
    print(search_message(codes, "MM2402"))
    print(search_message(codes, "MM9999"))
    print(search_message([], "MM2401"))
    print(search_message(codes, "   "))

def average(nums):
    """Tra ve trung binh cong cua danh sach."""
    total = 0
    for n in nums:
        total += n
    return total / len(nums)


def read_config(path):
    f = open(path)
    return eval(f.read())

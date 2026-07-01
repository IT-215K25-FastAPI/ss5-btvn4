# 1. Phân tích Input/Output
# Input bài toán là gì?
# Input của bài toán là các thông tin mới cần đưa vào cập nhật như: code, name, price, stock

# Output thành công trả về kết quả gì?
# Output thành công thì trả về status: Thành công, message: cập nhật thông tin sản phẩm thành công, data: thông tin cập nhật
# Output thất bại trả về kết quả gì?
# Output thất bại sẽ trả về lỗi 404 kèm thông báo lỗi sản phẩm không tồn tại hoặc không tìm thấy sản phẩm

# 2. Đề xuất tối thiểu 2 giải pháp
# Sinh viên cần phân tích ít nhất 2 hướng xử lý:
# Giải pháp 1 duyệt list xử lý như thế nào?
# Sẽ xử lý bằng cách duyệt list bằng enumerate sau đó với mỗi sản phẩm thì truy cập đến thuộc tính id để đối chiếu với id ở endpoint nếu tìm thấy thì in trạng thái, thông báo và thông tin cập nhật còn nếu không tìm thấy thì in ra lỗi kèm thông báo.

# Giải pháp 2 là dùng dict xử lý như thế nào?
# Sẽ xử lý bằng các bước sau:
# B1: Chuyển đổi từ list sang dict chứa dict
# B2: Dùng phương thức get() để kiểm tra có key nào == product_id không nếu không thì bắn lỗi và dừng chương trình ngay còn nếu tồn tại thì lưu lại sản phẩm cần cập nhật
# B3: Dùng model_dump để đổi dữ liệu từ dữ liệu người dùng nhập vào sang dạng dictionary với tham số exclude_unset=True sẽ chỉ lấy những giá trị mà người dùng nhập vào mà thôi còn giá trị none thì bỏ qua
# B4: Cuối cùng dùng vòng for duyệt qua dict chứa thông tin từ client sửa value ở key mà client truyền vào

# 2: So sánh & Lựa chọn giải pháp
# Tiêu chí

# Giải pháp 1: Duyệt list
# Về tốc độ tìm kiếm thì đối với dữ liệu ít thì khá nhanh còn đối với dữ liệu nhiều sẽ quá tải. Bộ nhớ sẽ tốn nhiều hơn khi dữ liệu trở nên lớn. Dễ hiểu hơn. Bảo trì được nhưng mất thời gian do nhiều logic và code dài. Bối cảnh phù hợp đối với cái mô hình nhỏ ít dữ liệu và server ít bị quá tải.
# Giải pháp 2: Dùng dict
# Về tốc độ tìm kiến nhanh. Bộ nhớ sẽ được tiết kiệm hơn do ít sử dụng vòng for. Khó hiểu hơn chút do sử dụng các hàm có sẵn ít logic. Dễ bảo trì do ít logic và code ngắn. Bối cảnh dùng cho hệ thống lớn.

# Kết luận lựa chọn: Nên chọn giải pháp nào
# Nên chọn giải pháp 1 để dễ xử lý

# Phần 3:  Triển khai code
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI()

products = [
    {"id": 1, "code": "SP001", "name": "Keyboard", "price": 500000, "stock": 10},
    {"id": 2, "code": "SP002", "name": "Mouse", "price": 300000, "stock": 5},
]


class ProductUpdate(BaseModel):
    code: str
    name: str
    price: int = Field(gt=0)
    stock: int = Field(ge=0)


def duplicate_code_product(products: list, code: str):
    is_found_duplicate = False
    for product in products:
        if product["code"] == code:
            continue
        is_found_duplicate = True

    if not is_found_duplicate:
        return True

    return False


def find_product_by_id(id: int):
    for p in products:
        if p["id"] == id:
            return p
    return None


@app.get("/products")
def get():
    return products


@app.put("/products/{product_id}")
def update_product(product_id: int, product: ProductUpdate):
    product_update = find_product_by_id(product_id)
    if not product_update:
        raise HTTPException(status_code=404, detail="Không tìm thấy sản phẩm")

    check_duplicate = duplicate_code_product(products, product_update["code"])
    if not check_duplicate:
        raise HTTPException(status_code=409, detail="Mã sản phẩm bị trùng")
    product_update.update(code=product.code)
    product_update.update(name=product.name)
    product_update.update(price=product.price)
    product_update.update(stock=product.stock)

    return {
        "status": "success",
        "message": "Cập nhật sản phẩm thành công",
        "data": product_update,
    }

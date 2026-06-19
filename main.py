from abc import ABC, abstractmethod



class BaseProduct(ABC):
    """Lớp trừu tượng định nghĩa bộ khung chuẩn cho hàng hóa"""
    warehouse_name = "Amazon Logistics"
    base_storage_fee = 5000

    def __init__(self, product_code, product_name):
        if not self.validate_product_code(product_code):
            raise ValueError("Mã sản phẩm không hợp lệ! Phải gồm đúng 10 ký tự và bắt đầu bằng chữ cái.")
        
        self.product_code = product_code
        self.product_name = product_name  
        self.__stock_quantity = 0        

   
    @property
    def product_name(self):
        return self.__product_name

    @product_name.setter
    def product_name(self, value):
        self.__product_name = " ".join(value.strip().split()).upper()

    @property
    def stock_quantity(self):
        return self.__stock_quantity

    def _modify_stock(self, amount):
        """Hàm protected giúp các lớp con thay đổi số lượng tồn kho an toàn"""
        self.__stock_quantity += amount

  
    @abstractmethod
    def import_stock(self, quantity):
        pass

    @abstractmethod
    def export_stock(self, quantity):
        pass

    # --- Operator Overloading ---
    def __add__(self, other):
      
        if not isinstance(other, BaseProduct):
            return NotImplemented
        return self.stock_quantity + other.stock_quantity

    def __lt__(self, other):
        if not isinstance(other, BaseProduct):
            return NotImplemented
        return self.stock_quantity < other.stock_quantity

    
    @staticmethod
    def validate_product_code(product_code):
        product_code_str = str(product_code)
        return len(product_code_str) == 10 and product_code_str[0].isalpha()

  
    @classmethod
    def update_warehouse_name(cls, new_name):
        cls.warehouse_name = new_name




class ColdStorageProduct(BaseProduct):
    def __init__(self, product_code, product_name, required_temperature):
        super().__init__(product_code, product_name)
        self.required_temperature = required_temperature

    def import_stock(self, quantity):
        self._modify_stock(quantity)

    def export_stock(self, quantity):
        loss_penalty = quantity * 0.05
        total_deduction = quantity + loss_penalty
        
        if self.stock_quantity >= total_deduction:
            self._modify_stock(-total_deduction)
            print("Xuất kho thành công!")
            print(f"Số lượng yêu cầu: {quantity} đơn vị")
            print(f"Số lượng hao hụt bảo quản (5%): {loss_penalty} đơn vị")
            print(f"Tổng số lượng khấu trừ trong kho: {total_deduction} đơn vị")
        else:
            raise ValueError("Lỗi: Số lượng tồn kho không đủ để đáp ứng cả yêu cầu xuất và mức hao hụt 5%.")

    def apply_cooling_cost(self):
        cost = self.stock_quantity * abs(self.required_temperature) * 100
        print(f"Chi phí làm lạnh phát sinh trong ngày: +{cost:,.0f} VND")


class HazardousProduct(BaseProduct):
    def __init__(self, product_code, product_name, max_safety_limit):
        super().__init__(product_code, product_name)
        self.max_safety_limit = max_safety_limit

    def import_stock(self, quantity):
      
        if self.stock_quantity + quantity > self.max_safety_limit:
            raise ValueError(f"Giao dịch thất bại! Số lượng nhập vào khiến tồn kho vượt quá hạn mức an toàn cho phép (Tối đa: {self.max_safety_limit}).")
        self._modify_stock(quantity)

    def export_stock(self, quantity):
        if self.stock_quantity >= quantity:
            self._modify_stock(-quantity)
            print(f"Xuất kho thành công {quantity} đơn vị.")
        else:
            raise ValueError("Lỗi: Không đủ số lượng tồn kho để xuất.")




class HybridPremiumProduct(ColdStorageProduct, HazardousProduct):
    def __init__(self, product_code, product_name, required_temperature, max_safety_limit):
       
        BaseProduct.__init__(self, product_code, product_name)
        self.required_temperature = required_temperature
        self.max_safety_limit = max_safety_limit

    def import_stock(self, quantity):
       
        if self.stock_quantity + quantity > self.max_safety_limit:
             raise ValueError(f"Giao dịch thất bại! Số lượng nhập vào khiến tồn kho vượt quá hạn mức an toàn cho phép (Tối đa: {self.max_safety_limit}).")
       
        self._modify_stock(quantity)

    def export_stock(self, quantity):
       
        super().export_stock(quantity)




class FedExCarrier:
    def ship_package(self, product, quantity):
        print(f"[Hệ thống FedEx]: Đang tiếp nhận mã sản phẩm {product.product_code}...")
        product.export_stock(quantity)

class DHLCarrier:
    def ship_package(self, product, quantity):
        print(f"[Hệ thống DHL]: Xác nhận vận chuyển nội địa cho {product.product_name}...")
        product.export_stock(quantity)

def dispatch_to_carrier(carrier_agent, product, quantity):
    try:
       
        carrier_agent.ship_package(product, quantity)
        print("Xác thực đối tác bằng Duck Typing thành công!")
        print(f"Đơn vị vận chuyển đã tiếp nhận đơn hàng số lượng: {quantity} đơn vị.")
        print(f"Số lượng tồn kho cập nhật: {product.stock_quantity} đơn vị.")
    except AttributeError:
        print("Lỗi (AttributeError): Đơn vị vận chuyển không hợp lệ hoặc chưa ký kết hợp đồng kỹ thuật.")




def main():
    products = []
    current_product = None

    while True:
        print("\n===== AMAZON INVENTORY SIMULATOR PRO =====")
        print("1. Đăng ký mã hàng hóa mới")
        print("2. Xem thông tin & Kiểm tra thứ tự kế thừa (MRO)")
        print("3. Giao dịch Nhập / Xuất kho (Đa hình)")
        print("4. Kiểm tra điều kiện bảo quản / Tính chi phí phụ trội")
        print("5. Kiểm tra tính năng gộp lô hàng & So sánh tồn kho (Overloading)")
        print("6. Điều phối vận chuyển qua Đối tác thứ ba (Duck Typing)")
        print("7. Kiểm tra Bẫy bảo mật (Tạo BaseProduct trực tiếp)")
        print("8. Thoát chương trình")
        print("==========================================")
        
        choice = input("Chọn chức năng (1-8): ")

        if choice == '1':
            print("\n--- CHỌN LOẠI SẢN PHẨM KHỞI TẠO ---")
            print("1. Cold Storage Product (Hàng Đông Lạnh)")
            print("2. Hazardous Product (Hàng Nguy Hiểm)")
            print("3. Hybrid Premium Product (Hàng Lai Cao Cấp)")
            p_type = input("Chọn loại sản phẩm (1-3): ")
            code = input("Nhập mã sản phẩm 10 ký tự (bắt đầu bằng chữ): ")
            
            try:
                if p_type == '1':
                    name = input("Nhập tên sản phẩm: ")
                    temp = float(input("Nhập nhiệt độ bảo quản yêu cầu (độ C): "))
                    prod = ColdStorageProduct(code, name, temp)
                    print(f"\nĐăng ký sản phẩm Đông Lạnh thành công!\nTên sản phẩm: {prod.product_name}")
                elif p_type == '2':
                    name = input("Nhập tên sản phẩm: ")
                    limit = float(input("Nhập hạn mức an toàn tối đa: "))
                    prod = HazardousProduct(code, name, limit)
                    print(f"\nĐăng ký sản phẩm Nguy Hiểm thành công!\nTên sản phẩm: {prod.product_name}")
                elif p_type == '3':
                    name = input("Nhập tên sản phẩm: ")
                    temp = float(input("Nhập nhiệt độ bảo quản yêu cầu (độ C): "))
                    limit = float(input("Nhập hạn mức an toàn tối đa: "))
                    prod = HybridPremiumProduct(code, name, temp, limit)
                    print(f"\nĐăng ký sản phẩm Lai Cao Cấp thành công!\nTên sản phẩm: {prod.product_name}")
                else:
                    print("Lựa chọn loại sản phẩm không hợp lệ.")
                    continue
                
                products.append(prod)
                current_product = prod
            except ValueError as e:
                print(e)

        elif choice == '2':
            if not current_product:
                print("Hệ thống chưa có thông tin sản phẩm. Vui lòng đăng ký ở Chức năng 1 trước.")
                continue
            print("\n--- THÔNG TIN SẢN PHẨM HIỆN TẠI ---")
            print(f"Loại sản phẩm: {current_product.__class__.__name__}")
            print(f"Chuỗi kho: {current_product.warehouse_name}")
            print(f"Mã sản phẩm: {current_product.product_code}")
            print(f"Tên sản phẩm: {current_product.product_name}")
            print(f"Số lượng tồn kho: {current_product.stock_quantity} đơn vị")
            if hasattr(current_product, 'required_temperature'):
                print(f"Nhiệt độ yêu cầu: {current_product.required_temperature} độ C")
            if hasattr(current_product, 'max_safety_limit'):
                print(f"Hạn mức an toàn tối đa: {current_product.max_safety_limit} đơn vị")
            
            print("\n[Debug] MRO (Method Resolution Order):")
            for cls in current_product.__class__.mro():
                print(f" -> {cls.__name__}")

        elif choice == '3':
            if not current_product:
                print("Vui lòng chọn sản phẩm trước.")
                continue
            print("\n--- GIAO DỊCH NHẬP / XUẤT KHO ---")
            act = input("1. Nhập kho\n2. Xuất kho\nChọn giao dịch (1-2): ")
            try:
                qty = float(input("Nhập số lượng: "))
                if act == '1':
                    current_product.import_stock(qty)
                    print(f"Số lượng tồn kho cập nhật: {current_product.stock_quantity} đơn vị")
                elif act == '2':
                    current_product.export_stock(qty)
            except ValueError as e:
                print(e)

        elif choice == '4':
            if not current_product:
                continue
            if hasattr(current_product, 'apply_cooling_cost'):
                print("\n--- TÍNH PHÍ BẢO QUẢN ĐÔNG LẠNH ---")
                print(f"Số lượng tồn kho hiện tại: {current_product.stock_quantity} đơn vị")
                print(f"Nhiệt độ yêu cầu: {current_product.required_temperature} độ C")
                current_product.apply_cooling_cost()
            else:
                print("Tính năng không hỗ trợ: Sản phẩm hiện tại không thuộc nhóm hàng đông lạnh.")

        elif choice == '5':
            if not current_product or len(products) < 2:
                print("Cần ít nhất 2 sản phẩm trong hệ thống để thực hiện chức năng này.")
                continue
            print("\n--- ĐỒNG BỘ & SO SÁNH TỒN KHO (OPERATOR OVERLOADING) ---")
            print(f"Sản phẩm hiện tại (A): {current_product.product_name} (Tồn kho: {current_product.stock_quantity} đơn vị)")
            print("Danh sách sản phẩm đối ứng (B):")
            for i, p in enumerate(products):
                if p != current_product:
                    print(f"{i}. {p.product_code} ({p.product_name} - Tồn kho: {p.stock_quantity} đơn vị)")
            
            try:
                idx = int(input("Chọn ID sản phẩm đối ứng: "))
                target_prod = products[idx]
                
                is_less = current_product < target_prod
                total_stock = current_product + target_prod
                
                print(f"\n[Kết quả So sánh (__lt__)]: Tồn kho sản phẩm A {'NHỎ HƠN' if is_less else 'LỚN HƠN HOẶC BẰNG'} tồn kho sản phẩm B.")
                print(f"[Kết quả Tổng hợp (__add__)]: Tổng số lượng tồn kho của cả 2 mã sản phẩm là: {total_stock} đơn vị.")
            except IndexError:
                print("ID không hợp lệ.")
            except TypeError:
                print("Lỗi: Không thể thực hiện phép tính với đối tượng này.")

        elif choice == '6':
            if not current_product:
                continue
            print("\n--- ĐIỀU PHỐI ĐƠN VỊ VẬN CHUYỂN NGOÀI ---")
            gw_choice = input("1. Vận chuyển qua đối tác FedEx\n2. Vận chuyển qua đối tác DHL\n3. Thử đối tác ảo (Bẫy 4)\nChọn đối tác (1-3): ")
            try:
                qty = float(input("Nhập số lượng hàng hóa bàn giao: "))
                if gw_choice == '1':
                    dispatch_to_carrier(FedExCarrier(), current_product, qty)
                elif gw_choice == '2':
                    dispatch_to_carrier(DHLCarrier(), current_product, qty)
                elif gw_choice == '3':
                    class FakeCarrier: pass
                    dispatch_to_carrier(FakeCarrier(), current_product, qty)
            except ValueError as e:
                print(e)

        elif choice == '7':
          
            print("\n[Kiểm thử Bẫy 1] Thử khởi tạo trực tiếp BaseProduct...")
            try:
                prod = BaseProduct("AMZ0000000", "Lỗi")
            except TypeError as e:
                print(f"Đã bắt được lỗi TypeError thành công!\nNội dung lỗi: {e}")
                
        elif choice == '8':
            print("Cảm ơn đã sử dụng hệ thống Amazon Inventory Simulator Pro!")
            break
        else:
            print("Lựa chọn không hợp lệ!")

if __name__ == "__main__":
    main()
import flask
from config.db import get_connection
from decimal import Decimal

from config.auth import require_auth, ADMIN, STAFF, is_manager, is_owner_customer, current_user, forbidden

orders_bp = flask.Blueprint("orders_bp", __name__)


# GET ALL
@orders_bp.route('/orders/getall', methods=['GET'])
@require_auth(ADMIN, STAFF)
def get_all_orders():
    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT o.OrderID, o.CustomerID, c.CustomerName, o.OrderCreatedDate, o.ReceiverName, 
                   o.ReceiverPhone, o.ReceiverAddress, o.OrderTotalAmount, o.OrderStatus
            FROM Orders o
            LEFT JOIN Customer c ON o.CustomerID = c.CustomerID
        """)

        keys = [col[0] for col in cursor.description]
        results = [dict(zip(keys, row)) for row in cursor.fetchall()]

        cursor.close()
        conn.close()

        return flask.jsonify(results)

    except Exception as e:
        return flask.jsonify({"mess": str(e)}), 500


# GET BY ID
@orders_bp.route('/orders/getbyid/<id>', methods=['GET'])
@require_auth(ADMIN, STAFF)
def get_orders_by_id(id):
    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT o.OrderID, o.CustomerID, c.CustomerName, o.OrderCreatedDate, o.ReceiverName, 
                   o.ReceiverPhone, o.ReceiverAddress, o.OrderTotalAmount, o.OrderStatus
            FROM Orders o
            LEFT JOIN Customer c ON o.CustomerID = c.CustomerID
            WHERE o.OrderID = ?
        """, (id,))

        keys = [col[0] for col in cursor.description]
        results = [dict(zip(keys, row)) for row in cursor.fetchall()]

        cursor.close()
        conn.close()

        return flask.jsonify(results)

    except Exception as e:
        return flask.jsonify({"mess": str(e)}), 500


# GET BY CUSTOMER ID
@orders_bp.route('/orders/getbycustomerid/<customer_id>', methods=['GET'])
@require_auth()
def get_orders_by_customer_id(customer_id):
    if not (is_manager() or is_owner_customer(customer_id)):
        return forbidden()
    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT o.OrderID, o.CustomerID, c.CustomerName, o.OrderCreatedDate, o.ReceiverName, 
                   o.ReceiverPhone, o.ReceiverAddress, o.OrderTotalAmount, o.OrderStatus
            FROM Orders o
            LEFT JOIN Customer c ON o.CustomerID = c.CustomerID
            WHERE o.CustomerID = ?
        """, (customer_id,))

        keys = [col[0] for col in cursor.description]
        results = [dict(zip(keys, row)) for row in cursor.fetchall()]

        cursor.close()
        conn.close()

        return flask.jsonify(results)

    except Exception as e:
        return flask.jsonify({"mess": str(e)}), 500


# SEARCH
@orders_bp.route('/orders/search', methods=['GET'])
@require_auth(ADMIN, STAFF)
def search_orders():
    try:
        keyword = flask.request.args.get('keyword', '')
        search_type = flask.request.args.get('type', '')

        conn = get_connection()
        cursor = conn.cursor()

        if search_type == 'id':
            cursor.execute("""
                SELECT o.OrderID, o.CustomerID, c.CustomerName, o.OrderCreatedDate, o.ReceiverName, 
                       o.ReceiverPhone, o.ReceiverAddress, o.OrderTotalAmount, o.OrderStatus
                FROM Orders o
                LEFT JOIN Customer c ON o.CustomerID = c.CustomerID
                WHERE o.OrderID LIKE ?
            """, (f'%{keyword}%',))
        elif search_type == 'customer':
            cursor.execute("""
                SELECT o.OrderID, o.CustomerID, c.CustomerName, o.OrderCreatedDate, o.ReceiverName, 
                       o.ReceiverPhone, o.ReceiverAddress, o.OrderTotalAmount, o.OrderStatus
                FROM Orders o
                LEFT JOIN Customer c ON o.CustomerID = c.CustomerID
                WHERE c.CustomerName LIKE ?
            """, (f'%{keyword}%',))
        elif search_type == 'phone':
            cursor.execute("""
                SELECT o.OrderID, o.CustomerID, c.CustomerName, o.OrderCreatedDate, o.ReceiverName, 
                       o.ReceiverPhone, o.ReceiverAddress, o.OrderTotalAmount, o.OrderStatus
                FROM Orders o
                LEFT JOIN Customer c ON o.CustomerID = c.CustomerID
                WHERE o.ReceiverPhone LIKE ?
            """, (f'%{keyword}%',))
        else:
            cursor.close()
            conn.close()
            return flask.jsonify([])

        keys = [col[0] for col in cursor.description]
        results = [dict(zip(keys, row)) for row in cursor.fetchall()]

        cursor.close()
        conn.close()

        return flask.jsonify(results)

    except Exception as e:
        return flask.jsonify({"mess": str(e)}), 500


# SEARCH BY MONTH/YEAR (NEW)
@orders_bp.route('/orders/searchbymonthyear', methods=['GET'])
@require_auth(ADMIN, STAFF)
def search_by_month_year():
    try:
        month = flask.request.args.get('month', '')
        year = flask.request.args.get('year', '')

        if not month or not year:
            return flask.jsonify({"mess": "Vui lòng cung cấp tháng và năm"}), 400

        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT o.OrderID, o.CustomerID, c.CustomerName, o.OrderCreatedDate, o.ReceiverName, 
                   o.ReceiverPhone, o.ReceiverAddress, o.OrderTotalAmount, o.OrderStatus
            FROM Orders o
            LEFT JOIN Customer c ON o.CustomerID = c.CustomerID
            WHERE MONTH(o.OrderCreatedDate) = ? AND YEAR(o.OrderCreatedDate) = ?
            ORDER BY o.OrderCreatedDate DESC
        """, (month, year))

        keys = [col[0] for col in cursor.description]
        results = [dict(zip(keys, row)) for row in cursor.fetchall()]

        cursor.close()
        conn.close()

        return flask.jsonify(results)

    except Exception as e:
        return flask.jsonify({"mess": str(e)}), 500


# FILTER BY STATUS
@orders_bp.route('/orders/filterbystatus/<status>', methods=['GET'])
@require_auth(ADMIN, STAFF)
def filter_by_status(status):
    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT o.OrderID, o.CustomerID, c.CustomerName, o.OrderCreatedDate, o.ReceiverName, 
                   o.ReceiverPhone, o.ReceiverAddress, o.OrderTotalAmount, o.OrderStatus
            FROM Orders o
            LEFT JOIN Customer c ON o.CustomerID = c.CustomerID
            WHERE o.OrderStatus = ?
        """, (status,))

        keys = [col[0] for col in cursor.description]
        results = [dict(zip(keys, row)) for row in cursor.fetchall()]

        cursor.close()
        conn.close()

        return flask.jsonify(results)

    except Exception as e:
        return flask.jsonify({"mess": str(e)}), 500


# ADD
@orders_bp.route('/orders/add', methods=['POST'])
@require_auth(ADMIN, STAFF)
def add_orders():
    try:
        data = flask.request.json

        # Validate required fields
        required_fields = ["customerID", "orderCreatedDate", "receiverName",
                           "receiverPhone", "receiverAddress", "orderTotalAmount", "orderStatus"]

        for field in required_fields:
            if field not in data:
                return flask.jsonify({"mess": f"Missing field: {field}"}), 400

        conn = get_connection()
        cursor = conn.cursor()

        command = """
        INSERT INTO Orders (CustomerID, OrderCreatedDate, ReceiverName, ReceiverPhone, ReceiverAddress, OrderTotalAmount, OrderStatus)
        OUTPUT INSERTED.OrderID
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """

        cursor.execute(command, (
            data["customerID"],
            data["orderCreatedDate"],
            data["receiverName"],
            data["receiverPhone"],
            data["receiverAddress"],
            data["orderTotalAmount"],
            data["orderStatus"]
        ))
        order_id = cursor.fetchone()[0]
        conn.commit()

        cursor.close()
        conn.close()

        return flask.jsonify({"mess": "them thanh cong", "OrderID": order_id})

    except Exception as e:
        return flask.jsonify({"mess": str(e)}), 500


# ===== CHECKOUT (khách hàng đặt hàng) =====
# Mọi số tiền đều tính ở đây từ giá trong DB, client chỉ gửi BookID + số lượng.
SHIPPING_FEE = Decimal("50000")
MAX_ITEMS_PER_ORDER = 50
MAX_QUANTITY_PER_ITEM = 1000


class CheckoutError(Exception):
    def __init__(self, message, status=400):
        super().__init__(message)
        self.message = message
        self.status = status


def _parse_checkout_request(data):
    if not isinstance(data, dict):
        raise CheckoutError("Dữ liệu không hợp lệ")

    receiver = {}
    for field, max_len in (("ReceiverName", 100), ("ReceiverPhone", 15), ("ReceiverAddress", 200)):
        value = str(data.get(field) or "").strip()
        if not value:
            raise CheckoutError(f"Thiếu thông tin: {field}")
        if len(value) > max_len:
            raise CheckoutError(f"{field} tối đa {max_len} ký tự")
        receiver[field] = value

    items = data.get("Items")
    if not isinstance(items, list) or not items:
        raise CheckoutError("Giỏ hàng trống")
    if len(items) > MAX_ITEMS_PER_ORDER:
        raise CheckoutError(f"Tối đa {MAX_ITEMS_PER_ORDER} đầu sách mỗi đơn")

    # Gộp các dòng trùng BookID
    quantities = {}
    for item in items:
        try:
            book_id = int(item["BookID"])
            quantity = int(item["Quantity"])
        except (KeyError, TypeError, ValueError):
            raise CheckoutError("Sản phẩm trong giỏ hàng không hợp lệ")
        if quantity <= 0:
            raise CheckoutError("Số lượng phải lớn hơn 0")
        quantities[book_id] = quantities.get(book_id, 0) + quantity
        if quantities[book_id] > MAX_QUANTITY_PER_ITEM:
            raise CheckoutError("Số lượng vượt quá giới hạn")

    return receiver, quantities


def _out_of_stock_message(cursor, book_id, quantity):
    cursor.execute("SELECT BookName, BookQuantity, BookStatus FROM Book WHERE BookID = ?", (book_id,))
    row = cursor.fetchone()
    if row is None:
        return f"Sách #{book_id} không tồn tại"
    name, stock, status = row
    if status != 1:
        return f"Sách '{name}' đã ngừng bán"
    return f"Sách '{name}' chỉ còn {stock or 0} cuốn (bạn đặt {quantity})"


@orders_bp.route('/orders/checkout', methods=['POST'])
@require_auth()
def checkout():
    customer_id = current_user()["customer_id"]
    if customer_id is None:
        return flask.jsonify({"success": False, "mess": "Tài khoản không gắn với khách hàng"}), 403

    try:
        receiver, quantities = _parse_checkout_request(flask.request.json)
    except CheckoutError as e:
        return flask.jsonify({"success": False, "mess": e.message}), e.status

    conn = get_connection()
    cursor = conn.cursor()
    try:
        # pyodbc mặc định autocommit=False: mọi lệnh dưới đây nằm trong 1 transaction.
        # Sắp xếp theo BookID để các đơn đồng thời khóa dòng theo cùng thứ tự (tránh deadlock).
        lines = []
        subtotal = Decimal("0")
        for book_id in sorted(quantities):
            quantity = quantities[book_id]

            # Trừ kho + lấy giá hiện tại trong cùng 1 lệnh, chỉ khi đang bán và đủ hàng
            cursor.execute("""
                UPDATE Book
                SET BookQuantity = BookQuantity - ?
                OUTPUT INSERTED.BookPrice
                WHERE BookID = ? AND BookStatus = 1 AND BookQuantity >= ?
            """, (quantity, book_id, quantity))
            row = cursor.fetchone()

            if row is None:
                message = _out_of_stock_message(cursor, book_id, quantity)
                raise CheckoutError(message, 409)

            unit_price = Decimal(str(row[0] or 0))
            lines.append((book_id, quantity, unit_price))
            subtotal += unit_price * quantity

        total = subtotal + SHIPPING_FEE

        cursor.execute("""
            INSERT INTO Orders (CustomerID, OrderCreatedDate, ReceiverName, ReceiverPhone,
                                ReceiverAddress, OrderTotalAmount, OrderStatus)
            OUTPUT INSERTED.OrderID
            VALUES (?, GETDATE(), ?, ?, ?, ?, 0)
        """, (customer_id, receiver["ReceiverName"], receiver["ReceiverPhone"],
              receiver["ReceiverAddress"], total))
        order_id = cursor.fetchone()[0]

        for book_id, quantity, unit_price in lines:
            cursor.execute("""
                INSERT INTO OrderDetail (OrderID, BookID, Quantity, UnitPrice)
                VALUES (?, ?, ?, ?)
            """, (order_id, book_id, quantity, unit_price))

        conn.commit()

        return flask.jsonify({
            "success": True,
            "mess": "Đặt hàng thành công",
            "OrderID": order_id,
            "SubTotal": float(subtotal),
            "Shipping": float(SHIPPING_FEE),
            "Total": float(total)
        })

    except CheckoutError as e:
        conn.rollback()
        return flask.jsonify({"success": False, "mess": e.message}), e.status
    except Exception as e:
        conn.rollback()
        return flask.jsonify({"success": False, "mess": str(e)}), 500
    finally:
        cursor.close()
        conn.close()


# UPDATE
@orders_bp.route('/orders/update', methods=['PUT'])
@require_auth(ADMIN, STAFF)
def update_orders():
    try:
        data = flask.request.json
        conn = get_connection()
        cursor = conn.cursor()

        command = """
        UPDATE Orders
        SET CustomerID=?, OrderCreatedDate=?, ReceiverName=?, ReceiverPhone=?, 
            ReceiverAddress=?, OrderTotalAmount=?, OrderStatus=?
        WHERE OrderID=?
        """

        cursor.execute(command, (
            data["CustomerID"],
            data["OrderCreatedDate"],
            data["ReceiverName"],
            data["ReceiverPhone"],
            data["ReceiverAddress"],
            data["OrderTotalAmount"],
            data["OrderStatus"],
            data["OrderID"]
        ))
        conn.commit()

        cursor.close()
        conn.close()

        return flask.jsonify({"mess": "cap nhat thanh cong"})

    except Exception as e:
        return flask.jsonify({"mess": str(e)}), 500


# UPDATE STATUS
@orders_bp.route('/orders/updatestatus', methods=['PUT'])
@require_auth(ADMIN, STAFF)
def update_status():
    try:
        data = flask.request.json
        conn = get_connection()
        cursor = conn.cursor()

        command = """
        UPDATE Orders
        SET OrderStatus = ?
        WHERE OrderID = ?
        """

        cursor.execute(command, (
            data["orderStatus"],
            data["orderID"]
        ))
        conn.commit()

        cursor.close()
        conn.close()

        return flask.jsonify({"mess": "cap nhat thanh cong"})

    except Exception as e:
        return flask.jsonify({"mess": str(e)}), 500


# DELETE
@orders_bp.route('/orders/delete/<id>', methods=['DELETE'])
@require_auth(ADMIN, STAFF)
def delete_orders(id):
    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("DELETE FROM Orders WHERE OrderID = ?", (id,))
        conn.commit()

        cursor.close()
        conn.close()

        return flask.jsonify({"mess": "xoa thanh cong"})

    except Exception as e:
        return flask.jsonify({"mess": str(e)}), 500
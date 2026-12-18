using QuanLyBanSach.Models;
using System;
using System.Collections.Generic;
using System.Linq;
using System.Threading.Tasks;

namespace QuanLyBanSach.Services
{
    public class CheckoutAPI
    {
        private readonly BookAPI _bookAPI;
        private readonly OrderAPI _orderAPI;

        public CheckoutAPI()
        {
            _bookAPI = new BookAPI();
            _orderAPI = new OrderAPI();
        }

        public async Task<CheckoutViewModel> GetCheckoutViewModelAsync(List<CartItem> cart, string customerName, int customerId)
        {
            var checkoutItems = new List<CheckoutItem>();
            decimal totalAmount = 0;

            foreach (var item in cart)
            {
                var book = await _bookAPI.GetById(item.BookId);
                if (book != null)
                {
                    decimal itemTotal = book.BookPrice * item.Quantity;
                    totalAmount += itemTotal;

                    checkoutItems.Add(new CheckoutItem
                    {
                        BookId = item.BookId,
                        BookName = book.BookName,
                        BookPrice = book.BookPrice,
                        Quantity = item.Quantity,
                        ItemTotal = itemTotal
                    });
                }
            }

            return new CheckoutViewModel
            {
                Items = checkoutItems,
                SubTotal = totalAmount,
                Shipping = 50000,
                Total = totalAmount + 50000,
                CustomerName = customerName,
                CustomerId = customerId
            };
        }

        // Đặt hàng: chỉ gửi BookID + số lượng. Giá, phí ship, tổng tiền, trừ kho
        // đều do API tính trong 1 transaction; khách hàng lấy từ JWT.
        public async Task<(bool success, string message, int? orderId)> CreateOrderAsync(
            OrderRequest request,
            List<CartItem> cart)
        {
            var payload = new
            {
                ReceiverName = request.ReceiverName,
                ReceiverPhone = request.ReceiverPhone,
                ReceiverAddress = request.ReceiverAddress,
                Items = cart.Select(c => new { BookID = c.BookId, Quantity = c.Quantity }).ToList()
            };

            var result = await _orderAPI.Checkout(payload);

            if (result.success)
            {
                // tồn kho đã đổi -> bỏ cache để trang sách hiển thị số lượng mới
                foreach (var item in cart)
                    BookAPI.InvalidateCache(item.BookId);
            }

            return result;
        }
    }
}
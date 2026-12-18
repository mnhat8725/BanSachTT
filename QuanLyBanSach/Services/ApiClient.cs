using System.Net;
using System.Net.Http.Headers;

namespace QuanLyBanSach.Services
{
    /// <summary>
    /// Gắn JWT của người dùng hiện tại (lưu trong Session) vào mọi request gọi Python API.
    /// HttpContextAccessor dùng AsyncLocal nên đọc đúng request đang xử lý,
    /// kể cả khi HttpClient là static dùng chung.
    /// </summary>
    public class AuthTokenHandler : DelegatingHandler
    {
        public const string SessionKey = "JwtToken";

        // Các key session do AccessController.Login ghi
        public static readonly string[] LoginSessionKeys =
        {
            SessionKey, "Username", "AccountType", "AccountDisplayName",
            "AccountID", "CustomerID", "CustomerName"
        };

        private static readonly IHttpContextAccessor _accessor = new HttpContextAccessor();

        public AuthTokenHandler() { }

        public AuthTokenHandler(HttpMessageHandler innerHandler) : base(innerHandler) { }

        protected override async Task<HttpResponseMessage> SendAsync(
            HttpRequestMessage request, CancellationToken cancellationToken)
        {
            var session = _accessor.HttpContext?.Session;
            var token = session?.GetString(SessionKey);

            if (!string.IsNullOrEmpty(token))
            {
                request.Headers.Authorization = new AuthenticationHeaderValue("Bearer", token);
            }

            var response = await base.SendAsync(request, cancellationToken);

            // Token hết hạn / không hợp lệ -> đăng xuất để lần sau bị chuyển về trang đăng nhập
            // (chỉ xóa thông tin đăng nhập, giữ lại giỏ hàng)
            if (response.StatusCode == HttpStatusCode.Unauthorized && !string.IsNullOrEmpty(token) && session != null)
            {
                foreach (var key in LoginSessionKeys)
                    session.Remove(key);
            }

            return response;
        }
    }

    public static class ApiClient
    {
        public static readonly HttpClient Http = new HttpClient(new AuthTokenHandler(new HttpClientHandler()))
        {
            Timeout = TimeSpan.FromSeconds(30)
        };
    }
}

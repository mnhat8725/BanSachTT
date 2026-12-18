using Microsoft.AspNetCore.Mvc;
using Microsoft.AspNetCore.Mvc.Filters;
using QuanLyBanSach.Services;

namespace QuanLyBanSach.Models.Authentication
{
    public class Authentication : ActionFilterAttribute
    {
        public override void OnActionExecuting(ActionExecutingContext context)
        {
            var session = context.HttpContext.Session;

            string? username = session.GetString("Username");
            string? role = session.GetString("AccountType");
            string? token = session.GetString(AuthTokenHandler.SessionKey);

            if (string.IsNullOrEmpty(username) || string.IsNullOrEmpty(token))
            {
                context.Result = new RedirectToActionResult(
                    "Login",
                    "Access",
                    new { area = "" }
                );
                return;
            }

            var area = context.RouteData.Values["area"]?.ToString();

            // Khu Admin: chỉ Admin (0) hoặc Nhân viên (1) — dùng whitelist
            if (area == "Admin" && role != "0" && role != "1")
            {
                context.Result = new RedirectToActionResult(
                    "Index",
                    "Home",
                    new { area = "" }
                );
                return;
            }

            base.OnActionExecuting(context);
        }
    }
}
using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Http;
using Microsoft.AspNetCore.Mvc;
using Microsoft.EntityFrameworkCore;
using MobyPark.Entities;
using MobyPark.Models;
using MobyPark.Services;
using System.Security.Claims;

namespace MobyPark.Controllers
{
    [Route("api/[controller]")]
    [ApiController]
    [Authorize]
    public class SessionController(ISessionService sessionService) : ControllerBase
    {
        [HttpGet("current")]
        public async Task<ActionResult<SessionReadDto>> GetCurrentSession()
        {
            var userIdClaim = User.FindFirstValue(ClaimTypes.NameIdentifier);
            if (string.IsNullOrEmpty(userIdClaim) || !Guid.TryParse(userIdClaim, out var userId))
                return Unauthorized();

            var session = await sessionService.GetCurrentSessionAsync(userId);
            if (session is null)
                return NotFound();

            var dto = new SessionReadDto(session.Id, session.UserId, session.StartedAt, session.LastActiveAt, session.IsActive);
            return Found(dto);
        }


        [HttpPost("{licensePlate}/end")]
        public async Task<IActionResult> EndSession(string licensePlate)
        {
            var userIdClaim = User.FindFirstValue(ClaimTypes.NameIdentifier);
            if (string.IsNullOrEmpty(userIdClaim) || !Guid.TryParse(userIdClaim, out var userId))
                return Unauthorized();

            var ok = await sessionService.EndSessionByLicensePlateAsync(licensePlate, userId);
            if (!ok) return NotFound();

            return NoContent();
        }


    }




}
using Microsoft.EntityFrameworkCore;
using MobyPark.Data;
using MobyPark.Entities;
using MobyPark.Models;

namespace MobyPark.Services
{
    public class SessionService : ISessionService
    {
        private readonly ParkingDbContext _db;

        public SessionService(ParkingDbContext db)
        {
            _db = db;
        }

        public async Task<SessionReadDto?> GetCurrentSessionAsync(Guid userId)
        {
            var session = await _db.ParkingSessions
                .AsNoTracking()
                .FirstOrDefaultAsync(s => s.UserId == userId && s.EndedAt == null);

            if (session == null) return null;

            return new SessionReadDto(session.Id, session.UserId, session.StartedAt, session.LastActiveAt, session.IsActive);
        }

        public async Task<bool> EndSessionAsync(Guid sessionId)
        {
            var session = await _db.ParkingSessions.FindAsync(sessionId);
            if (session == null || session.EndedAt != null) return false;

            session.EndedAt = DateTimeOffset.UtcNow;
            await _db.SaveChangesAsync();
            return true;
        }

        public async Task<bool> EndSessionByLicensePlateAsync(string licensePlate, Guid userId)
        {
            var session = await _db.ParkingSessions
                .FirstOrDefaultAsync(s => s.UserId == userId && s.LicensePlate == licensePlate && s.EndedAt == null);

            if (session == null) return false;

            session.EndedAt = DateTimeOffset.UtcNow;
            await _db.SaveChangesAsync();
            return true;
        }
    }
}
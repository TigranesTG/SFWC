using System;

namespace MobyPark.Entities
{
    public class ParkingSession
    {
        public Guid Id { get; set; }
        public Guid UserId { get; set; }
        public string LicensePlate { get; set; } = null!;
        public DateTimeOffset StartedAt { get; set; }
        public DateTimeOffset? LastActiveAt { get; set; }
        public DateTimeOffset? EndedAt { get; set; }
        public bool IsActive => EndedAt == null;
    }
}
using MobyPark.Entities;

namespace MobyPark.Models
{
    public record SessionReadDto(Guid Id, Guid UserId, DateTimeOffset StartedAt, DateTimeOffset LastActiveAt, bool IsActive);
}
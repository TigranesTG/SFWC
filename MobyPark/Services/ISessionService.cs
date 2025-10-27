namespace MobyPark.Services
{
    public interface ISessionService
    {
        Task<SessionReadDto?> GetCurrentSessionAsync(Guid userId);
        Task<bool> EndSessionAsync(Guid sessionId);
        Task<bool> EndSessionByLicensePlateAsync(string licensePlate, Guid userId);
    }
}